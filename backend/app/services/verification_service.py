from app.services.email_service import send_email
import hashlib
import hmac
import secrets
import sqlite3

from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.core.database import get_connection


def generate_otp() -> str:
    """Generate a secure 6-digit OTP."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(otp: str) -> str:
    """Create a keyed hash of the OTP."""
    return hmac.new(
        settings.OTP_HMAC_SECRET.encode("utf-8"),
        otp.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def verify_otp_hash(otp: str, stored_hash: str) -> bool:
    """Compare an OTP against its stored hash."""
    return hmac.compare_digest(
        hash_otp(otp),
        stored_hash
    )


def create_verification(email: str, otp_hash: str):
    """Store a hashed OTP with a five-minute expiry."""
    connection = get_connection()

    try:
        connection.execute(
            "DELETE FROM email_verifications WHERE email = ?",
            (email,)
        )

        expires_at = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat()

        connection.execute("""
            INSERT INTO email_verifications (
                email,
                otp_hash,
                expires_at
            )
            VALUES (?, ?, ?)
        """, (email, otp_hash, expires_at))

        connection.commit()

    finally:
        connection.close()


def get_verification(email: str):
    """Retrieve the latest verification record."""
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        return connection.execute("""
            SELECT *
            FROM email_verifications
            WHERE email = ?
            ORDER BY verification_id DESC
            LIMIT 1
        """, (email,)).fetchone()

    finally:
        connection.close()

def verify_email_otp(email: str, otp: str) -> bool:
    """Verify an OTP atomically with expiry and attempt limits.

    BEGIN IMMEDIATE prevents concurrent requests from both consuming the
    same one-time code.
    """
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN IMMEDIATE")

        record = connection.execute("""
            SELECT *
            FROM email_verifications
            WHERE email = ?
            ORDER BY verification_id DESC
            LIMIT 1
        """, (email,)).fetchone()

        if record is None:
            connection.rollback()
            return False

        if record["verified_at"] is not None or record["attempts"] >= 5:
            connection.rollback()
            return False

        expires_at = datetime.fromisoformat(record["expires_at"])
        if datetime.now(timezone.utc) >= expires_at:
            connection.execute("""
                DELETE FROM email_verifications
                WHERE verification_id = ?
            """, (record["verification_id"],))
            connection.commit()
            return False

        if not verify_otp_hash(otp, record["otp_hash"]):
            connection.execute("""
                UPDATE email_verifications
                SET attempts = attempts + 1
                WHERE verification_id = ?
                  AND verified_at IS NULL
                  AND attempts < 5
            """, (record["verification_id"],))
            connection.commit()
            return False

        cursor = connection.execute("""
            UPDATE email_verifications
            SET verified_at = ?
            WHERE verification_id = ?
              AND verified_at IS NULL
              AND attempts < 5
        """, (
            datetime.now(timezone.utc).isoformat(),
            record["verification_id"],
        ))
        connection.commit()
        return cursor.rowcount == 1

    finally:
        connection.close()

def is_school_email(email: str) -> bool:
    """Allow only CS Academy school email addresses."""
    email = email.strip().lower()

    return (
        len(email) <= 254
        and email.count("@") == 1
        and email.endswith("@csacademy.in")
    )

def request_email_otp(email: str):
    """Generate, store and email an OTP."""

    email = email.strip().lower()

    if not is_school_email(email):
        raise ValueError("Only CS Academy email addresses are allowed.")

    otp = generate_otp()
    otp_hash = hash_otp(otp)

    create_verification(email, otp_hash)

    send_email(
        recipient=email,
        subject="CS Academy Issue Reporter - Email Verification",
        body=(
            f"Your email verification OTP is: {otp}\n\n"
            "This OTP expires in 5 minutes.\n"
            "Do not share this code with anyone."
        )
    )

    return True