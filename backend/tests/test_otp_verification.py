"""Tests for one-time OTP consumption and attempt limits."""

import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("JWT_SECRET_KEY", "temporary-test-jwt-secret-not-for-use")
os.environ.setdefault("OTP_HMAC_SECRET", "temporary-test-otp-secret-not-for-use")
os.environ.setdefault("SMTP_EMAIL", "test@example.invalid")
os.environ.setdefault("SMTP_PASSWORD", "test-only")

from db.migrate import run_migrations
from app.services import verification_service


BACKEND_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = BACKEND_DIR / "db" / "migrations"


class OtpVerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "otp.sqlite3"
        run_migrations(self.database, MIGRATIONS_DIR)
        self.connection_patch = patch.object(
            verification_service, "get_connection", self.connect
        )
        self.connection_patch.start()

    def tearDown(self):
        self.connection_patch.stop()
        self.temp_dir.cleanup()

    def connect(self):
        return sqlite3.connect(self.database, timeout=10)

    def add_otp(self, otp="123456", attempts=0):
        connection = self.connect()
        try:
            expires_at = (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat()
            connection.execute(
                """INSERT INTO email_verifications
                   (email, otp_hash, expires_at, attempts)
                   VALUES (?, ?, ?, ?)""",
                (
                    "user@example.invalid",
                    verification_service.hash_otp(otp),
                    expires_at,
                    attempts,
                ),
            )
            connection.commit()
        finally:
            connection.close()

    def test_valid_otp_can_only_be_consumed_once(self):
        self.add_otp()
        self.assertTrue(
            verification_service.verify_email_otp("user@example.invalid", "123456")
        )
        self.assertFalse(
            verification_service.verify_email_otp("user@example.invalid", "123456")
        )

    def test_fifth_invalid_attempt_locks_the_otp(self):
        self.add_otp()
        for _ in range(5):
            self.assertFalse(
                verification_service.verify_email_otp("user@example.invalid", "000000")
            )
        self.assertFalse(
            verification_service.verify_email_otp("user@example.invalid", "123456")
        )
        connection = self.connect()
        try:
            attempts = connection.execute(
                "SELECT attempts FROM email_verifications"
            ).fetchone()[0]
            self.assertEqual(attempts, 5)
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
