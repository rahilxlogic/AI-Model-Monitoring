import math


def classify_latency(
    latency_ms,
    warning_threshold=100,
    critical_threshold=250
):

    if (
        isinstance(latency_ms, bool)
        or not isinstance(latency_ms, (int, float))
        or not math.isfinite(latency_ms)
        or latency_ms < 0
    ):
        raise ValueError("Latency must be a finite non-negative number.")

    if warning_threshold < 0 or critical_threshold <= warning_threshold:
        raise ValueError("Invalid latency thresholds.")

    if latency_ms < warning_threshold:
        return "Normal"

    elif latency_ms <= critical_threshold:
        return "Warning"

    else:
        return "Critical"

from app.database.db import get_connection


def get_latency_monitoring_summary():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_requests,
                AVG(latency) AS average_latency,
                MIN(latency) AS minimum_latency,
                MAX(latency) AS maximum_latency,
                SUM(CASE WHEN latency > 250 THEN 1 ELSE 0 END)
                    AS slow_requests
            FROM predictions
        """)

        result = cursor.fetchone()

        total_requests = result["total_requests"]

        if total_requests == 0:
            return {
                "total_requests": 0,
                "average_latency": 0,
                "minimum_latency": 0,
                "maximum_latency": 0,
                "slow_requests": 0,
                "status": "Normal"
            }

        average_latency = round(result["average_latency"], 2)

        status = classify_latency(average_latency)

        return {
            "total_requests": total_requests,
            "average_latency": average_latency,
            "minimum_latency": round(result["minimum_latency"], 2),
            "maximum_latency": round(result["maximum_latency"], 2),
            "slow_requests": result["slow_requests"],
            "status": status
        }

    finally:
        connection.close()