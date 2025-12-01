import React, { useState } from 'react';
import './App.css';

function App() {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed) return;

    setMessages((prev) => [...prev, { sender: 'user', text: trimmed }]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      const res = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: trimmed,
          history: history}),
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

  return (
    <div className="app-container">
      <h1>Toronto Traffic Agentic RAG Chat Interface</h1>

      <div className="chat-window">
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
          placeholder="What is likely to cause worsening congestion in Toronto according to experts..."
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default App;
