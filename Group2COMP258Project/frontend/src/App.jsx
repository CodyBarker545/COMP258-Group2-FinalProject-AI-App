// src/App.jsx (or App.js)
import React, { useState, useEffect } from "react";
import "./App.css";
import TrafficPredictor from "./components/TrafficPredictor";
import TrafficChat from "./components/TrafficChat";

import { sendChatMessage, predictTraffic } from "./api";
import streetsData from "./data/streets.json";

function App() {
  // ==========================================
  // Assignment 4 – Chatbot State
  // ==========================================
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // ==========================================
  // Group Project – Prediction State
  // default value for the reference what we should enter
  // ==========================================
  const [features, setFeatures] = useState({
    latitude: 43.6532,
    longitude: -79.3832,
    direction: 1,
    hour: 12,
    weekday: 0,
    total_vol: 500,
  });

  const [predictionResult, setPredictionResult] = useState(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictError, setPredictError] = useState(null);
  const [locationName, setLocationName] = useState(""); // current text in Location Name
  const [streets] = useState(streetsData);
  
  // called when LocationAutocomplete selects a street
  const handleLocationSelected = (street) => {
    setLocationName(street.name);
    setFeatures((prev) => ({
      ...prev,
      latitude: street.latitude ?? prev.latitude,
      longitude: street.longitude ?? prev.longitude,
    }));
  };

  // ==========================================
  // Assignment 4 – chatbot handler
  // ==========================================
  const handleSubmit = async (e) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed) return;

    // Add user message to chat window immediately
    setMessages((prev) => [...prev, { sender: "user", text: trimmed }]);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const data = await sendChatMessage(trimmed, history);

      const aiText = data.answer || "(No response from agent)";
      setMessages((prev) => [...prev, { sender: "ai", text: aiText }]);

      // Update conversation history coming from backend/agent
      setHistory(data.history || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // Group Project – Prediction Handlers
  // Handle input changes for prediction features
  // ==========================================
  const handleFeatureChange = (e) => {
    const { name, value } = e.target;
    // Convert string input to number for the model
    setFeatures((prev) => ({
      ...prev,
      [name]: Number(value),
    }));
  };

  // ==========================================
  // Submit prediction request to backend
  // ==========================================
  const handlePredictSubmit = async (e) => {
    e.preventDefault();
    setPredictLoading(true);
    setPredictError(null);
    setPredictionResult(null);

    try {
      const data = await predictTraffic(features);
      // Store the result for display in TrafficPredictor
      setPredictionResult(data);
    } catch (err) {
      setPredictError(err.message);
    } finally {
      setPredictLoading(false);
    }
  };

  // ==========================================
  // Layout – Split screen UI
  // ==========================================
  return (
    <div
      className="app-container"
      style={{
        display: "flex",
        gap: "2rem",
        padding: "2rem",
        maxWidth: "1200px",
        margin: "0 auto",
      }}
    >
      <TrafficPredictor
        features={features}
        onFeatureChange={handleFeatureChange}
        onSubmit={handlePredictSubmit}
        loading={predictLoading}
        error={predictError}
        result={predictionResult}
        streets={streets}
        locationName={locationName}
        onLocationNameChange={setLocationName}
        onLocationSelected={handleLocationSelected}
      />

      <TrafficChat
        input={input}
        onInputChange={(e) => setInput(e.target.value)}
        onSubmit={handleSubmit}
        loading={loading}
        error={error}
        messages={messages}
      />
    </div>
  );
}

export default App;
