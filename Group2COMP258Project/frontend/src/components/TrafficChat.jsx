import React, { useEffect, useRef } from "react";

function TrafficChat({
  input,
  onInputChange,
  onSubmit,
  loading,
  error,
  messages,
}) {
  const messagesEndRef = useRef(null);

  // Auto-scroll to latest message
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);
  return (
    // ==========================================
    // Assignment 4 – Right Panel: Chat Interface
    // ==========================================
    <div
      className="chat-interface card-panel"
      style={{ flex: 1, display: "flex", flexDirection: "column" }}
    >
      <h1>Traffic Agentic RAG Chat</h1>

      {/* Scrollable messages area */}
      <div
        className="chat-window"
        style={{
          height: "450px",
          maxHeight: "450px",
          overflowY: "auto",
          border: "1px solid #eee",
          padding: "1rem",
          borderRadius: "8px",
          marginBottom: "1rem",
          minHeight: "400px",
          display: "flex",
          flexDirection: "column",
          gap: "0.75rem",
        }}
      >
        {messages.length === 0 && (
          <div className="empty-state">
            Start by asking about traffic or transportation in Toronto.
          </div>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`message-row ${
              msg.sender === "user" ? "user" : "ai"
            }`}
          >
            <div className="message-bubble">
              <div className="message-meta">
                {msg.sender === "user" ? "You" : "Agent"}
              </div>
              {/* preserves newlines & formatting from LLM */}
              <p className="message-text" style={{ whiteSpace: "pre-wrap" }}>
                {msg.text}
              </p>
            </div>
          </div>
        ))}

        {loading && <div className="status">Thinking...</div>}
        {error && <div className="error">Error: {error}</div>}

        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-bar" onSubmit={onSubmit}>
        <textarea
          className="chat-textarea"
          value={input}
          placeholder="Ask about traffic rules..."
          onChange={onInputChange}
          disabled={loading}
          rows={3}
        />
        <button
          className="chat-send-btn"
          type="submit"
          disabled={loading || !input.trim()}
        >
          Send
        </button>
      </form>
    </div>
  );
}

export default TrafficChat;
