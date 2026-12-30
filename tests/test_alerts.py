from app.monitoring.alerts import generate_alerts


def test_critical_alert(monkeypatch):

    def fake_create_incident(**kwargs):
        return {
            "created": True,
            "incident_id": 1
        }

    monkeypatch.setattr(
        "app.monitoring.alerts.create_incident",
        fake_create_incident
    )

    latency = {"status": "Critical"}
    errors = {"status": "Normal"}
    drift = {"status": "Insufficient Data"}

    alerts = generate_alerts(latency, errors, drift)

    assert len(alerts) == 1
    assert alerts[0]["severity"] == "Critical"


def test_warning_alert(monkeypatch):

    def fake_create_incident(**kwargs):
        return {
            "created": True,
            "incident_id": 2
        }

    monkeypatch.setattr(
        "app.monitoring.alerts.create_incident",
        fake_create_incident
    )

    latency = {"status": "Normal"}
    errors = {"status": "Warning"}
    drift = {"status": "Normal"}

    alerts = generate_alerts(latency, errors, drift)

    assert len(alerts) == 1
    assert alerts[0]["severity"] == "Warning"


def test_no_alert_for_normal_status():

    latency = {"status": "Normal"}
    errors = {"status": "Normal"}
    drift = {"status": "Insufficient Data"}

    alerts = generate_alerts(latency, errors, drift)

    assert len(alerts) == 0


def test_multiple_critical_alerts(monkeypatch):

    def fake_create_incident(**kwargs):
        return {
            "created": True,
            "incident_id": 3
        }

    monkeypatch.setattr(
        "app.monitoring.alerts.create_incident",
        fake_create_incident
    )

    latency = {"status": "Critical"}
    errors = {"status": "Critical"}
    drift = {"status": "Critical"}

    alerts = generate_alerts(latency, errors, drift)

    assert len(alerts) == 3