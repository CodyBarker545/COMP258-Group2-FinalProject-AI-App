// src/components/TrafficChat.jsx
import React, { useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";

function TrafficChat({
  input,
  onInputChange,
  onSubmit,
  loading,
  error,
  messages,
}) {
  const chatRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Auto-scroll to latest message only if user is already near the bottom
  useEffect(() => {
    const chat = chatRef.current;
    if (!chat) return;

    const isNearBottom =
      chat.scrollHeight - chat.scrollTop - chat.clientHeight < 100;

    if (isNearBottom) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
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
      <div ref={chatRef} className="chat-window">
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
             {/* Render markdown and preserve formatting */}
              <div className="message-text">
               <ReactMarkdown>
                  {msg.text}
                </ReactMarkdown>
             </div>
            </div>
          </div>
        ))}

        {loading && <div className="status">Thinking...</div>}
        {error && <div className="error">Error: {error}</div>}

        {/* Anchor so we can scroll to bottom */}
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
