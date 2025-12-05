## Folder for Assignment #4

## Instructions

Exercise 1: Build the Agentic RAG Component (10 marks)
Your group will build the agentic RAG module that will become one part of your final project system.

Neural Networks COMP-258
Lab #4 Page 2 of 4
Your agent must support multi-turn conversational queries relevant to your project topic.

1. Backend (Flask OR FastAPI + LangChain or LangGraph)

A. Document ingestion
• Load one or more documents related to your project domain
• Chunk using LangChain text splitters
• Create embeddings using Gemini Embeddings
• Store vectors in FAISS or ChromaDB

B. Retrieval
• Implement similarity search to retrieve relevant chunks
• Optional: metadata filtering (e.g., sections, categories)

C. Agentic Logic (choose at least ONE)
• Multi-step graph (LangGraph)
• Memory (short-term or persistent)
• Reflection node
• Routing (choose retrieval strategy based on query type)
• Tool-use (e.g., choosing between different document sets)

D. API Endpoint
Your backend must expose:
POST /api/chat
{
"message": "...",
"history": [...]
}
Returns:
• Model response
• Retrieved context
• Optional reasoning or memory state
This endpoint will later be integrated into your project’s full-stack workflow.

2. Frontend (React 19+)
   Build a very simple chat interface that:
   Neural Networks COMP-258
   Lab #4 Page 3 of 4
   • Allows the user to enter a message
   • POST request to /api/chat
   • Displays the AI agent’s response
   • Shows the chat history
   This is not the final UI for the group project – just the UI for the RAG component.
   (Your final project will contain a more complete UI and additional features.)

3. Dataset
   Each group selects documents aligned with their final project topic.
   Examples:
   • Policy assistant → department documents
   • Community assistant → sample posts
   • FAQ bot → business/product information
   Documents must be stored in a /data folder.
