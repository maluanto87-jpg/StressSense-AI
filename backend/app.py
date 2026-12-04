
import os
import joblib
import numpy as np
import pandas as pd

from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

MODEL_PATH = r"D:\StressSenseAI\models\stress_model.pkl"
model = None

try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print("SUCCESS: StressSense AI model loaded.")
    else:
        print("ERROR: Model file not found:", MODEL_PATH)
except Exception as exc:
    print("ERROR loading model:", exc)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "success",
        "message": "StressSense AI backend is running",
        "model_loaded": model is not None
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({
            "message": "Model not loaded. Check the model file."
        }), 503

    data = request.get_json(silent=True) or {}

    try:
        heart_rate = float(data["heartRate"])
        eda = float(data["eda"])
        temperature = float(data["temperature"])

        values = [heart_rate, eda, temperature]

        if not all(np.isfinite(v) for v in values):
            raise ValueError("Values must be finite numbers.")

        if heart_rate <= 0 or eda < 0 or not 0 <= temperature <= 50:
            raise ValueError("Enter valid sensor values.")

    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({
            "message": str(exc) or "Enter valid sensor values."
        }), 400

    # Match the 12 feature columns used during training.
    feature_names = [
        "eda_mean", "eda_std", "eda_min", "eda_max",
        "temp_mean", "temp_std", "temp_min", "temp_max",
        "hr_mean", "hr_std", "hr_min", "hr_max"
    ]

    sample = pd.DataFrame([[
        eda, 0.0, eda, eda,
        temperature, 0.0, temperature, temperature,
        heart_rate, 0.0, heart_rate, heart_rate
    ]], columns=feature_names)

    try:
        prediction = int(model.predict(sample)[0])
        probabilities = model.predict_proba(sample)[0]
        confidence = float(np.max(probabilities)) * 100

    except Exception:
        app.logger.exception("ML prediction failed")
        return jsonify({
            "message": "Prediction failed. Check the model features."
        }), 500

    label = (
        "Provisional stress-like pattern"
        if prediction == 1
        else "Provisional baseline-like pattern"
    )

    return jsonify({
        "status": "success",
        "message": "Model prediction generated",
        "prediction": prediction,
        "label": label,
        "confidence_percent": round(confidence, 2),
        "input": {
            "heartRate": heart_rate,
            "eda": eda,
            "temperature": temperature
        },
        "warning": (
            "Experimental prototype only. The model uses provisional "
            "timing labels from one participant. This is not a validated "
            "real-world stress assessment."
        )
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
