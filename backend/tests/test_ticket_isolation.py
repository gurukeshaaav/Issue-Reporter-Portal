"""Regression tests for cross-user and cross-authority ticket isolation."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from db.migrate import run_migrations
from app.repositories import ticket_repo


BACKEND = Path(__file__).resolve().parents[1]
MIGRATIONS = BACKEND / "db" / "migrations"


class TicketIsolationTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "isolation.sqlite3"

        run_migrations(self.db, MIGRATIONS)

        connection = self.connect()

        connection.execute(
            "INSERT INTO authorities (authority_name) VALUES ('IT Support')"
        )
        connection.execute(
            "INSERT INTO authorities (authority_name) VALUES ('Electrical Maintenance')"
        )

        connection.execute(
            """INSERT INTO portal_users
               (user_id, full_name, email, role)
               VALUES (1, 'Staff One', 'staff1@example.invalid', 'staff')"""
        )
        connection.execute(
            """INSERT INTO portal_users
               (user_id, full_name, email, role)
               VALUES (2, 'Staff Two', 'staff2@example.invalid', 'staff')"""
        )
        connection.execute(
            """INSERT INTO portal_users
               (user_id, full_name, email, role, authority_id)
               VALUES (99, 'Admin', 'admin@example.invalid', 'admin', 1)"""
        )

        connection.execute(
            """INSERT INTO tickets
               (ticket_number, reporter_name, reporter_token,
                block_id, floor_id, venue_id, authority_id,
                issue_title, issue_description, status, portal_user_id)
               VALUES
               ('CSA-TEST-0001', 'Reporter One', 'token-one',
                1, 1, 1, 1, 'IT issue', 'Description for IT issue',
                'open', 1)"""
        )

        connection.execute(
            """INSERT INTO tickets
               (ticket_number, reporter_name, reporter_token,
                block_id, floor_id, venue_id, authority_id,
                issue_title, issue_description, status, portal_user_id)
               VALUES
               ('CSA-TEST-0002', 'Reporter Two', 'token-two',
                1, 1, 1, 2, 'Electrical issue', 'Description for electrical issue',
                'open', 2)"""
        )

        connection.execute(
            """INSERT INTO ticket_status_history
               (ticket_id, old_status, new_status, remarks)
               VALUES (1, NULL, 'open', 'Ticket created')"""
        )

        connection.execute(
            """INSERT INTO ticket_status_history
               (ticket_id, old_status, new_status, remarks)
               VALUES (2, NULL, 'open', 'Ticket created')"""
        )

        connection.commit()
        connection.close()

        self.connection_patch = patch.object(
            ticket_repo, "get_connection", self.connect
        )
        self.connection_patch.start()

    def tearDown(self):
        self.connection_patch.stop()
        self.temp.cleanup()

    def connect(self):
        connection = sqlite3.connect(self.db, timeout=10)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def test_staff_cannot_view_another_users_history(self):
        result = ticket_repo.get_ticket_status_history_for_portal_user(
            2,
            {"role": "staff", "user_id": 1},
        )
        self.assertIsNone(result)

    def test_student_council_cannot_view_another_users_history(self):
        result = ticket_repo.get_ticket_status_history_for_portal_user(
            2,
            {"role": "student_council", "user_id": 1},
        )
        self.assertIsNone(result)

    def test_admin_cannot_view_another_authoritys_history(self):
        result = ticket_repo.get_ticket_status_history_for_portal_user(
            2,
            {"role": "admin", "user_id": 99, "authority_id": 1},
        )
        self.assertIsNone(result)

    def test_admin_cannot_update_another_authoritys_ticket(self):
        with self.assertRaises(PermissionError):
            ticket_repo.update_ticket_status(
                ticket_id=1,
                new_status="assigned",
                changed_by_authority_user_id=None,
                changed_by_portal_user_id=99,
                authority_id=2,
                role="admin",
                remarks="Isolation test",
            )

        connection = self.connect()
        try:
            status_value = connection.execute(
                "SELECT status FROM tickets WHERE ticket_id = 1"
            ).fetchone()[0]

            history_count = connection.execute(
                "SELECT COUNT(*) FROM ticket_status_history WHERE ticket_id = 1"
            ).fetchone()[0]

            self.assertEqual(status_value, "open")
            self.assertEqual(history_count, 1)
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
