"""Input validation regression tests."""

import unittest

from pydantic import ValidationError

from app.schemas.ticket_schema import TicketCreate, TicketTrack
from app.schemas.status_schema import TicketStatusUpdate
from app.schemas.auth_schema import LoginRequest


class RequestSchemaTests(unittest.TestCase):
    def valid_ticket(self):
        return {
            "reporter_name": "  Test Reporter  ",
            "reporter_email": "test@example.invalid",
            "block_id": 1,
            "floor_id": 1,
            "venue_id": 1,
            "authority_id": 1,
            "issue_title": "  Projector issue  ",
            "issue_description": "  Projector does not turn on.  ",
        }

    def test_ticket_strings_are_trimmed(self):
        ticket = TicketCreate(**self.valid_ticket())
        self.assertEqual(ticket.reporter_name, "Test Reporter")
        self.assertEqual(ticket.issue_title, "Projector issue")

    def test_whitespace_only_ticket_text_is_rejected(self):
        payload = self.valid_ticket()
        payload["issue_title"] = "     "
        with self.assertRaises(ValidationError):
            TicketCreate(**payload)

    def test_non_positive_location_ids_are_rejected(self):
        payload = self.valid_ticket()
        payload["venue_id"] = 0
        with self.assertRaises(ValidationError):
            TicketCreate(**payload)

    def test_tracking_credentials_are_trimmed(self):
        credentials = TicketTrack(
            ticket_number=" CSA-2026-0001 ",
            reporter_token="  " + ("x" * 32) + "  ",
        )
        self.assertEqual(credentials.ticket_number, "CSA-2026-0001")
        self.assertEqual(credentials.reporter_token, "x" * 32)

    def test_blank_status_remarks_become_none(self):
        update = TicketStatusUpdate(status="assigned", remarks="   ")
        self.assertIsNone(update.remarks)

    def test_login_username_is_trimmed_but_password_is_not(self):
        credentials = LoginRequest(username="  admin  ", password=" password ")
        self.assertEqual(credentials.username, "admin")
        self.assertEqual(credentials.password, " password ")

    def test_blank_login_username_is_rejected(self):
        with self.assertRaises(ValidationError):
            LoginRequest(username="   ", password="long-enough-password")


if __name__ == "__main__":
    unittest.main()
