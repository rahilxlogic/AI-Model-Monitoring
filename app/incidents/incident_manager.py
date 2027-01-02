from datetime import datetime
from app.database.db import get_connection


def create_incident(title, description, severity, source):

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

        cursor.execute("""
            INSERT INTO incidents (
                title, description, severity, source,
                status, created_at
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


def get_incident_by_id(incident_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM incidents WHERE id = ?
        """, (incident_id,))

        incident = cursor.fetchone()

        return dict(incident) if incident else None

    finally:
        connection.close()


def update_incident_status(incident_id, status):

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if status not in allowed_statuses:
        raise ValueError("Invalid incident status.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE incidents
            SET status = ?, updated_at = ?
            WHERE id = ?
        """, (
            status,
            datetime.now().isoformat(),
            incident_id
        ))

        connection.commit()

        if cursor.rowcount == 0:
            return {
                "updated": False,
                "message": "Incident not found."
            }

        return {
            "updated": True,
            "message": "Incident status updated successfully.",
            "incident": get_incident_by_id(incident_id)
        }

    finally:
        connection.close()


def assign_incident(incident_id, assigned_to):

    if not isinstance(assigned_to, str) or not assigned_to.strip():
        raise ValueError("Assignee name cannot be empty.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE incidents
            SET assigned_to = ?, updated_at = ?
            WHERE id = ?
        """, (
            assigned_to.strip(),
            datetime.now().isoformat(),
            incident_id
        ))

        connection.commit()

        if cursor.rowcount == 0:
            return {
                "updated": False,
                "message": "Incident not found."
            }

        return {
            "updated": True,
            "message": "Incident assigned successfully.",
            "incident": get_incident_by_id(incident_id)
        }

    finally:
        connection.close()