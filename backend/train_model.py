
import os
import json
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer

DATA_FILE = r"D:\StressSenseAI\data\training_features.csv"
MODEL_DIR = r"D:\StressSenseAI\models"
MODEL_FILE = os.path.join(MODEL_DIR, "stress_model.pkl")
INFO_FILE = os.path.join(MODEL_DIR, "model_info.json")


def main():
    if not os.path.exists(DATA_FILE):
        print("Training dataset not found:", DATA_FILE)
        return

    df = pd.read_csv(DATA_FILE)

    if "label" not in df.columns:
        print("Dataset must contain a label column.")
        return

    df = df.dropna(subset=["label"])

    X = df.drop(columns=["label"])
    y = df["label"].astype(int)

    if y.nunique() < 2 or y.value_counts().min() < 2:
        print("Not enough examples in both classes.")
        return

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = make_pipeline(
        SimpleImputer(strategy="median"),
        RandomForestClassifier(
            n_estimators=100,
            max_depth=5,
            class_weight="balanced",
            random_state=42,
            n_jobs=1
        )
    )

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_FILE)

    info = {
        "model_type": "RandomForestClassifier",
        "features": list(X.columns),
        "labels": {
            "0": "Provisional baseline",
            "1": "Provisional TSST stress period"
        },
        "test_accuracy": round(float(accuracy), 4),
        "training_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "warning": (
            "Prototype only. Labels are derived from questionnaire "
            "timings for one participant, not verified WESAD labels. "
            "Test accuracy is not evidence of general stress detection."
        )
    }

    with open(INFO_FILE, "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)

    print("\nModel training completed.")
    print("Model saved to:", MODEL_FILE)
    print("Model info saved to:", INFO_FILE)
    print("Holdout accuracy:", round(accuracy * 100, 2), "%")
    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Baseline", "Provisional stress"],
        zero_division=0
    ))
    print("\nImportant: this is a small, timing-labelled prototype.")


if __name__ == "__main__":
    main()
