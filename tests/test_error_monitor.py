import pytest

from app.monitoring.error_monitor import (
    calculate_error_rate,
    classify_error_rate
)


def test_calculate_error_rate():
    assert calculate_error_rate(100, 10) == 10.0


def test_zero_error_rate():
    assert calculate_error_rate(100, 0) == 0.0


def test_no_requests():
    assert calculate_error_rate(0, 0) == 0.0


def test_calculate_error_rate_invalid_counts():
    with pytest.raises(ValueError):
        calculate_error_rate(100, 120)


def test_negative_requests():
    with pytest.raises(ValueError):
        calculate_error_rate(-10, 2)


def test_normal_error_rate():
    assert classify_error_rate(2) == "Normal"


def test_warning_error_rate():
    assert classify_error_rate(7) == "Warning"


def test_critical_error_rate():
    assert classify_error_rate(15) == "Critical"


def test_error_rate_boundary():
    assert classify_error_rate(5) == "Warning"
    assert classify_error_rate(10) == "Warning"


def test_invalid_error_rate():
    with pytest.raises(ValueError):
        classify_error_rate(110)


def test_invalid_thresholds():
    with pytest.raises(ValueError):
        classify_error_rate(5, 10, 5)