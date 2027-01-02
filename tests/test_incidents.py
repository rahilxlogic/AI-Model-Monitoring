from app.database.db import get_connection
from app.incidents.incident_manager import (
    create_incident,
    get_all_incidents,
    get_incident_by_id,
    update_incident_status,
    assign_incident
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

def test_get_incident_by_id():

    result = create_incident(
        "Test Incident Retrieval",
        "Testing individual incident retrieval.",
        "Critical",
        "Test Retrieval"
    )

    incident = get_incident_by_id(result["incident_id"])

    assert incident is not None
    assert incident["title"] == "Test Incident Retrieval"


def test_update_incident_status():

    result = create_incident(
        "Test Status Update",
        "Testing status updates.",
        "Warning",
        "Test Status"
    )

    incident_id = result["incident_id"]

    updated = update_incident_status(
        incident_id,
        "In Progress"
    )

    assert updated["updated"] is True
    assert updated["incident"]["status"] == "In Progress"


def test_invalid_incident_status():

    try:
        update_incident_status(11, "Invalid Status")
        assert False, "Expected ValueError"
    except ValueError:
        assert True


def test_assign_incident():

    result = create_incident(
        "Test Incident Assignment",
        "Testing incident assignment.",
        "Critical",
        "Test Assignment"
    )

    incident_id = result["incident_id"]

    updated = assign_incident(
        incident_id,
        "Project Administrator"
    )

    assert updated["updated"] is True
    assert updated["incident"]["assigned_to"] == "Project Administrator"


def test_invalid_assignee():

    try:
        assign_incident(11, "")
        assert False, "Expected ValueError"
    except ValueError:
        assert True


def test_update_nonexistent_incident():

    result = update_incident_status(
        -1,
        "Resolved"
    )

    assert result["updated"] is False
    assert result["message"] == "Incident not found."