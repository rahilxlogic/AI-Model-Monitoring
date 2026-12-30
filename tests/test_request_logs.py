from app.database.db import get_connection


def test_successful_request_logged():

    connection = get_connection()

    result = connection.execute("""
        SELECT * FROM request_logs
        WHERE status = 'Success'
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    connection.close()

    assert result is not None
    assert result["prediction"] == "setosa"


def test_failed_request_logged():

    connection = get_connection()

    result = connection.execute("""
        SELECT * FROM request_logs
        WHERE status = 'Failure'
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    connection.close()

    assert result is not None
    assert result["error_message"] is not None