// src/components/DarkModeToggle.jsx
import React from "react";

function DarkModeToggle({ darkMode, onToggle }) {
  return (
    <div className="theme-toggle">
      <span className="theme-label">{darkMode ? "Dark" : "Light"}</span>
      <button
        type="button"
        className={`toggle-switch ${darkMode ? "on" : "off"}`}
        onClick={onToggle}
        aria-label="Toggle dark mode"
      >
        <span className="toggle-knob" />
      </button>
    </div>
  );
}

export default DarkModeToggle;
