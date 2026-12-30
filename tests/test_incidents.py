from app.database.db import get_connection
from app.incidents.incident_manager import (
    create_incident,
    get_all_incidents
)


def cleanup_incident(title, source):
    """Remove test incidents before and after testing."""

    connection = get_connection()

    try:
        connection.execute(
            "DELETE FROM incidents WHERE title = ? AND source = ?",
            (title, source)
        )
        connection.commit()
    finally:
        connection.close()


def test_create_incident():

    title = "High Latency Detected"
    source = "Latency Monitoring"

    cleanup_incident(title, source)

    try:
        result = create_incident(
            title=title,
            description="Prediction latency exceeded the critical threshold.",
            severity="Critical",
            source=source
        )

        assert result["created"] is True
        assert result["incident_id"] is not None

    finally:
        cleanup_incident(title, source)


def test_duplicate_incident():

    title = "High Error Rate"
    source = "Error Monitoring"

    cleanup_incident(title, source)

    try:
        first = create_incident(
            title=title,
            description="Error rate exceeded the critical threshold.",
            severity="Critical",
            source=source
        )

        second = create_incident(
            title=title,
            description="Error rate exceeded the critical threshold.",
            severity="Critical",
            source=source
        )

        assert first["created"] is True
        assert second["created"] is False
        assert second["incident_id"] == first["incident_id"]

    finally:
        cleanup_incident(title, source)


def test_get_all_incidents():

    incidents = get_all_incidents()

    assert isinstance(incidents, list)