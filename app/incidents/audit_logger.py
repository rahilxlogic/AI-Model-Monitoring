from datetime import datetime
from app.database.db import get_connection


def record_audit_log(
    incident_id,
    action,
    old_value=None,
    new_value=None,
    performed_by="System"
):
    """Record an incident-related action in the audit log."""

    if not isinstance(action, str) or not action.strip():
        raise ValueError("Action must be a non-empty string.")

    if not isinstance(performed_by, str) or not performed_by.strip():
        raise ValueError("Performed by must be a non-empty string.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO audit_logs (
                incident_id,
                action,
                old_value,
                new_value,
                performed_by,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            incident_id,
            action.strip(),
            old_value,
            new_value,
            performed_by.strip(),
            datetime.now().isoformat()
        ))

        connection.commit()

        return True

    finally:
        connection.close()


def get_incident_audit_logs(incident_id):
    """Retrieve audit history for a specific incident."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM audit_logs
            WHERE incident_id = ?
            ORDER BY created_at ASC, id ASC
        """, (incident_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()