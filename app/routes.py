from flask import Blueprint, jsonify, request
from app.ml.predictor import make_prediction
from app.database.db import get_connection, record_request
from app.monitoring.error_monitor import get_error_monitoring_summary
from app.monitoring.latency import get_latency_monitoring_summary
from app.monitoring.drift import detect_data_drift
from app.monitoring.alerts import generate_alerts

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

    start_time = time.perf_counter()

    data = request.get_json(silent=True)

    features = data.get("features") if isinstance(data, dict) else None

    input_data = json.dumps(data) if data is not None else None

    try:

        if not isinstance(data, dict):

            raise ValueError("Request must contain valid JSON.")

        if not isinstance(features, list) or len(features) != 4:

            raise ValueError("Exactly four features are required.")

        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in features
        ):

            raise ValueError("All features must be finite numbers.")

        prediction = make_prediction(features)

        latency = (time.perf_counter() - start_time) * 1000

        # Save successful prediction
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

        # Record successful API request
        record_request(
            json.dumps(features),
            prediction,
            latency,
            "Success"
        )

        return jsonify({
            "prediction": prediction,
            "latency_ms": round(latency, 3),
            "status": "Success"
        }), 200

    except ValueError as error:

        latency = (time.perf_counter() - start_time) * 1000

        record_request(
            input_data,
            None,
            latency,
            "Failure",
            str(error)
        )

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:

        latency = (time.perf_counter() - start_time) * 1000

        record_request(
            input_data,
            None,
            latency,
            "Failure",
            "Internal server error."
        )

        return jsonify({
            "error": "Prediction failed."
        }), 500
            
@main.route("/monitoring/errors", methods=["GET"])
def error_monitoring():

    summary = get_error_monitoring_summary()

    return jsonify(summary), 200

@main.route("/monitoring/latency", methods=["GET"])
def latency_monitoring():
    summary = get_latency_monitoring_summary()
    return jsonify(summary), 200

@main.route("/monitoring/drift", methods=["GET"])
def data_drift_monitoring():

    from app.database.db import get_connection

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT input_data
            FROM predictions
            ORDER BY created_at DESC
        """)

        records = cursor.fetchall()

        if not records:
            return jsonify({
                "error": "No prediction data available for drift detection."
            }), 400

        import json

        current_data = [
            json.loads(record["input_data"])
            for record in records
        ]

        result = detect_data_drift(current_data)

        return jsonify(result), 200

    finally:
        connection.close()

@main.route("/monitoring/alerts", methods=["GET"])
def monitoring_alerts():

    # 1. Get latency monitoring results
    latency_summary = get_latency_monitoring_summary()

    # 2. Get error monitoring results
    error_summary = get_error_monitoring_summary()

    # 3. Get prediction data for drift detection
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT input_data
            FROM predictions
            ORDER BY created_at DESC
        """)

        records = cursor.fetchall()

        if records:

            current_data = [
                json.loads(record["input_data"])
                for record in records
            ]

            drift_summary = detect_data_drift(current_data)

        else:

            drift_summary = {
                "overall_psi": None,
                "status": "Insufficient Data",
                "current_samples": 0,
                "minimum_samples_required": 30,
                "message": "No prediction data available."
            }

    finally:
        connection.close()

    # 4. Generate alerts and incidents
    alerts = generate_alerts(
        latency_summary,
        error_summary,
        drift_summary
    )

    # 5. Return complete monitoring results
    return jsonify({
        "message": "Monitoring alerts checked successfully.",
        "monitoring": {
            "latency": latency_summary,
            "errors": error_summary,
            "drift": drift_summary
        },
        "total_alerts": len(alerts),
        "alerts": alerts
    }), 200