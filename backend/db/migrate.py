"""Apply numbered SQLite schema migrations safely and idempotently."""

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = BASE_DIR / "db" / "migrations"
DATABASE_PATH = BASE_DIR / "data" / "csa_issues.db"


def run_migrations(
    database_path: Path | str = DATABASE_PATH,
    migrations_dir: Path | str = MIGRATIONS_DIR,
) -> None:
    """Apply each unapplied SQL migration exactly once.

    Optional paths make the runner testable against disposable databases.
    Existing migration filenames and history are deliberately preserved.
    """
    database_path = Path(database_path)
    migrations_dir = Path(migrations_dir)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path, timeout=10)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                migration_id INTEGER PRIMARY KEY AUTOINCREMENT,
                migration_name TEXT NOT NULL UNIQUE,
                applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()

        applied = {
            row[0]
            for row in connection.execute(
                "SELECT migration_name FROM schema_migrations"
            ).fetchall()
        }

        for migration_file in sorted(migrations_dir.glob("*.sql")):
            migration_name = migration_file.name
            if migration_name in applied:
                print(f"Skipping: {migration_name} (already applied)")
                continue

            print(f"Running: {migration_name}")
            sql = migration_file.read_text(encoding="utf-8-sig")

            try:
                # executescript starts the transaction explicitly. The
                # migration record is written in the same transaction.
                connection.executescript("BEGIN IMMEDIATE;\n" + sql)
                connection.execute(
                    "INSERT INTO schema_migrations (migration_name) VALUES (?)",
                    (migration_name,),
                )
                connection.commit()
            except Exception:
                connection.rollback()
                raise

            applied.add(migration_name)
            print(f"Completed: {migration_name}")

        print("\nAll migrations checked successfully!")
    except Exception as error:
        connection.rollback()
        print(f"Migration failed: {error}")
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    run_migrations()
