"""API-level tests for automatic and explicit OTP role selection."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("JWT_SECRET_KEY", "local-test-secret-only-not-for-production-123456789")
os.environ.setdefault("OTP_HMAC_SECRET", "local-test-otp-secret-only-not-for-production-123456789")
os.environ.setdefault("SMTP_EMAIL", "erd_s1401800@csacademy.in")
os.environ.setdefault("SMTP_PASSWORD", "not-used-no-live-email-tests")

from fastapi import HTTPException
from app.routers.verification import verify_otp
from app.schemas.verification import OTPVerification


class RoleSelectionApiTests(unittest.TestCase):
    def setUp(self):
        self.single_role_user = {
            "user_id": 6,
            "full_name": "Reeja R",
            "email": "reeja.r@csacademy.in",
            "roles": [{"role": "staff", "authority_id": None}],
        }
        self.multi_role_user = {
            "user_id": 16,
            "full_name": "Gurukeshaav",
            "email": "erd_s1401800@csacademy.in",
            "roles": [
                {"role": "student_council", "authority_id": None},
                {"role": "staff", "authority_id": None},
                {"role": "admin", "authority_id": 2},
            ],
        }

    @patch("app.routers.verification.issue_portal_token")
    @patch("app.routers.verification.verify_email_otp", return_value=True)
    @patch("app.routers.verification.authenticate_portal_user")
    def test_single_role_is_selected_without_client_role(
        self, mock_authenticate, mock_verify, mock_issue
    ):
        mock_authenticate.return_value = self.single_role_user
        mock_issue.return_value = {"access_token": "signed-token"}
        result = verify_otp(OTPVerification(
            email="reeja.r@csacademy.in", otp="123456"
        ))
        self.assertEqual(result["data"]["access_token"], "signed-token")
        mock_issue.assert_called_once_with(self.single_role_user, "staff")
        mock_verify.assert_called_once()

    @patch("app.routers.verification.verify_email_otp")
    @patch("app.routers.verification.authenticate_portal_user")
    def test_multiple_roles_require_explicit_selection(
        self, mock_authenticate, mock_verify
    ):
        mock_authenticate.return_value = self.multi_role_user
        with self.assertRaises(HTTPException) as error:
            verify_otp(OTPVerification(
                email="erd_s1401800@csacademy.in", otp="123456"
            ))
        self.assertEqual(error.exception.status_code, 403)
        mock_verify.assert_not_called()

    @patch("app.routers.verification.issue_portal_token")
    @patch("app.routers.verification.verify_email_otp", return_value=True)
    @patch("app.routers.verification.authenticate_portal_user")
    def test_multiple_roles_accept_only_assigned_selection(
        self, mock_authenticate, mock_verify, mock_issue
    ):
        mock_authenticate.return_value = self.multi_role_user
        mock_issue.return_value = {"access_token": "admin-token"}
        result = verify_otp(OTPVerification(
            email="erd_s1401800@csacademy.in", otp="123456", role="admin"
        ))
        self.assertEqual(result["data"]["access_token"], "admin-token")
        mock_issue.assert_called_once_with(self.multi_role_user, "admin")


if __name__ == "__main__":
    unittest.main()
