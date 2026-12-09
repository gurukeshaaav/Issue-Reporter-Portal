import sqlite3
from pathlib import Path

# Locate the backend folder
BASE_DIR = Path(__file__).resolve().parents[2]

# Database file location
DB_PATH = BASE_DIR / "data" / "csa_issues.db"


def get_connection():
    # Create the data folder if it doesn't exist
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
    DB_PATH,
    timeout=10
)

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    # Return database connection
    return connection
