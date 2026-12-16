"""API-level authorization tests for ticket endpoints."""

import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

os.environ.setdefault("JWT_SECRET_KEY", "temporary-test-jwt-secret-not-for-use")
os.environ.setdefault("OTP_HMAC_SECRET", "temporary-test-otp-secret-not-for-use")
os.environ.setdefault("SMTP_EMAIL", "test@example.invalid")
os.environ.setdefault("SMTP_PASSWORD", "test-only")

import jwt
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.core.security import ALGORITHM


class TicketAuthorizationApiTests(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.user_id = 16

        self.ticket_payload = {
            "reporter_name": "Test Reporter",
            "reporter_email": "reporter@example.invalid",
            "block_id": 1,
            "floor_id": 1,
            "venue_id": 1,
            "authority_id": 2,
            "issue_title": "Computer not working",
            "issue_description": "The classroom computer is not working.",
            "priority": "medium",
        }

    def token(self, role, authority_id=None):
        payload = {
            "sub": str(self.user_id),
            "authority_id": authority_id,
            "role": role,
            "account_type": "portal",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
        }
        return jwt.encode(
            payload,
            settings.JWT_SECRET_KEY,
            algorithm=ALGORITHM,
        )

    def active_user(self, roles):
        return {
            "user_id": self.user_id,
            "full_name": "Test User",
            "email": "test@csacademy.in",
            "roles": roles,
        }

    def headers(self, role, authority_id=None):
        return {
            "Authorization": f"Bearer {self.token(role, authority_id)}"
        }

    def test_ticket_creation_requires_authentication(self):
        response = self.client.post(
            f"{settings.API_PREFIX}/tickets",
            json=self.ticket_payload,
            headers={"Idempotency-Key": "api-test-create-001"},
        )
        self.assertIn(response.status_code, (401, 403))

    def test_my_tickets_requires_authentication(self):
        response = self.client.get(
            f"{settings.API_PREFIX}/tickets/my-tickets"
        )
        self.assertIn(response.status_code, (401, 403))

    def test_ticket_history_requires_authentication(self):
        response = self.client.get(
            f"{settings.API_PREFIX}/tickets/1/history"
        )
        self.assertIn(response.status_code, (401, 403))

    def test_ticket_status_update_requires_authentication(self):
        response = self.client.patch(
            f"{settings.API_PREFIX}/tickets/1/status",
            json={"status": "assigned"},
        )
        self.assertIn(response.status_code, (401, 403))

    @patch("app.core.dependencies.get_active_portal_user_by_id")
    def test_staff_cannot_update_ticket_status(self, mock_get_user):
        mock_get_user.return_value = self.active_user([
            {"role": "staff", "authority_id": None}
        ])

        response = self.client.patch(
            f"{settings.API_PREFIX}/tickets/1/status",
            json={"status": "assigned"},
            headers=self.headers("staff"),
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn(
            "Only Portal Admins",
            response.json()["detail"],
        )

    @patch("app.core.dependencies.get_active_portal_user_by_id")
    def test_student_council_cannot_update_ticket_status(self, mock_get_user):
        mock_get_user.return_value = self.active_user([
            {"role": "student_council", "authority_id": None}
        ])

        response = self.client.patch(
            f"{settings.API_PREFIX}/tickets/1/status",
            json={"status": "assigned"},
            headers=self.headers("student_council"),
        )

        self.assertEqual(response.status_code, 403)

    @patch("app.routers.tickets.change_ticket_status")
    @patch("app.core.dependencies.get_active_portal_user_by_id")
    def test_active_admin_can_reach_status_handler(
        self, mock_get_user, mock_change_status
    ):
        mock_get_user.return_value = self.active_user([
            {"role": "admin", "authority_id": 2}
        ])
        mock_change_status.return_value = {
            "ticket_id": 1,
            "old_status": "open",
            "new_status": "assigned",
        }

        response = self.client.patch(
            f"{settings.API_PREFIX}/tickets/1/status",
            json={"status": "assigned"},
            headers=self.headers("admin", 2),
        )

        self.assertEqual(response.status_code, 200)
        mock_change_status.assert_called_once()

        passed_user = mock_change_status.call_args.args[2]
        self.assertEqual(passed_user["role"], "admin")
        self.assertEqual(passed_user["authority_id"], 2)

    @patch("app.core.dependencies.get_active_portal_user_by_id")
    def test_revoked_admin_assignment_is_rejected(self, mock_get_user):
        mock_get_user.return_value = self.active_user([
            {"role": "staff", "authority_id": None}
        ])

        response = self.client.patch(
            f"{settings.API_PREFIX}/tickets/1/status",
            json={"status": "assigned"},
            headers=self.headers("admin", 2),
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn(
            "assignment is no longer active",
            response.json()["detail"],
        )

    @patch("app.routers.tickets.submit_ticket")
    @patch("app.core.dependencies.get_active_portal_user_by_id")
    def test_active_student_council_can_create_ticket(
        self, mock_get_user, mock_submit_ticket
    ):
        mock_get_user.return_value = self.active_user([
            {"role": "student_council", "authority_id": None}
        ])
        mock_submit_ticket.return_value = {
            "replayed": False,
            "ticket": {"ticket_number": "CSA-TEST-0001"},
        }

        response = self.client.post(
            f"{settings.API_PREFIX}/tickets",
            json=self.ticket_payload,
            headers={
                **self.headers("student_council"),
                "Idempotency-Key": "api-test-create-002",
            },
        )

        self.assertEqual(response.status_code, 201)
        mock_submit_ticket.assert_called_once()


if __name__ == "__main__":
    unittest.main()
