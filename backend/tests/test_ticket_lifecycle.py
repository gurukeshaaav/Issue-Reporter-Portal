"""Sprint 2 tests for status transitions, history scope, and transaction integrity."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from db.migrate import run_migrations
from app.repositories import ticket_repo

BACKEND = Path(__file__).resolve().parents[1]
MIGRATIONS = BACKEND / "db" / "migrations"


class TicketLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "lifecycle.sqlite3"
        run_migrations(self.db, MIGRATIONS)
        c = self.connect()
        c.execute("INSERT INTO blocks (block_name) VALUES ('Block A')")
        c.execute("INSERT INTO floors (block_id, floor_name) VALUES (1, 'Ground')")
        c.execute("INSERT INTO venues (floor_id, venue_name) VALUES (1, 'Lab A')")
        c.execute("INSERT INTO authorities (authority_name) VALUES ('IT Support')")
        c.execute("INSERT INTO portal_users (full_name, email, role) VALUES ('Staff', 'staff@example.invalid', 'staff')")
        c.execute("INSERT INTO portal_users (user_id, full_name, email, role, authority_id) VALUES (99, 'Admin', 'admin@example.invalid', 'admin', 1)")
        c.execute("INSERT INTO tickets (ticket_number, reporter_name, reporter_token, block_id, floor_id, venue_id, authority_id, issue_title, issue_description, status, portal_user_id) VALUES ('CSA-2026-0001','Reporter','token',1,1,1,1,'Title','Description long enough','open',1)")
        c.execute("INSERT INTO ticket_status_history (ticket_id, old_status, new_status, remarks) VALUES (1,NULL,'open','Ticket created')")
        c.commit(); c.close()
        self.patch = patch.object(ticket_repo, "get_connection", self.connect)
        self.patch.start()

    def tearDown(self):
        self.patch.stop(); self.temp.cleanup()

    def connect(self):
        c = sqlite3.connect(self.db, timeout=10)
        c.execute("PRAGMA foreign_keys = ON")
        return c

    def actor(self):
        return dict(role="admin", user_id=99, authority_id=1)

    def update(self, status):
        return ticket_repo.update_ticket_status(1, status, None, 99, 1, "admin", "Sprint 2 test")

    def test_all_permitted_transitions_record_ordered_history(self):
        expected = [("open", "assigned"), ("assigned", "in_progress"), ("in_progress", "resolved"), ("resolved", "closed")]
        for old, new in expected:
            result = self.update(new)
            self.assertEqual((result["old_status"], result["new_status"]), (old, new))
        c = self.connect()
        try:
            rows = c.execute("SELECT old_status,new_status FROM ticket_status_history WHERE ticket_id=1 ORDER BY history_id").fetchall()
            self.assertEqual(rows, [(None,"open"), *expected])
            ticket = c.execute("SELECT status,resolved_at FROM tickets WHERE ticket_id=1").fetchone()
            self.assertEqual(ticket[0], "closed")
            self.assertIsNotNone(ticket[1])
        finally: c.close()

    def test_skipped_reversed_and_terminal_transitions_are_rejected(self):
        for status in ("in_progress", "resolved", "closed"):
            with self.assertRaises(ValueError): self.update(status)
        self.update("assigned"); self.update("in_progress"); self.update("resolved"); self.update("closed")
        with self.assertRaises(ValueError): self.update("resolved")

    def test_wrong_authority_is_rejected_without_mutation(self):
        with self.assertRaises(PermissionError):
            ticket_repo.update_ticket_status(1, "assigned", None, 99, 2, "admin", None)
        c=self.connect()
        try:
            self.assertEqual(c.execute("SELECT status FROM tickets WHERE ticket_id=1").fetchone()[0], "open")
            self.assertEqual(c.execute("SELECT COUNT(*) FROM ticket_status_history WHERE ticket_id=1").fetchone()[0], 1)
        finally: c.close()

    def test_history_insert_failure_rolls_back_ticket_update(self):
        c=self.connect()
        c.execute("CREATE TRIGGER reject_history BEFORE INSERT ON ticket_status_history WHEN NEW.new_status='assigned' BEGIN SELECT RAISE(ABORT, 'simulated history failure'); END")
        c.commit(); c.close()
        with self.assertRaises(sqlite3.IntegrityError): self.update("assigned")
        c=self.connect()
        try:
            self.assertEqual(c.execute("SELECT status FROM tickets WHERE ticket_id=1").fetchone()[0], "open")
            self.assertEqual(c.execute("SELECT COUNT(*) FROM ticket_status_history WHERE ticket_id=1").fetchone()[0], 1)
        finally: c.close()

    def test_history_is_visible_only_within_portal_scope(self):
        own = ticket_repo.get_ticket_status_history_for_portal_user(1, {"role":"staff","user_id":1})
        self.assertEqual(len(own), 1)
        self.assertEqual(own[0]["actor_type"], "system")
        self.assertIsNone(ticket_repo.get_ticket_status_history_for_portal_user(1, {"role":"staff","user_id":2}))
        self.assertIsNone(ticket_repo.get_ticket_status_history_for_portal_user(1, {"role":"admin","user_id":99,"authority_id":2}))
        admin = ticket_repo.get_ticket_status_history_for_portal_user(1, {"role":"admin","user_id":99,"authority_id":1})
        self.assertEqual(len(admin), 1)


if __name__ == "__main__": unittest.main()
