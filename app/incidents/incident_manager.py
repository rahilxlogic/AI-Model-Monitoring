from datetime import datetime
from app.database.db import get_connection


def create_incident(
    title,
    description,
    severity,
    source
):
    """
    Create a new incident in the database.
    """

    if not title or not description or not source:
        raise ValueError("Incident details cannot be empty.")

    if severity not in ["Warning", "Critical"]:
        raise ValueError("Invalid incident severity.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Prevent duplicate active incidents
        cursor.execute("""
            SELECT id FROM incidents
            WHERE title = ?
            AND source = ?
            AND status IN ('Open', 'In Progress')
        """, (title, source))

        existing_incident = cursor.fetchone()

        if existing_incident:
            return {
                "created": False,
                "message": "An active incident already exists.",
                "incident_id": existing_incident["id"]
            }

        # Create new incident
        cursor.execute("""
            INSERT INTO incidents (
                title,
                description,
                severity,
                source,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            title,
            description,
            severity,
            source,
            "Open",
            datetime.now().isoformat()
        ))

        incident_id = cursor.lastrowid

        connection.commit()

        return {
            "created": True,
            "message": "Incident created successfully.",
            "incident_id": incident_id
        }

    finally:
        connection.close()


def get_all_incidents():
    """
    Retrieve all incidents from the database.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM incidents
            ORDER BY created_at DESC
        """)

        incidents = cursor.fetchall()

        return [dict(incident) for incident in incidents]

    finally:
        connection.close()