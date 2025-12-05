## Folder for Final Project

## Instructions

The goal of this project is to design, implement, and present a full-stack intelligent application that addresses a real-world business or community problem expected to be relevant in 2026.

Your solution must demonstrate both deep learning with TensorFlow and Generative AI integration, delivered through modern full-stack practices. Specifically, your system will:

    a. Build and train a TensorFlow/Keras neural network (MLP, CNN, or Transformer) to perform prediction or classification.

    b. Integrate a Generative AI component (Gemini API) for tasks such as summarization, explanation, or chatbot interaction.

    c. Expose AI functionality via a backend API (Flask as default, FastAPI optional; REST required, GraphQL optional).

    d. Develop a functional React 19 + Vite front-end to interact with the backend API and present results in a user-friendly interface.

    e. Apply appropriate design patterns and principles (e.g., modular MVC structure in backend, component-based architecture in frontend, API service abstraction) to ensure maintainability and clarity.

The end result should be a working prototype of an AI-enabled application that demonstrates both technical depth and practical relevance to Canadian industry needs in 2026.

Project Requirements

Neural Networks
• Use one of the following, depending on your problem domain:
o MLPs (structured/tabular data).
o CNNs or Vision Transformers (ViTs) (image data).
o Transformers (text/NLP tasks).
• TensorFlow/Keras is mandatory for at least one predictive/classification model.
• PyTorch may be used optionally for comparison, but TensorFlow/Keras must be the main
framework.
• Train, evaluate, and persist your model. Provide appropriate metrics (accuracy, F1, confusion matrix
for classification; MAE/RMSE for regression).
• Apply regularization and tuning (e.g., dropout, batch norm, learning rate adjustments).
• Justify model choice relative to your dataset.

Generative AI (Gemini API, OpenAI API, or equivalent)
• Integrate Gemini for at least one meaningful task, such as:
o Summarization of results or documents.
o Explaining TensorFlow model outputs in plain language.
o Chatbot/FAQ interaction. The chatbot can be implemented as a simple Gemini endpoint
or as an Agentic AI flow (retrieve → reason → respond) if the group wishes to pursue the
innovative path.
• Demonstrate responsible use: safe prompting, grounding where applicable, handling
hallucinations and invalid inputs.
• Gemini API is mandatory; other GenAI APIs may be explored additionally.

Backend (Python)
• Framework: Flask (default). Optional: FastAPI (advanced, auto-docs).
• Expose endpoints:
o POST /api/predict → runs TensorFlow model, returns { "prediction": ..., "confidence": ...
}.
o POST /api/gen/summary → Gemini summarization endpoint.
o POST /api/chat → chatbot endpoint with short-term context.
o GET /api/health → system healthcheck.
• Follow MVC-style modular structure (routes, services, models).
• Keep secrets in .env.
• Implement input validation, error handling, and logging.
• Document API schemas in the README (e.g., JSON request/response examples).

Frontend (React 19 + Vite)
• Use functional React 19 + Vite, styled with react-bootstrap (preferred). Tailwind is optional.
• Must include the following screens:
o Input Form (collect text/image/tabular data).
o Results Display (prediction + confidence).
o GenAI View (summary/chatbot response).
o Metrics View (charts for accuracy/loss, confusion matrix).
• Implement loading states, error handling, and basic accessibility (labels, alt text, keyboard nav).
• Encapsulate API calls in /services/api.js and use React hooks for state management.

Deliverables
• Full codebase (frontend, backend, models, docs).
• Trained TensorFlow model (saved and loadable).
• Frontend with UI and visuals.
• Backend API with endpoints.
• README with setup instructions and API documentation.
• Model Card (problem, data origin, architecture, hyperparameters, metrics, limitations, ethical considerations).
• Architecture Diagram (block diagram showing frontend, backend, TensorFlow model, Gemini API).
• Slide deck + demo (Week 14, 10–15 min presentation).

## How to access merged dataframe

In working file place:
df = pd.read_parquet("data/merged_svc_data_2020_2024.parquet")
