// src/App.jsx (or App.js)
import React, { useState, useEffect } from "react";
import "./App.css";
import TrafficPredictor from "./components/TrafficPredictor";
import TrafficChat from "./components/TrafficChat";
import DarkModeToggle from "./components/DarkModeToggle";

import { sendChatMessage, predictTraffic } from "./api";
import streetsData from "./data/streets.json";

function App() {

  const [darkMode, setDarkMode] = useState(true);

  // src/App.jsx
  useEffect(() => {
    if (darkMode) {
    // enable dark mode
      document.body.classList.add("dark-mode");
   } else {
      // disable dark mode (back to light variables in :root)
      document.body.classList.remove("dark-mode");
    }
}, [darkMode]);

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
    direction: "NB",
    hour: 12,
    weekday: 0,
    total_vol: 500,
  });

  const [predictionResult, setPredictionResult] = useState(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictError, setPredictError] = useState(null);
  const [locationName, setLocationName] = useState(""); 
  const [streets] = useState(streetsData);

  const weekdayNames = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];
  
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

    setFeatures((prev) => ({
      ...prev,
      [name]:
        name === "direction"
          ? value                    // keep NB/SB/EB/WB as string
          : value === ""
          ? ""
          : Number(value),           // numeric for others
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
  // when "Explain" button is clicked. Rag will explain the prediction
  const handleExplainClick = async () => {
    const { latitude, longitude, direction, hour, weekday, total_vol } = features;

    const dirLabelMap = {
      NB: "northbound (NB)",
      SB: "southbound (SB)",
      EB: "eastbound (EB)",
      WB: "westbound (WB)",
    };
    const dirLabel = dirLabelMap[direction] || String(direction);

    const weekdayLabel = weekdayNames[weekday] ?? weekday;

    const predText =
      predictionResult && predictionResult.prediction !== undefined
        ? `Our ML model predicted congestion level ${predictionResult.prediction}. `
        : "";

    const question =
      predText +
      `Here are the current road conditions:\n` +
      `- Location: ${locationName || "unknown street"}\n` +
      `- Latitude: ${latitude}\n` +
      `- Longitude: ${longitude}\n` +
      `- Direction: ${dirLabel}\n` +
      `- Hour: ${hour}\n` +
      `- Weekday: ${weekdayLabel}\n` +
      `- Total Volume: ${total_vol} vehicles\n\n` +
      `Explain in plain language what this likely means for drivers in Toronto ` +
      `right now and give practical advice (delays, safety tips, whether to avoid ` +
      `the area, etc.).`;

    // push to chat UI
    setMessages((prev) => [...prev, { sender: "user", text: question }]);
    setLoading(true);
    setError(null);

    try {
      const data = await sendChatMessage(question, history);
      const aiText = data.answer || "(No response from agent)";
      setMessages((prev) => [...prev, { sender: "ai", text: aiText }]);
      setHistory(data.history || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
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
      {/* Top bar with theme switch */}
      <header className="app-header">
        <h2 className="app-title">Toronto Traffic Intelligence</h2>
        <DarkModeToggle
          darkMode={darkMode}
          onToggle={() => setDarkMode((prev) => !prev)}
        />
      </header>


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
        onExplain={handleExplainClick}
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
