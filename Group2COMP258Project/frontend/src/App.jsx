import React, { useState } from 'react';
import './App.css';

function App() {
  // ==========================================
  // [Assignment 4] Existing State for Chatbot
  // ==========================================
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // ==========================================
  // [Group Project] New State for Prediction
  // ==========================================
  // Based on the trained model columns: feature_cols.pkl
  const [features, setFeatures] = useState({
    latitude: 43.6532,     // Default: Toronto Latitude
    longitude: -79.3832,   // Default: Toronto Longitude
    centreline_id: 0,      // Road ID
    direction: 1,          // Direction (1 or -1)
    hour: 12,              // Time of day (0-23)
    weekday: 0,            // Day of week (0=Mon - 6=Sun)
    total_vol: 500         // Traffic volume
  });
  const [predictionResult, setPredictionResult] = useState(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictError, setPredictError] = useState(null);

  // ==========================================
  // [Assignment 4] Chatbot Handler (Existing)
  // ==========================================
  const handleSubmit = async (e) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed) return;

    setMessages((prev) => [...prev, { sender: 'user', text: trimmed }]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      // Fetch request to the RAG Chat endpoint
      const res = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: trimmed,
          history: history
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Request failed');
      }

      const aiText = data.answer || '(No response from agent)';

      setMessages((prev) => [...prev, { sender: 'ai', text: aiText }]);
      setHistory(data.history || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // ==========================================
  // [Group Project] Prediction Handlers (New)
  // ==========================================
  
  // Handle input changes for prediction features
  const handleFeatureChange = (e) => {
    const { name, value } = e.target;
    // Convert string input to number for the model
    setFeatures(prev => ({
      ...prev,
      [name]: Number(value)
    }));
  };

  // Submit prediction request to backend
  const handlePredictSubmit = async (e) => {
    e.preventDefault(); // Prevent page reload
    setPredictLoading(true);
    setPredictError(null);
    setPredictionResult(null);

    try {
      // Fetch request to the Prediction endpoint
      const res = await fetch('http://localhost:5000/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(features), // Send 7 features
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Prediction failed');
      }

      // Store the result (e.g., { prediction: 1, confidence: "High" })
      setPredictionResult(data);
    } catch (err) {
      setPredictError(err.message);
    } finally {
      setPredictLoading(false);
    }
  };

  return (
    // [Group Project] Updated layout to Flexbox for split screen
    <div className="app-container" style={{ display: 'flex', gap: '2rem', padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
      
      {/* ========================================== */}
      {/* [Group Project] Left Panel: Prediction UI  */}
      {/* ========================================== */}
      <div className="prediction-window" style={{ flex: 1, borderRight: '1px solid #ccc', paddingRight: '2rem' }}>
        <h1>Traffic Congestion Predictor</h1>
        <p style={{ color: '#666' }}>Enter road details to predict congestion levels.</p>
        
        <form onSubmit={handlePredictSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          
          {/* Feature Inputs */}
          <div className="input-group">
            <label>Latitude</label>
            <input type="number" step="0.0001" name="latitude" value={features.latitude} onChange={handleFeatureChange} required />
          </div>
          <div className="input-group">
            <label>Longitude</label>
            <input type="number" step="0.0001" name="longitude" value={features.longitude} onChange={handleFeatureChange} required />
          </div>
          <div className="input-group">
            <label>Centreline ID</label>
            <input type="number" name="centreline_id" value={features.centreline_id} onChange={handleFeatureChange} required />
          </div>
          <div className="input-group">
            <label>Direction</label>
            <select name="direction" value={features.direction} onChange={handleFeatureChange}>
              <option value="1">Positive (1)</option>
              <option value="-1">Negative (-1)</option>
            </select>
          </div>
          <div className="input-group">
            <label>Hour (0-23)</label>
            <input type="number" min="0" max="23" name="hour" value={features.hour} onChange={handleFeatureChange} required />
          </div>
          <div className="input-group">
            <label>Weekday</label>
            <select name="weekday" value={features.weekday} onChange={handleFeatureChange}>
              <option value="0">Monday</option>
              <option value="1">Tuesday</option>
              <option value="2">Wednesday</option>
              <option value="3">Thursday</option>
              <option value="4">Friday</option>
              <option value="5">Saturday</option>
              <option value="6">Sunday</option>
            </select>
          </div>
          <div className="input-group">
            <label>Total Volume</label>
            <input type="number" name="total_vol" value={features.total_vol} onChange={handleFeatureChange} required />
          </div>

          <button type="submit" disabled={predictLoading} style={{ marginTop: '10px', padding: '10px', background: '#28a745', color: 'white', border: 'none', cursor: 'pointer' }}>
            {predictLoading ? 'Predicting...' : 'Run Prediction'}
          </button>
        </form>

        {/* Prediction Result Display */}
        {predictError && <div className="error" style={{ color: 'red', marginTop: '10px' }}>Error: {predictError}</div>}
        
        {predictionResult && (
          <div className="result-box" style={{ marginTop: '20px', padding: '15px', background: '#f0fff4', border: '1px solid #28a745', borderRadius: '5px' }}>
            <h3>Prediction Result</h3>
            <p><strong>Congestion Level:</strong> {predictionResult.prediction}</p>
            {predictionResult.confidence && <p><strong>Confidence:</strong> {predictionResult.confidence}</p>}
          </div>
        )}
      </div>

      {/* ========================================== */}
      {/* [Assignment 4] Right Panel: Chat Interface */}
      {/* ========================================== */}
      <div className="chat-interface" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <h1>Traffic Agentic RAG Chat</h1>

        <div className="chat-window" style={{ flex: 1, overflowY: 'auto', border: '1px solid #eee', padding: '1rem', borderRadius: '8px', marginBottom: '1rem', minHeight: '400px' }}>
          {messages.length === 0 && (
            <div className="empty-state">
              Start by asking about traffic or transportation in Toronto.
            </div>
          )}

          {messages.map((msg, i) => (
            <div
              key={i}
              className={`message-row ${msg.sender === 'user' ? 'user' : 'ai'}`}
            >
              <div className="message-bubble">
                <strong>{msg.sender === 'user' ? 'You' : 'Agent'}</strong>
                <p>{msg.text}</p>
              </div>
            </div>
          ))}

          {loading && <div className="status">Thinking...</div>}
          {error && <div className="error">Error: {error}</div>}
        </div>

        <form className="input-row" onSubmit={handleSubmit}>
          <input
            type="text"
            value={input}
            placeholder="Ask about traffic rules..."
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button type="submit" disabled={loading || !input.trim()}>
            Send
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;