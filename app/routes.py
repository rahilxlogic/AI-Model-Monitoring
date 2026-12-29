from flask import Blueprint, jsonify, request
from app.ml.predictor import make_prediction
from app.database.db import get_connection
import time
import json
import math

main = Blueprint("main", __name__)


@main.route("/")
def home():
    return jsonify({
        "message": "AI Model Monitoring and Incident Response System",
        "status": "Running"
    })


@main.route("/health")
def health():
    return jsonify({
        "status": "Healthy",
        "application": "AI Model Monitoring System"
    })


@main.route("/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "Request must contain valid JSON."
            }), 400

        features = data.get("features")

        if not isinstance(features, list) or len(features) != 4:
            return jsonify({
                "error": "Exactly four features are required."
            }), 400

        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in features
        ):
            return jsonify({
                "error": "All features must be finite numbers."
            }), 400

        start_time = time.perf_counter()

        prediction = make_prediction(features)

        latency = (time.perf_counter() - start_time) * 1000

        connection = get_connection()

        connection.execute("""
            INSERT INTO predictions
            (input_data, prediction, latency, status)
            VALUES (?, ?, ?, ?)
        """, (
            json.dumps(features),
            prediction,
            latency,
            "Success"
        ))

        connection.commit()
        connection.close()

        return jsonify({
            "prediction": prediction,
            "latency_ms": round(latency, 3),
            "status": "Success"
        }), 200

    except Exception as error:

        return jsonify({
            "error": "Prediction failed.",
            "details": str(error)
        }), 500