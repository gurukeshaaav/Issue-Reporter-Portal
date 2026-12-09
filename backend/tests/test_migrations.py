"""Regression tests for migration ordering, idempotency, and rollback."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from db.migrate import run_migrations


BACKEND_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = BACKEND_DIR / "db" / "migrations"


class MigrationRunnerTests(unittest.TestCase):
    def test_fresh_database_migrates_and_second_run_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "fresh.sqlite3"

            run_migrations(database, MIGRATIONS_DIR)
            run_migrations(database, MIGRATIONS_DIR)

            connection = sqlite3.connect(database)
            try:
                migration_count = connection.execute(
                    "SELECT COUNT(*) FROM schema_migrations"
                ).fetchone()[0]
                self.assertEqual(migration_count, 17)

                columns = {
                    row[1]
                    for row in connection.execute("PRAGMA table_info(tickets)")
                }
                self.assertIn("portal_user_id", columns)
                self.assertEqual(
                    sum(column == "portal_user_id" for column in columns), 1
                )

                tables = {
                    row[0]
                    for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    )
                }
                self.assertIn("portal_user_roles", tables)
                self.assertIn("ticket_status_history", tables)
            finally:
                connection.close()

    def test_reference_seeds_are_complete_and_repeatable(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Path(temp_dir) / "reference_data.sqlite3"
            run_migrations(database, MIGRATIONS_DIR)
            connection = sqlite3.connect(database)
            try:
                seeds_dir = MIGRATIONS_DIR.parent / "seeds"
                seed_files = sorted(seeds_dir.glob("*.sql"))
                for seed_file in seed_files:
                    connection.executescript(seed_file.read_text(encoding="utf-8"))
                for seed_file in seed_files:
                    connection.executescript(seed_file.read_text(encoding="utf-8"))

                block_count = connection.execute(
                    "SELECT COUNT(*) FROM blocks"
                ).fetchone()[0]
                authority_count = connection.execute(
                    "SELECT COUNT(*) FROM authorities"
                ).fetchone()[0]
                venue_count = connection.execute(
                    "SELECT COUNT(*) FROM venues"
                ).fetchone()[0]
                self.assertEqual(block_count, 5)
                self.assertEqual(authority_count, 9)
                self.assertGreater(venue_count, 0)
            finally:
                connection.close()

    def test_failed_migration_rolls_back_schema_and_history(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            migrations = root / "migrations"
            migrations.mkdir()
            database = root / "rollback.sqlite3"
            (migrations / "001_broken.sql").write_text(
                "CREATE TABLE should_rollback (id INTEGER);\n"
                "INSERT INTO missing_table VALUES (1);\n",
                encoding="utf-8",
            )

            with self.assertRaises(sqlite3.Error):
                run_migrations(database, migrations)

            connection = sqlite3.connect(database)
            try:
                table = connection.execute(
                    """SELECT 1 FROM sqlite_master
                       WHERE type='table' AND name='should_rollback'"""
                ).fetchone()
                self.assertIsNone(table)
                applied = connection.execute(
                    "SELECT COUNT(*) FROM schema_migrations"
                ).fetchone()[0]
                self.assertEqual(applied, 0)
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
