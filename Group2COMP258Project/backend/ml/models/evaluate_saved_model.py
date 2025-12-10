from pathlib import Path
import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Directory of this script: backend/ml/models (aligns with training save paths)
BASE_DIR = Path(__file__).resolve().parent


def load_data(path):
    """Load dataset from parquet file - matches training exactly."""
    print("Loading data...")
    df = pd.read_parquet(path)
    print("Data loaded successfully.")
    print(f"Dataset shape: {df.shape}")
    return df


def define_congestion_label(df):
    """
    Defining congestion label based on speed thresholds.
    EXACTLY matches train_congestion_model.define_congestion_label.
    """
    print("\nDefining congestion label...")

    # Columns representing speed below decided threshold (SAME as training)
    low_speed_cols = [
        "vol_1_19kph",
        "vol_20_25kph",
        "vol_26_30kph",
        "vol_31_35kph",
        "vol_36_40kph"
    ]

    # Calculating total volume (SAME logic as training)
    speed_cols = [
        col for col in df.columns
        if col.startswith("vol_")
        and "kph" in col
        and "fwha" not in col
    ]

    print(f"Detected {len(speed_cols)} speed columns for volume calculation.")

    # Computing volumes (SAME as training)
    df["low_speed_vol"] = df[low_speed_cols].sum(axis=1)
    df["total_vol"] = df[speed_cols].sum(axis=1)

    # Dropping rows with zero total volume to avoid division by zero (SAME)
    df = df[df["total_vol"] > 0].copy()

    # Creating low speed ratio feature (SAME)
    df["low_speed_ratio"] = df["low_speed_vol"] / df["total_vol"]

    # Defining congestion label based on SAME threshold of 0.5
    df["congested"] = (df["low_speed_ratio"] >= 0.5).astype(int)

    print("Congestion label defined.")
    return df


def engineer_features(df, feature_cols, direction_encoder):
    """
    Engineering features for model evaluation.
    Uses EXACT same logic and saved artifacts as training.
    """
    print("\nEngineering features...")

    # Creating time-based hour and weekday features (SAME as training)
    df["hour"] = pd.to_datetime(df["time_start"]).dt.hour
    df["weekday"] = pd.to_datetime(df["time_start"]).dt.weekday

    # Extracting features and target variable (SAME feature_cols)
    X = df[feature_cols]
    y = df["congested"]

    # Encoding categorical features using SAVED encoder (SAME mapping as training)
    # Fixed version - no warning
    X = X.copy()
    X["direction"] = direction_encoder.transform(X["direction"])

    print("Features engineered.")
    return X, y


def evaluate_model(model, X_test, y_test):
    """
    Evaluating the trained model on the test set.
    EXACTLY matches train_congestion_model.evaluate_model.
    """
    print("\nEvaluating model...")

    # Making predictions
    y_pred = model.predict(X_test)

    # Calculating evaluation metrics (SAME as training)
    accuracy = accuracy_score(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred)
    class_report = classification_report(y_test, y_pred)

    print(f"Accuracy: {accuracy:.4f}\n")
    print("Confusion Matrix:")
    print(conf_matrix)
    print("\nClassification Report:")
    print(class_report)


def main():
    print("\n===== EVALUATE SAVED MODEL =====")
    
    # Load ALL saved artifacts (matches training save_model exactly)
    model_path = BASE_DIR / "congestion_model.pkl"
    feature_cols_path = BASE_DIR / "feature_cols.pkl"
    direction_encoder_path = BASE_DIR / "direction_encoder.pkl"

    print("Loading model artifacts:")
    print(f"  Model: {model_path}")
    print(f"  Features: {feature_cols_path}")
    print(f"  Encoder: {direction_encoder_path}")

    # Check all files exist
    for path in [model_path, feature_cols_path, direction_encoder_path]:
        if not path.exists():
            raise FileNotFoundError(f"Required file missing: {path}")

    model = joblib.load(model_path)
    feature_cols = joblib.load(feature_cols_path)
    direction_encoder = joblib.load(direction_encoder_path)
    
    print("All artifacts loaded successfully.\n")

    # Load data (SAME path logic as training, adjusted for eval location)
    data_path = BASE_DIR.parent.parent / "data" / "merged_svc_data_2020_2024.parquet"
    print(f"Data path: {data_path}")
    
    if not data_path.exists():
        raise FileNotFoundError(f"Data file missing: {data_path}")

    df = load_data(data_path)

    # Drop SAME columns as training
    cols_to_drop = [
        "volume_15min",
        "vol_fwha2_cars",
        "vol_fwha3_pickups",
        "vol_fwha4_buses",
        "centreline_id"
    ]
    existing = [col for col in cols_to_drop if col in df.columns]
    if existing:
        print(f"Dropping columns: {existing}")
        df = df.drop(columns=existing)

    # Apply EXACT SAME preprocessing pipeline as training
    print("\n===== APPLYING TRAINING PIPELINE =====")
    df = define_congestion_label(df)
    X, y = engineer_features(df, feature_cols, direction_encoder)
    
    print(f"Processed data ready: X.shape={X.shape}, y.shape={y.shape}\n")

    # Evaluate using the SAME evaluation function as training
    evaluate_model(model, X, y)
    print("\n===== EVALUATION COMPLETE =====")


if __name__ == "__main__":
    main()
