import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parents[2] / "monitoring.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Successful prediction records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_data TEXT NOT NULL,
            prediction TEXT NOT NULL,
            latency REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Records for all API requests
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS request_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            input_data TEXT,
            prediction TEXT,
            latency REAL,
            status TEXT NOT NULL,
            error_message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Incident management records
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            source TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            assigned_to TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
    """)

    # Safely upgrade an existing incidents table
    cursor.execute("PRAGMA table_info(incidents)")
    existing_columns = [
        column["name"] for column in cursor.fetchall()
    ]

    if "assigned_to" not in existing_columns:
        cursor.execute("""
            ALTER TABLE incidents
            ADD COLUMN assigned_to TEXT
        """)

    if "updated_at" not in existing_columns:
        cursor.execute("""
            ALTER TABLE incidents
            ADD COLUMN updated_at TEXT
        """)
            # Audit logs for incident tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            old_value TEXT,
            new_value TEXT,
            performed_by TEXT NOT NULL DEFAULT 'System',
            created_at TEXT NOT NULL,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        )
    """)
    connection.commit()
    connection.close()

    print("Database initialized successfully!")


def record_request(
    input_data,
    prediction,
    latency,
    status,
    error_message=None
):

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO request_logs
            (input_data, prediction, latency, status, error_message)
            VALUES (?, ?, ?, ?, ?)
        """, (
            input_data,
            prediction,
            latency,
            status,
            error_message
        ))

        connection.commit()

    finally:
        connection.close()