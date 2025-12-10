// src/api.js
// Centralized API helper functions
// All frontend -> backend 

const API_BASE = "http://localhost:5000/api";

// Streets API
// Backend should read streets.txt and return:
//   [{ name, latitude, longitude }, ...]
export async function fetchStreets() {
  const res = await fetch(`${API_BASE}/streets`);
  const data = await res.json();

  if (!res.ok) {
    // Surface backend error message if provided
    throw new Error(data.error || "Failed to load streets");
  }

  return data;
}


// Chatbot API
// Sends the latest user message and full history to the backend.
// Expects the backend to respond with something like:
//   { answer: string, history: [...] }
export async function sendChatMessage(message, history) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.error || "Request failed");
  }

  return data; // { answer, history }
}

// ---------------------------------------------
// Prediction API
// ---------------------------------------------
// Sends model input features to the backend.
// `features` should be an object like:
//   {
//     latitude,
//     longitude,
//     centreline_id,
//     direction,
//     hour,
//     weekday,
//     total_vol
//   }
//
// Expects the backend to return the prediction result object.
export async function predictTraffic(features) {
  const res = await fetch(`${API_BASE}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(features),
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.error || "Prediction failed");
  }

  return data;
}
