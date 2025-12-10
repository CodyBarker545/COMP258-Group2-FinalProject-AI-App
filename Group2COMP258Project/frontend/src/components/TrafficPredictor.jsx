import React from "react";
import LocationAutoComplete from "./LocationAutoComplete";

function TrafficPredictor({
  features,
  onFeatureChange,
  onSubmit,
  loading,
  error,
  result,
  streets,
  locationName,
  onLocationNameChange,
  onLocationSelected,
  onExplain,
}){
  return (
    // ==========================================
    // Group Project – Left Panel: Prediction UI
    // ==========================================
    <div
      className="prediction-window card-panel"
      style={{ flex: 1, borderRight: "1px solid #ccc", paddingRight: "2rem" }}
    >
      <h1>Traffic Congestion Predictor</h1>
      <p style={{ color: "#666" }}>
        Enter road details to predict congestion levels.
      </p>

      <form
        onSubmit={onSubmit}
        style={{ display: "flex", flexDirection: "column", gap: "10px" }}
      >
        {/* Location Name with autocomplete dropdown */}
        <LocationAutoComplete
          locationName={locationName}
          onLocationNameChange={onLocationNameChange}
          streets={streets}
          onSelectStreet={onLocationSelected}
        />

        {/* Feature Inputs */}
        <div className="input-group">
          <label>Latitude</label>
          <input
            type="number"
            step="0.0001"
            name="latitude"
            value={features.latitude}
            onChange={onFeatureChange}
            required
          />
        </div>
        <div className="input-group">
          <label>Longitude</label>
          <input
            type="number"
            step="0.0001"
            name="longitude"
            value={features.longitude}
            onChange={onFeatureChange}
            required
          />
        </div>
        <div className="input-group">
          <label>Direction</label>
          <select
            name="direction"
            value={features.direction}
            onChange={onFeatureChange}
          >
            <option value="NB">Northbound (NB)</option>
            <option value="SB">Southbound (SB)</option>
            <option value="EB">Eastbound (EB)</option>
            <option value="WB">Westbound (WB)</option>
          </select>
        </div>
        <div className="input-group">
          <label>Hour (0–23)</label>
          <input
            type="number"
            min="0"
            max="23"
            name="hour"
            value={features.hour}
            onChange={onFeatureChange}
            required
          />
        </div>
        <div className="input-group">
          <label>Weekday</label>
          <select
            name="weekday"
            value={features.weekday}
            onChange={onFeatureChange}
          >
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
          <label>Total Volume of Vechiles detected</label>
          <input
            type="number"
            name="total_vol"
            value={features.total_vol}
            onChange={onFeatureChange}
            required
          />
        </div>
        {/* Submit Button only prediction no chat*/}
        <button
          type="submit"
          disabled={loading}
          style={{
            marginTop: "10px",
            padding: "10px",
            background: "#28a745",
            color: "white",
            border: "none",
            cursor: "pointer",
          }}
        >
          {loading ? "Predicting..." : "Run Prediction"}
        </button>

        {/* Explain in Chat button */}
        <button
          type="button"
          onClick={onExplain}
          style={{
            marginTop: "10px",
            padding: "10px",
            background: "#1f6feb",
            color: "white",
            border: "none",
            cursor: "pointer",
          }}
        >
          Send Details to Chat
        </button>
      </form>

      {/* Prediction Result Display */}
      {error && (
        <div className="error" style={{ color: "red", marginTop: "10px" }}>
          Error: {error}
        </div>
      )}

      {result && (
        <div
          className="result-box"
          style={{
            marginTop: "20px",
            padding: "15px",
            background: "#f0fff4",
            border: "1px solid #28a745",
            borderRadius: "5px",
          }}
        >
          <h3>Prediction Result</h3>
          <p>
            <strong>Congestion Level:</strong> {result.prediction}
          </p>
          {result.confidence && (
            <p>
              <strong>Confidence:</strong> {result.confidence}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

export default TrafficPredictor;
