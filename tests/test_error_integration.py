from app.monitoring.error_monitor import get_error_monitoring_summary


def test_error_monitoring_summary():

    summary = get_error_monitoring_summary()

    assert "total_requests" in summary
    assert "failed_requests" in summary
    assert "successful_requests" in summary
    assert "error_rate" in summary
    assert "status" in summary

    assert summary["total_requests"] == (
        summary["successful_requests"]
        + summary["failed_requests"]
    )

    assert 0 <= summary["error_rate"] <= 100

    assert summary["status"] in [
        "Normal",
        "Warning",
        "Critical"
    ]