import os
import joblib
import pandas as pd
import tensorflow as tf
from flask import Flask, request, jsonify
from flask_cors import CORS
from rag_chain import get_rag_chain

app = Flask(__name__)
CORS(app)

# Initializing the RAG pipeline
rag_chain = get_rag_chain()

# Loading the traffic prediction model and feature columns
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'ml/models/congestion_model.pkl')
FEATURES_PATH = os.path.join(BASE_DIR, 'ml/models/feature_cols.pkl')
#DIRECTION_ENCODER_PATH = os.path.join(BASE_DIR, 'ml/models/direction_encoder.pkl')
STREETS_PATH = os.path.join(BASE_DIR, 'data', 'streets.txt') 

#TF Model paths
TF_MODEL_PATH = os.path.join(BASE_DIR, 'ml/models/tf_congestion_model.keras')
PREPROCESSOR_PATH = os.path.join(BASE_DIR, 'ml/models/tf_preprocessor.pkl')
DIRECTION_ENCODER_PATH = os.path.join(BASE_DIR, 'ml/models/tf_direction_encoder.pkl')
TF_FEATURES_PATH = os.path.join(BASE_DIR, 'ml/models/tf_feature_cols.pkl')

congestion_model = None
feature_cols = []
direction_encoder = None

#TF model
preprocessor = None
direction_encoder = None

try:

    print("Loading TF model...")
    congestion_model = tf.keras.models.load_model(TF_MODEL_PATH)
    print("TF model loaded successfully!")

    print("Loading preprocessor...")
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    print("Preprocessor loaded successfully!")

    print("Loading direction encoder...")
    direction_encoder = joblib.load(DIRECTION_ENCODER_PATH)
    print("Direction encoder loaded successfully!")

    print("Loading feature columns...")
    feature_cols = joblib.load(TF_FEATURES_PATH)
    print(f"Feature columns loaded: {feature_cols}")

    """
    congestion_model = joblib.load(MODEL_PATH)
    feature_cols = joblib.load(FEATURES_PATH)
    """
    
    print(f"Model loaded successfully. Features: {feature_cols}")
    
except Exception as e:
    print(f"Error loading model: {e}")

@app.route("/api/predict", methods=["POST"])
def predict():
    # Check if the model is loaded
    if not congestion_model or not preprocessor:
        return jsonify({"error": "Model or preprocessor is not loaded"}), 500

    try:
        data = request.json
        
        # Converting input data to DataFrame
        input_df = pd.DataFrame([data])
        
        # Encode direction if present and we have an encoder
        if direction_encoder is not None and "direction" in input_df.columns:
            # ensure it's a string type
            input_df["direction"] = input_df["direction"].astype(str)
            # handle possible missing values by filling with a default
            input_df["direction"] = input_df["direction"].fillna(direction_encoder.classes_[0])
            input_df["direction"] = direction_encoder.transform(input_df["direction"])

        
        # Filling missing columns with 0 to match model requirements
        for col in feature_cols:
            if col not in input_df.columns:
                input_df[col] = 0
        
        # Reordering columns to match training data
        input_df = input_df[feature_cols]

        #Applying preproccessing for TF model
        X_processed = preprocessor.transform(input_df)

        # Running prediction
        prediction = congestion_model.predict(X_processed)
        #y_pred = (prediction > 0.5).astype(int)
        #result = int(y_pred[0][0])
        confidence_score = float(prediction[0][0])
        y_pred = int(confidence_score > 0.5)

        #Mapping prediction to readable result
        result = "Congested" if y_pred == 1 else "Not Congested"

        #Mapping confidence to readable format
        if confidence_score < 0.5:
            confidence_label = "Low"
        elif confidence_score < 0.8:
            confidence_label = "Medium"
        else:
            confidence_label = "High"

        # Returning the prediction result as JSON
        return jsonify({
            "prediction": result,
            "confidence": confidence_label
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400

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
    
@app.route("/api/predict_explain", methods=["POST"])
def predict_explain():
    # check if model is loaded
    if not congestion_model:
        return jsonify({"error": "Model is not loaded"}), 500
    
    try:
        data = request.json
        input_df = pd.DataFrame([data])
        
        # Encode direction if present and we have an encoder
        if direction_encoder is not None and "direction" in input_df.columns:
            # ensure it's a string type
            input_df["direction"] = input_df["direction"].astype(str)
            # handle possible missing values by filling with a default
            input_df["direction"] = input_df["direction"].fillna(direction_encoder.classes_[0])
            input_df["direction"] = direction_encoder.transform(input_df["direction"])

        for col in feature_cols:
            if col not in input_df.columns:
                input_df[col] = 0
        input_df = input_df[feature_cols]
        
        prediction = congestion_model.predict(input_df)
        result = int(prediction[0])
        
        question = (
            f"OUr traffic congestion model predicted a congestion level of {result} "
            f"for features {data}. Explain what this means for drivers "
            f"and give practical advice to avoid congestion."
        )
        
        rag_response = rag_chain.invoke({
            "question": question,
            "chat_history": []
        })
        
        explanation = rag_response.get("result", "")
        
        return jsonify({
            "prediction": result,
            "confidence": "High",
            "explanation": explanation
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    
if __name__ == "__main__":
    app.run(debug=True)