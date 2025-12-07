# app.py

from flask import Flask, request, jsonify
from flask_cors import CORS
from rag_chain import get_rag_chain


app = Flask(__name__)
CORS(app)

#Initializing the RAG pipeline
rag_chain = get_rag_chain()

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    question = data.get("question", "")

    if not question:
        return jsonify({"error": "Question is required"}), 400
    
    # Getting the answer from the RAG chain
    try:
        # Invoking the RAG chain with the user's question
        response = rag_chain.invoke(question)

        # Extracting the answer from the response
        answer = response.get("result", "")

        # Source documents can also be returned if needed
        source_docs = response.get("source_documents", [])
        sources = [doc.metadata.get("source", "unknown") for doc in source_docs]

        # Returning the answer as JSON
        return jsonify({
            "answer": answer,
            "sources": sources
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    
    # receive message and history 
    question = data.get("message", "")
    history = data.get("history", [])

    if not question:
        return jsonify({"error": "Message is required"}), 400
    
    try:
        
        response = rag_chain.invoke({
            "question": question,
            "chat_history": history
        })

        answer = response.get("result", "")
        source_docs = response.get("source_documents", [])
        sources = [doc.metadata.get("source", "unknown") for doc in source_docs]

        # Updating history
        updated_history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ]

        return jsonify({
            "answer": answer,
            "sources": sources,
            "history": updated_history
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500    
    
if __name__ == "__main__":
    app.run(debug=True)