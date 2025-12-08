
import joblib

model = joblib.load("congestion_model.pkl")
features = joblib.load("feature_cols.pkl")

print("\nModel Loaded Successfully!\n")
print(model)

print("\nFeature Columns:\n")
print(features)
