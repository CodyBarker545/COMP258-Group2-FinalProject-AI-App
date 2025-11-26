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
#from sentence_transformers import SentenceTransformer


#----- Loading API Key from .env file -----#
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

"""
#----- Local Embeddings Class using SentenceTransformer -----#
class LocalEmbeddings(Embeddings):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        return self.model.encode(texts).tolist()

    def embed_query(self, text):
        return self.model.encode([text])[0].tolist()
"""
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


"""
#----- Function to build Vector Store -----#
def build_vectorstore():

    # Setting up data directory
    main_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(main_dir, "data")

    # Vector store directory and index paths
    index_dir = os.path.join(main_dir, "vectorstore")
    os.makedirs(index_dir, exist_ok=True)

    index_path = os.path.join(index_dir, "index.faiss")
    store_path = os.path.join(index_dir, "index.pkl")

    # Checking if vector store already exists
    if os.path.exists(index_path) and os.path.exists(store_path):
        return FAISS.load_local(index_dir, LocalEmbeddings())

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
            loader = TextLoader(os.path.join(data_dir, filename))
            documents.extend(loader.load_and_split(text_splitter))

    # Building vectorstore
    vectorstore = FAISS.from_documents(documents, LocalEmbeddings())

    # Saving vector store locally
    vectorstore.save_local(index_dir)

    # Returning FAISS vector store using local embeddings
    return FAISS.from_documents(documents, LocalEmbeddings())
"""

# Defining data and index directories
main_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(main_dir, "data")
index_dir = os.path.join(main_dir, "vectorstore")
os.makedirs(index_dir, exist_ok=True)

index_path = os.path.join(index_dir, "index.faiss")
store_path = os.path.join(index_dir, "index.pkl")

#----- Function to build Vector Store -----#
def build_vectorstore():
    # Checking if vector store already exists
    if os.path.exists(index_path) and os.path.exists(store_path):
        # Loading existing vector store
        with open(store_path, "rb") as f:
            vectorstore = pickle.load(f)
        return vectorstore
    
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
            loader = TextLoader(os.path.join(data_dir, filename))
            documents.extend(loader.load_and_split(text_splitter))

    # Creating FAISS vector store using Gemini embeddings
    vectorstore = FAISS.from_documents(documents, GeminiEmbeddings())

    # Saving vector store locally
    vectorstore.save_local(index_dir)
    with open(store_path, "wb") as f:
        pickle.dump(vectorstore, f)

    # Returning FAISS vector store
    return vectorstore

#----- Prompt Template -----#
PROMPT_TEMPLATE = """
You are a helpful AI assistant that uses the following context to answer questions from users regarding traffic in Toronto.

Context: {context}

Question: {query}

Answer:
"""

# Creating instance of prompt template
prompt = PromptTemplate(
    input_variables=["chat_history","context", "query"],
    template=PROMPT_TEMPLATE
)
PROMPT_TEMPLATE = """
You are a helpful AI assistant that uses the following context to answer questions.

Chat History:
{chat_history}

Context: {context}

Question: {query}

Answer:
"""

#----- Function to get RAG Chain -----#
def get_rag_chain():
    # Building vector store and retriever
    vectorstore = build_vectorstore()
    retriever = vectorstore.as_retriever()

    # Creating Gemini LLM instance
    model = genai.GenerativeModel("gemini-2.5-flash")

    # Defining RAG chain logic
    def rag_logic(input_data):
        question = input_data["question"]
        history_list = input_data.get("chat_history", [])

        formatted_history = ""
        for msg in history_list:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            formatted_history += f"{role.capitalize()}: {content}\n"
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
        #response = gemini_llm.generate_text(formatted_prompt).text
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
