import sqlite3
from app.core.database import get_connection


def get_active_authority_email(authority_id: int):
    connection = get_connection()
    try:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT authority_name, email FROM authorities WHERE authority_id = ? AND is_active = 1",
            (authority_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        connection.close()


def create_email_log(ticket_id: int, recipient: str, subject: str, email_type: str) -> int:
    connection = get_connection()
    try:
        cursor = connection.execute(
            """INSERT INTO email_logs
               (ticket_id, recipient_email, subject, email_type, delivery_status)
               VALUES (?, ?, ?, ?, 'pending')""",
            (ticket_id, recipient, subject, email_type),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def finish_email_log(email_log_id: int, delivery_status: str, error_message: str | None = None):
    if delivery_status not in {"sent", "failed"}:
        raise ValueError("Invalid email delivery status")
    connection = get_connection()
    try:
        connection.execute(
            """UPDATE email_logs
               SET delivery_status = ?, error_message = ?,
                   sent_at = CASE WHEN ? = 'sent' THEN CURRENT_TIMESTAMP ELSE NULL END
               WHERE email_log_id = ?""",
            (delivery_status, error_message, delivery_status, email_log_id),
        )
        connection.commit()
    finally:
        connection.close()


def get_ticket_notification_context(ticket_id: int):
    connection = get_connection()
    try:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT ticket_id, ticket_number, authority_id, issue_title, priority, status FROM tickets WHERE ticket_id = ?",
            (ticket_id,),
        ).fetchone()
        return dict(row) if row else None
    finally:
        connection.close()
