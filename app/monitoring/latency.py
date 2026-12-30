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