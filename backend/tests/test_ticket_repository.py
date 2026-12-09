"""Regression tests for ticket creation validation and numbering."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from db.migrate import run_migrations
from app.repositories import ticket_repo


BACKEND_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = BACKEND_DIR / "db" / "migrations"


class TicketRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "tickets.sqlite3"
        run_migrations(self.database, MIGRATIONS_DIR)

        connection = self.connect()
        try:
            connection.execute("INSERT INTO blocks (block_name) VALUES ('Block A')")
            connection.execute("INSERT INTO blocks (block_name) VALUES ('Block B')")
            connection.execute(
                "INSERT INTO floors (block_id, floor_name) VALUES (1, 'Ground')"
            )
            connection.execute(
                "INSERT INTO floors (block_id, floor_name) VALUES (2, 'Ground')"
            )
            connection.execute(
                "INSERT INTO venues (floor_id, venue_name) VALUES (1, 'Lab A')"
            )
            connection.execute(
                "INSERT INTO venues (floor_id, venue_name) VALUES (2, 'Lab B')"
            )
            connection.execute(
                "INSERT INTO authorities (authority_name) VALUES ('IT Support')"
            )
            connection.execute(
                "INSERT INTO portal_users (full_name, email, role) "
                "VALUES ('Test User', 'test@example.invalid', 'staff')"
            )
            connection.commit()
        finally:
            connection.close()

        self.connection_patch = patch.object(ticket_repo, "get_connection", self.connect)
        self.connection_patch.start()

    def tearDown(self):
        self.connection_patch.stop()
        self.temp_dir.cleanup()

    def connect(self):
        connection = sqlite3.connect(self.database, timeout=10)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def valid_ticket(self):
        return {
            "reporter_name": "Test Reporter",
            "reporter_email": "test@example.invalid",
            "block_id": 1,
            "floor_id": 1,
            "venue_id": 1,
            "authority_id": 1,
            "issue_title": "Projector not working",
            "issue_description": "The projector does not turn on in this room.",
            "priority": "medium",
        }

    def test_valid_ticket_creates_history_and_ticket_number(self):
        result = ticket_repo.create_ticket(self.valid_ticket(), "random-token", 1, "test-key-1", "test-hash-1")
        self.assertEqual(result["ticket_number"].split("-")[-1], "0001")
        self.assertEqual(result["status"], "open")

        connection = self.connect()
        try:
            history_count = connection.execute(
                "SELECT COUNT(*) FROM ticket_status_history WHERE ticket_id = ?",
                (result["ticket_id"],),
            ).fetchone()[0]
            self.assertEqual(history_count, 1)
        finally:
            connection.close()

    def test_mismatched_location_is_rejected_without_consuming_number(self):
        ticket = self.valid_ticket()
        ticket["block_id"] = 2  # floor and venue still belong to Block A

        with self.assertRaises(ValueError):
            ticket_repo.create_ticket(ticket, "random-token", 1, "test-key-2", "test-hash-2")

        connection = self.connect()
        try:
            counter_count = connection.execute(
                "SELECT COUNT(*) FROM ticket_counters"
            ).fetchone()[0]
            ticket_count = connection.execute(
                "SELECT COUNT(*) FROM tickets"
            ).fetchone()[0]
            self.assertEqual(counter_count, 0)
            self.assertEqual(ticket_count, 0)
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
