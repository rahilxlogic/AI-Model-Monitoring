def calculate_error_rate(total_requests, failed_requests):

    if (
        isinstance(total_requests, bool)
        or isinstance(failed_requests, bool)
        or not isinstance(total_requests, int)
        or not isinstance(failed_requests, int)
    ):
        raise ValueError("Request counts must be integers.")

    if total_requests < 0 or failed_requests < 0:
        raise ValueError("Request counts cannot be negative.")

    if failed_requests > total_requests:
        raise ValueError("Failed requests cannot exceed total requests.")

    if total_requests == 0:
        return 0.0

    error_rate = (failed_requests / total_requests) * 100

    return round(error_rate, 2)


def classify_error_rate(
    error_rate,
    warning_threshold=5,
    critical_threshold=10
):

    if (
        isinstance(error_rate, bool)
        or not isinstance(error_rate, (int, float))
        or not 0 <= error_rate <= 100
    ):
        raise ValueError("Error rate must be between 0 and 100.")

    if (
        warning_threshold < 0
        or critical_threshold <= warning_threshold
        or critical_threshold > 100
    ):
        raise ValueError("Invalid error rate thresholds.")

    if error_rate < warning_threshold:
        return "Normal"

    elif error_rate <= critical_threshold:
        return "Warning"

    else:
        return "Critical"
        
from app.database.db import get_connection


def get_error_monitoring_summary():

    connection = get_connection()

    result = connection.execute("""
        SELECT
            COUNT(*) AS total_requests,
            SUM(
                CASE
                    WHEN status = 'Failure' THEN 1
                    ELSE 0
                END
            ) AS failed_requests
        FROM request_logs
    """).fetchone()

    connection.close()

    total_requests = result["total_requests"]
    failed_requests = result["failed_requests"] or 0

    successful_requests = total_requests - failed_requests

    error_rate = calculate_error_rate(
        total_requests,
        failed_requests
    )

    status = classify_error_rate(error_rate)

    return {
        "total_requests": total_requests,
        "failed_requests": failed_requests,
        "successful_requests": successful_requests,
        "error_rate": error_rate,
        "status": status
    }