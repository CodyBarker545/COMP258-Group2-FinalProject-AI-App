import pandas as pd
import joblib

# -------------------------------
# Load saved model, encoders, etc.
# -------------------------------
model = joblib.load("models/congestion_model.pkl")
feature_cols = joblib.load("models/feature_cols.pkl")

# Load saved encoders
direction_encoder = joblib.load("models/direction_encoder.pkl")

print("Loaded model, encoders, and feature columns:")
print(feature_cols)

# --------------------------------------------------
# Create synthetic samples matching your feature set
# --------------------------------------------------

sample1 = {
    "latitude": 43.655638977906214,
    "longitude": -79.35313276,
    "direction": "EB",      
    "hour": 8,
    "weekday": 2,      
    "total_vol": 150
}

sample2 = {
    "latitude": 43.65257183788419,
    "longitude": -79.34815365,
    "direction": "NB",
    "hour": 5,
    "weekday": 5,
    "total_vol": 12
}

sample3 = {
    "latitude": 43.65307202998594,
    "longitude": -79.34875825,
    "direction": "SB",
    "hour": 17,
    "weekday": 3,
    "total_vol": 60
}

congested_sample = {
    "latitude": 43.6532,      
    "longitude": -79.3832,
    "direction": "NB",         
    "hour": 8,                  
    "weekday": 2,               
    "total_vol": 500            
}

df_test = pd.DataFrame([sample1, sample2, sample3, congested_sample])

print("\nRaw Synthetic Test Input:")
print(df_test)

# ----------------------------------------------------
# Apply saved LABEL ENCODERS
# ----------------------------------------------------

# Encode direction
df_test["direction"] = df_test["direction"].apply(
    lambda x: direction_encoder.transform([x])[0]
    if x in direction_encoder.classes_
    else -1
)

# ----------------------------------------------------
# Ensure correct column order
# ----------------------------------------------------
df_test = df_test.reindex(columns=feature_cols, fill_value=0)

print("\nPreprocessed Test Input:")
print(df_test)

# ---------------------
# Run predictions
# ---------------------
preds = model.predict(df_test)
probs = model.predict_proba(df_test)[:, 1]

df_test["predicted_label"] = preds
df_test["probability_congested"] = probs

print("\nPREDICTION RESULTS:")
print(df_test[["predicted_label", "probability_congested"]])
