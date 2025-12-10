# rag_chain.py

import os
import pickle
from dotenv import load_dotenv

import google.generativeai as genai

from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda

from langchain_core.embeddings import Embeddings

import hashlib


#----- Loading API Key from .env file -----#
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


#----- Using Gemini Embeddings -----#
class GeminiEmbeddings(Embeddings):
    
    def embed_documents(self, texts):
        vectors = []
        for text in texts:
            response = genai.embed_content(
                model="gemini-embedding-001",
                content=text
            )
            vectors.append(response["embedding"])
        return vectors
    def embed_query(self, text):
        return self.embed_documents([text])[0]
    
    def __call__(self, texts):
        return self.embed_documents(texts)




# Defining data and index directories
main_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(main_dir, "data")
index_dir = os.path.join(main_dir, "vectorstore")
os.makedirs(index_dir, exist_ok=True)

index_path = os.path.join(index_dir, "index.faiss")
store_path = os.path.join(index_dir, "index.pkl")

# Computing a hash for the data directory to manage updates
def make_hash():
    hash_md5 = hashlib.md5()
    for filename in sorted(os.listdir(data_dir)):
        if filename.endswith(".txt"):
            path = os.path.join(data_dir, filename)
            hash_md5.update(filename.encode())

            with open(path, "rb") as f:
                hash_md5.update(f.read())

    return hash_md5.hexdigest()

#----- Function to build Vector Store -----#
def build_vectorstore():

    # Adding hash tracjking
    hash_path = os.path.join(index_dir, "prev_hash.txt")
    current_hash = make_hash()

    # Checking if vector store already exists
    if os.path.exists(index_path) and os.path.exists(store_path) and os.path.exists(hash_path):
        with open(hash_path, "r") as f:
            stored_hash = f.read().strip()
        
        # Loading existing vector store if hash matches
        if stored_hash == current_hash:
            with open(store_path, "rb") as f:
                print("Vectorstore Unchanged. Loading existing vectorstore...")
                vectorstore = pickle.load(f)
            return vectorstore
        
    print("Data changed. Rebuilding vectorstore...")
    
    # Defining splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    # Empty list to hold documents
    documents = []

    # Loading and splitting documents
    for filename in os.listdir(data_dir):
        if filename.endswith(".txt"):
            loader = TextLoader(os.path.join(data_dir, filename), encoding="utf-8", autodetect_encoding=True)
            documents.extend(loader.load_and_split(text_splitter))

    # Creating FAISS vector store using Gemini embeddings
    vectorstore = FAISS.from_documents(documents, GeminiEmbeddings())

    # Saving vector store locally
    vectorstore.save_local(index_dir)
    with open(store_path, "wb") as f:
        pickle.dump(vectorstore, f)

    # Updating stored hash
    with open(hash_path, "w") as f:
        f.write(current_hash)

    # Returning FAISS vector store
    return vectorstore

#----- Defining Prompt Template -----#

PROMPT_TEMPLATE = """
You are a conversation-aware RAG assistant.
You MUST read and use the chat history exactly as provided.

<chat_history>
{chat_history}
</chat_history>

<context>
{context}
</context>

<question>
{query}
</question>

If the user asks about earlier messages, ALWAYS answer using the chat history.
If the history does not contain the needed information, say so.
"""
# Creating instance of prompt template
prompt = PromptTemplate(
    input_variables=["chat_history","context", "query"],
    template=PROMPT_TEMPLATE
)

#----- Routing logic -----#
def route_question(question, normal_retriever, traffic_retriever):
    q = question.lower()

    traffic_keywords = [
        "traffic", "congestion", "roadblock", "accident", "jam", "delay",
        "construction", "route", "detour", "lane closure","highway"
    ]

    if any(word in q for word in traffic_keywords):
        return traffic_retriever
    else:
        return normal_retriever


#----- Function to get RAG Chain -----#
def get_rag_chain():
    # Building vector store and retriever
    vectorstore = build_vectorstore()
    

    #Establishing two retrievers with different depth
    normal_retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    traffic_retriever = vectorstore.as_retriever(search_kwargs={"k": 5})


    # Creating Gemini LLM instance
    model = genai.GenerativeModel("gemini-2.5-flash")

    # Defining RAG chain logic
    def rag_logic(input_data):
        question = input_data["question"]
        history_list = input_data.get("chat_history", [])

        formatted_history = ""
        for msg in history_list:
            formatted_history += f"<turn role='{msg['role']}'>{msg['content']}</turn>\n"

        
        #Applying routing logic to select retriever
        retriever = route_question(question, normal_retriever, traffic_retriever)

        # Retrieving relevant documents
        docs = retriever.invoke(question)

        # Building context string
        context = "\n\n".join([doc.page_content for doc in docs])

        # Formatting prompt with context and question
        formatted_prompt = prompt.format(
            context=context, 
            query=question,
            chat_history=formatted_history
        )

        # Getting response from Gemini LLM
        response = model.generate_content(
            formatted_prompt
        )

        # Extracting answer from response
        answer = response.text

        return {
            "result": answer,
            "source_documents": docs
        }
    # Returning RAG chain as a RunnableLambda
    return RunnableLambda(rag_logic)
