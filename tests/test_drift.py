import pytest
import numpy as np

from app.monitoring.drift import (
    calculate_psi,
    classify_drift,
    detect_data_drift
)


def test_normal_drift():
    reference = [1, 2, 3, 4, 5, 6]
    current = [1, 2, 3, 4, 5, 6]

    psi = calculate_psi(reference, current)

    assert psi == 0.0


def test_critical_drift():
    reference = [1, 2, 3, 4, 5, 6]
    current = [10, 11, 12, 13, 14, 15]

    psi = calculate_psi(reference, current)

    assert psi > 0.2


def test_classify_normal_drift():
    assert classify_drift(0.05) == "Normal"


def test_classify_warning_drift():
    assert classify_drift(0.15) == "Warning"


def test_classify_critical_drift():
    assert classify_drift(0.25) == "Critical"


def test_invalid_psi():
    with pytest.raises(ValueError):
        classify_drift(-0.5)


def test_invalid_empty_data():
    with pytest.raises(ValueError):
        calculate_psi([], [])


def test_data_drift_detection():

    # Create 30 observations for drift detection
    current_data = np.tile(
        [
            [5.1, 3.5, 1.4, 0.2],
            [4.9, 3.0, 1.4, 0.2],
            [5.0, 3.4, 1.5, 0.2]
        ],
        (10, 1)
    )

    result = detect_data_drift(current_data)

    assert "overall_psi" in result
    assert "status" in result
    assert "features" in result

    assert len(result["features"]) == 4
    assert result["status"] in ["Normal", "Warning", "Critical"]


def test_insufficient_data():

    current_data = np.array([
        [5.1, 3.5, 1.4, 0.2],
        [4.9, 3.0, 1.4, 0.2]
    ])

    result = detect_data_drift(current_data)

    assert result["status"] == "Insufficient Data"
    assert result["current_samples"] == 2
    assert result["minimum_samples_required"] == 30
    assert result["overall_psi"] is None