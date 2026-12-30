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