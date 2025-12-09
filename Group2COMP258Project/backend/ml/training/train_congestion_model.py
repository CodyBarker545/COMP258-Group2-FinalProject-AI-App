"""

This module contains our functions and classes for training the congestion prediction model.

"""

#Importing necesssary libs
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib

from tf_keras import Sequential
from tf_keras.layers import Dense
from tf_keras.optimizers import Adam
from tf_keras.callbacks import EarlyStopping

#***** Loading Data *****
def load_data(path="../../data/merged_svc_data_2020_2024.parquet"):
    """
    Loading dataset from parquet file
    """

    print("Loading data...")
    df = pd.read_parquet(path)
    print("Data loaded successfully.")
    print(f"Dataset shape: {df.shape}")
    return df

#*************************************

#***** Defining Congestion Label *****
def define_congestion_label(df):
    """
    Defining congestion label based on speed thresholds
    """

    print("\nDefining congestion label...")

    #Columns representing speed below decided threshold
    low_speed_cols = [
        "vol_1_19kph",
        "vol_20_25kph",
        "vol_26_30kph",
        "vol_31_35kph",
        "vol_36_40kph"
    ]

    #Calculating total volume
    speed_cols = [
        col for col in df.columns
        if col.startswith("vol_")
        and "kph" in col
        and "fwha" not in col
    ]

    print(f"Detected {len(speed_cols)} speed columns for volume calculation.")


    #Computing volumes
    df["low_speed_vol"] = df[low_speed_cols].sum(axis=1)
    df["total_vol"] = df[speed_cols].sum(axis=1)

    #Dropping rows with zero total volume to avoid division by zero
    df = df[df["total_vol"] > 0].copy()


    #Creating low speed ratio feature (percentage of total vehicle count moving below threshold)
    df["low_speed_ratio"] = df["low_speed_vol"] / df["total_vol"]

    #Defining congestion label based on low speed ratio threshold of 0.5
    df["congested"] = (df["low_speed_ratio"] >= 0.5).astype(int)

    print("Congestion label defined.")

    return df

#*************************************

#******* Engineering Features ********
def engineer_features(df):
    """
    Engineering features for model training.
    """

    print("\nEngineering features...")

    #Creating time-based hour and weekday features
    df["hour"] = pd.to_datetime(df["time_start"]).dt.hour
    df["weekday"] = pd.to_datetime(df["time_start"]).dt.weekday

    #Selecting relevant features for model training
    feature_cols = [
        "latitude",
        "longitude",
        "direction",
        "hour",
        "weekday",
        "total_vol"
    ]

    #Extracting features and target variable
    X = df[feature_cols]
    y = df["congested"]

    #Encoding categorical features
    encoded_direction = LabelEncoder()
    X["direction"] = encoded_direction.fit_transform(X["direction"])

    print("Features engineered.")
    
    return X, y, encoded_direction

#*************************************

#***** Scaling & Splitting Data ******
def split_data(X, y):
    """Splitting data into training and testing sets.
    """

    print("\nSplitting data...")

    #Splitting into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    print("Data split.")

    return X_train, X_test, y_train, y_test

#*************************************

#********* TensorFlow Model **********
def train_tf_model(X_train, y_train):
    """
    Training a TensorFlow MLP using the preprocessed data
    Returns the trained TF model and fitted preprocessor
    """

    print("\nTraining TF Model...")

    #Preprocessing
    numeric_features = ["latitude", "longitude", "hour", "weekday", "total_vol"]
    categorical_features = ["direction"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", Pipeline([
                ("imputer", SimpleImputer(strategy='mean')),
                ("scaler", StandardScaler())
            ]), numeric_features)
        ],
        remainder='passthrough'  #Keeping encoded direction
    )

    X_train_processed = preprocessor.fit_transform(X_train)

    #Building TF MLP
    model = Sequential([
        Dense(128, activation="tanh", input_shape=(X_train_processed.shape[1],)),
        Dense(64, activation="tanh"),
        Dense(1, activation="sigmoid")
    ])

    #Compiling model
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss="binary_crossentropy",
        metrics=["accuracy"]
    )

    #Early stopping
    callbacks=[
    EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
        )
    ]

    #Training model
    model.fit(
        X_train_processed,
        y_train.values,
        epochs=50,
        batch_size=512,
        validation_split=0.2,
        callbacks=callbacks,
        verbose=2
    )

    print("TF Model training completed.\n")

    return model, preprocessor

#*************************************

#******* Evaluating TF Model *********
def evaluate_tf_model(model, preprocessor, X_test, y_test):
    """
    Evaluating the trained TF model on the test set.
    """

    print("\nEvaluating TF model...")

    #Preprocessing test data
    X_test_processed = preprocessor.transform(X_test)

    #Making predictions
    y_pred_prob = model.predict(X_test_processed)
    y_pred = (y_pred_prob >= 0.5).astype(int)

    #Calculating evaluation metrics
    accuracy = accuracy_score(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred)
    class_report = classification_report(y_test, y_pred)

    print(f"TF Model Accuracy: {accuracy:.4f}\n")
    print("TF Model Confusion Matrix:")
    print(conf_matrix)
    print("\nTF Model Classification Report:")
    print(class_report)

#*************************************

#******** Saving TF Model ************
def save_tf_model(
        model,
        preprocessor,
        feature_names,
        direction_encoder,
        model_path="../models/tf_congestion_model.keras",
        preprocessor_path="../models/tf_preprocessor.pkl",
        features_path="../models/tf_feature_cols.pkl",
        direction_encoder_path="../models/tf_direction_encoder.pkl"
):
    """
    Saving the trained TF model, preprocessor, feature names, and direction encoder to disk.
    """

    print("\nSaving TF model, preprocessor, feature names, and direction encoder...")

    model.save(model_path)
    joblib.dump(preprocessor, preprocessor_path)
    joblib.dump(feature_names, features_path)
    joblib.dump(direction_encoder, direction_encoder_path)

    print("TF Model, preprocessor, feature names, and direction encoder saved successfully.")

#*************************************

#*** Training Model w/ GridSearch ****
def train_model(X_train, y_train):
    """
    Training MLPClassifier model with GridSearchCV for hyperparameter tuning.
    """

    print("\nTraining model with GridSearchCV...")

    #Creating pipeline with MLPClassifier
    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy='mean')),
        ("scaler", StandardScaler()),
        ("mlp", MLPClassifier(max_iter=200, random_state=42))
    ])

    #Defining hyperparameter grid
    param_grid = {
        'mlp__hidden_layer_sizes': [(128, 64)], #before: [(64,), (128,), (128, 64)]
        'mlp__activation': ['tanh'],                #before: ['relu', 'tanh']
        'mlp__solver': ['sgd'],
        'mlp__alpha': [0.0001, 0.001],
        'mlp__learning_rate_init': [0.01]    #before: [0.001, 0.01]
    }

    #Setting up GridSearchCV
    grid_search = GridSearchCV(estimator=pipeline, param_grid=param_grid, 
                               scoring='accuracy', cv=3, n_jobs=-1, verbose=2)

    #Fitting model
    grid_search.fit(X_train, y_train)

    print("Model training completed.")
    print(f"Best parameters: {grid_search.best_params_}\n")

    #Returning best estimator
    best_model = grid_search.best_estimator_

    return best_model

#*************************************

#****** Evaluating Model *************
def evaluate_model(model, X_test_scaled, y_test):
    """
    Evaluating the trained model on the test set.
    """

    print("\nEvaluating model...")

    #Making predictions
    y_pred = model.predict(X_test_scaled)

    #Calculating evaluation metrics
    accuracy = accuracy_score(y_test, y_pred)
    conf_matrix = confusion_matrix(y_test, y_pred)
    class_report = classification_report(y_test, y_pred)

    print(f"Accuracy: {accuracy:.4f}\n")
    print("Confusion Matrix:")
    print(conf_matrix)
    print("\nClassification Report:")
    print(class_report)

#*************************************

#*********** Saving Model ************
def save_model(model, feature_names, direction_encoder, model_path="../models/congestion_model.pkl", features_path="../models/feature_cols.pkl", direction_encoder_path="../models/direction_encoder.pkl"):
    """
    Saving the trained model, feature names, and direction encoder to disk.
    """

    print("\nSaving model, feature names, and direction encoder...")

    joblib.dump(model, model_path)
    #joblib.dump(scaler, scaler_path)
    #joblib.dump(imputer, imputer_path)
    joblib.dump(feature_names, features_path)
    joblib.dump(direction_encoder, direction_encoder_path)

    print("Model, feature names, and direction encoder saved successfully.")

#*************************************

#************ Main Function **********
def main():
    #Loading data
    df = load_data()

    #Dropping columns
    cols_to_drop = [
        "volume_15min",
        "vol_fwha2_cars",
        "vol_fwha3_pickups",
        "vol_fwha4_buses",
        "centreline_id"
    ]

    existing = [col for col in cols_to_drop if col in df.columns]
    print(f"Dropping columns: {existing}")
    df = df.drop(columns=existing)

    #Defining congestion label
    df = define_congestion_label(df)
    

    #Engineering features
    X, y, direction_encoder = engineer_features(df)

    #Splitting data
    (X_train, X_test, y_train, y_test) = split_data(X, y)

    
    #Training model
    model = train_model(X_train, y_train)
    #Evaluating model
    evaluate_model(model, X_test, y_test)

    #Saving model, scaler, and feature names
    save_model(model, X.columns.tolist(), direction_encoder)
    
    
    """
    #Training TF model
    tf_model, preprocessor = train_tf_model(X_train, y_train)

    #Evaluating TF model
    evaluate_tf_model(tf_model, preprocessor, X_test, y_test)

    #Saving TF model, preprocessor, feature names, and direction encoder
    save_tf_model(tf_model, preprocessor, X.columns.tolist(), direction_encoder)

    """

if __name__ == "__main__":
    main()