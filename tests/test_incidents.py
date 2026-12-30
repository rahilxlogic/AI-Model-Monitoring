from app.database.db import get_connection
from app.incidents.incident_manager import create_incident, get_all_incidents


def test_create_incident():

    result = create_incident(
        title="High Latency Detected",
        description="Prediction latency exceeded the critical threshold.",
        severity="Critical",
        source="Latency Monitoring"
    )

    assert result["created"] is True
    assert result["incident_id"] is not None


def test_duplicate_incident():

    first = create_incident(
        title="High Error Rate",
        description="Error rate exceeded the critical threshold.",
        severity="Critical",
        source="Error Monitoring"
    )

    second = create_incident(
        title="High Error Rate",
        description="Error rate exceeded the critical threshold.",
        severity="Critical",
        source="Error Monitoring"
    )

    assert second["created"] is False
    assert second["incident_id"] == first["incident_id"]


def test_get_all_incidents():

    incidents = get_all_incidents()

    assert isinstance(incidents, list)