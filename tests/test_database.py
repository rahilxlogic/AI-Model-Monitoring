from app.database.db import get_connection


def test_prediction_saved_in_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM predictions
        ORDER BY id DESC
        LIMIT 1
    """)

    prediction = cursor.fetchone()

    connection.close()

    assert prediction is not None
    assert prediction["prediction"] == "setosa"
    assert prediction["status"] == "Success"
    assert prediction["latency"] >= 0