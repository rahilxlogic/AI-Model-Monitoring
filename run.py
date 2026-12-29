from app import create_app
from app.database.db import initialize_database

app = create_app()

if __name__ == "__main__":

    initialize_database()

    app.run(debug=True)