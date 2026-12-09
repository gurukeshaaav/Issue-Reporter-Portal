import sqlite3
from pathlib import Path

# Locate the backend directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Define paths
SEEDS_DIR = BASE_DIR / "db" / "seeds"
DATABASE_PATH = BASE_DIR / "data" / "csa_issues.db"


def run_seeds():
    # Check whether the database exists
    if not DATABASE_PATH.exists():
        print("Database not found. Run migrations first.")
        return

    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        seed_files = sorted(SEEDS_DIR.glob("*.sql"))

        if not seed_files:
            print("No seed files found.")
            return

        for seed_file in seed_files:
            print(f"Running: {seed_file.name}")

            sql = seed_file.read_text(encoding="utf-8")
            connection.executescript(sql)

            print(f"Completed: {seed_file.name}")

        print("\nAll seed data inserted successfully!")

    except sqlite3.Error as error:
        print(f"Seed execution failed: {error}")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    run_seeds()
