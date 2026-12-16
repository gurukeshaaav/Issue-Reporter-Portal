"""Tests for portal authentication and role-specific token issuance."""

import os
import unittest
from unittest.mock import patch

os.environ.setdefault("JWT_SECRET_KEY", "temporary-test-jwt-secret-not-for-use")
os.environ.setdefault("OTP_HMAC_SECRET", "temporary-test-otp-secret-not-for-use")
os.environ.setdefault("SMTP_EMAIL", "test@example.invalid")
os.environ.setdefault("SMTP_PASSWORD", "test-only")

import jwt

from app.core.config import settings
from app.core.security import ALGORITHM
from app.services import portal_auth_service


class PortalAuthServiceTests(unittest.TestCase):

    def setUp(self):
        self.user = {
            "user_id": 16,
            "full_name": "Test User",
            "email": "user@csacademy.in",
            "roles": [
                {"role": "student_council", "authority_id": None},
                {"role": "staff", "authority_id": None},
                {"role": "admin", "authority_id": 2},
            ],
        }

    @patch("app.services.portal_auth_service.get_active_portal_user_by_email")
    def test_authentication_returns_all_allowed_roles(self, mock_get_user):
        mock_get_user.return_value = self.user

        result = portal_auth_service.authenticate_portal_user(
            "user@csacademy.in"
        )

        self.assertEqual(
            {role["role"] for role in result["roles"]},
            {"student_council", "staff", "admin"},
        )

    @patch("app.services.portal_auth_service.get_active_portal_user_by_email")
    def test_regular_student_without_portal_roles_is_rejected(self, mock_get_user):
        mock_get_user.return_value = {
            **self.user,
            "roles": [],
        }

        result = portal_auth_service.authenticate_portal_user(
            "user@csacademy.in"
        )

        self.assertIsNone(result)

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_admin_token_contains_assigned_authority(self, mock_get_user):
        mock_get_user.return_value = self.user

        result = portal_auth_service.issue_portal_token(
            self.user, "admin"
        )

        self.assertEqual(result["user"]["role"], "admin")
        self.assertEqual(result["user"]["authority_id"], 2)

        claims = jwt.decode(
            result["access_token"],
            settings.JWT_SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        self.assertEqual(claims["sub"], "16")
        self.assertEqual(claims["role"], "admin")
        self.assertEqual(claims["authority_id"], 2)
        self.assertEqual(claims["account_type"], "portal")

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_assigned_staff_role_can_receive_token(self, mock_get_user):
        mock_get_user.return_value = self.user

        result = portal_auth_service.issue_portal_token(
            self.user, "staff"
        )

        self.assertEqual(result["user"]["role"], "staff")
        self.assertIsNone(result["user"]["authority_id"])

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_unassigned_role_is_rejected(self, mock_get_user):
        mock_get_user.return_value = {
            **self.user,
            "roles": [
                {"role": "staff", "authority_id": None}
            ],
        }

        with self.assertRaises(ValueError):
            portal_auth_service.issue_portal_token(
                self.user, "admin"
            )

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_inactive_account_is_rejected(self, mock_get_user):
        mock_get_user.return_value = None

        with self.assertRaises(ValueError):
            portal_auth_service.issue_portal_token(
                self.user, "staff"
            )

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_invalid_role_name_is_rejected(self, mock_get_user):
        with self.assertRaises(ValueError):
            portal_auth_service.issue_portal_token(
                self.user, "regular_student"
            )

        mock_get_user.assert_not_called()

    @patch("app.services.portal_auth_service.get_active_portal_user_by_id")
    def test_multiple_admin_authority_assignments_are_rejected(self, mock_get_user):
        mock_get_user.return_value = {
            **self.user,
            "roles": [
                {"role": "admin", "authority_id": 1},
                {"role": "admin", "authority_id": 2},
            ],
        }

        with self.assertRaises(ValueError):
            portal_auth_service.issue_portal_token(
                self.user, "admin"
            )


if __name__ == "__main__":
    unittest.main()
