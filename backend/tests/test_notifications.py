import unittest
from unittest.mock import patch

from app.services.notification_service import notify_department


class NotificationServiceTests(unittest.TestCase):
    def setUp(self):
        self.ticket = {
            "ticket_id": 12,
            "ticket_number": "CSA-2026-0012",
            "authority_id": 2,
            "issue_title": "Projector not working",
            "priority": "high",
            "status": "open",
        }

    @patch("app.services.notification_service.get_active_authority_email")
    def test_missing_department_email_skips_delivery(self, authority):
        authority.return_value = {"authority_name": "IT Support", "email": None}
        result = notify_department(self.ticket, "ticket_assignment")
        self.assertEqual(result["status"], "skipped")

    @patch("app.services.notification_service.finish_email_log")
    @patch("app.services.notification_service.send_email", side_effect=RuntimeError("smtp down"))
    @patch("app.services.notification_service.create_email_log", return_value=41)
    @patch("app.services.notification_service.get_active_authority_email")
    def test_smtp_failure_is_logged_and_does_not_raise(self, authority, create_log, send, finish):
        authority.return_value = {"authority_name": "IT Support", "email": "it@example.org"}
        result = notify_department(self.ticket, "ticket_assignment")
        self.assertEqual(result["status"], "failed")
        finish.assert_called_once_with(41, "failed", "RuntimeError")

    @patch("app.services.notification_service.finish_email_log")
    @patch("app.services.notification_service.send_email")
    @patch("app.services.notification_service.create_email_log", return_value=42)
    @patch("app.services.notification_service.get_active_authority_email")
    def test_successful_delivery_is_logged(self, authority, create_log, send, finish):
        authority.return_value = {"authority_name": "IT Support", "email": "it@example.org"}
        result = notify_department(self.ticket, "ticket_assignment")
        self.assertEqual(result["status"], "sent")
        send.assert_called_once()
        finish.assert_called_once_with(42, "sent")


if __name__ == "__main__":
    unittest.main()
