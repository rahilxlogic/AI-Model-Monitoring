import pytest

from app.monitoring.latency import classify_latency


def test_normal_latency():
    assert classify_latency(50) == "Normal"


def test_warning_latency():
    assert classify_latency(150) == "Warning"


def test_critical_latency():
    assert classify_latency(300) == "Critical"


def test_boundary_latency():
    assert classify_latency(100) == "Warning"
    assert classify_latency(250) == "Warning"


def test_invalid_latency():
    with pytest.raises(ValueError):
        classify_latency(-10)


def test_invalid_thresholds():
    with pytest.raises(ValueError):
        classify_latency(50, 250, 100)