// src/components/LocationAutocomplete.jsx
import React, { useEffect, useState } from "react";

function LocationAutocomplete({
  locationName,
  onLocationNameChange,
  streets,
  onSelectStreet,
}) {
  // local copy of text for debouncing / display
  const [query, setQuery] = useState(locationName || "");
  const [suggestions, setSuggestions] = useState([]);

  // keep local query in sync if parent changes locationName
  useEffect(() => {
    setQuery(locationName || "");
  }, [locationName]);

  // filter streets after user stops typing
  useEffect(() => {
    if (!query.trim()) {
      setSuggestions([]);
      return;
    }

    const handle = setTimeout(() => {
      const q = query.toLowerCase();
      const matches = streets
        .filter((s) => s.name.toLowerCase().startsWith(q))
        .slice(0, 10); // limit suggestions

      setSuggestions(matches);
    }, 250);

    return () => clearTimeout(handle);
  }, [query, streets]);

  const handleChange = (e) => {
    const value = e.target.value;
    setQuery(value);
    onLocationNameChange(value);
  };

  const handleSelect = (street) => {
    onSelectStreet(street);
    setQuery(street.name);
    setSuggestions([]);
  };

  return (
    <div className="input-group location-group">
      <label>Location Name</label>
      <input
        type="text"
        name="location_name"
        value={query}
        onChange={handleChange}
        placeholder="Start typing a street name..."
        autoComplete="off"
      />

      {suggestions.length > 0 && (
        <ul className="suggestions-list">
          {suggestions.map((street) => (
            <li key={street.name} onClick={() => handleSelect(street)}>
              {street.name}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default LocationAutocomplete;
