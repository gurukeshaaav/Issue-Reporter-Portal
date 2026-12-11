
import sqlite3
from datetime import datetime

from app.core.database import get_connection


TICKET_STATUS_TRANSITIONS = {
    "open": "assigned",
    "assigned": "in_progress",
    "in_progress": "resolved",
    "resolved": "closed",
}


class IdempotencyConflictError(Exception):
    """Raised when an idempotency key is reused with a different payload."""


def create_ticket(
    ticket_data: dict,
    reporter_token: str,
    portal_user_id: int,
    idempotency_key: str,
    request_hash: str,
):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN IMMEDIATE")

        # Check whether this user has already used this key.
        existing = connection.execute("""
            SELECT
                ti.request_hash,
                t.ticket_id,
                t.ticket_number,
                t.status,
                t.reporter_token
            FROM ticket_idempotency AS ti
            JOIN tickets AS t
                ON t.ticket_id = ti.ticket_id
            WHERE ti.portal_user_id = ?
              AND ti.idempotency_key = ?
            LIMIT 1
        """, (
            portal_user_id,
            idempotency_key,
        )).fetchone()

        if existing is not None:
            if existing["request_hash"] != request_hash:
                raise IdempotencyConflictError(
                    "This Idempotency-Key has already been used with a different ticket payload."
                )

            connection.commit()

            return {
                "ticket_id": existing["ticket_id"],
                "ticket_number": existing["ticket_number"],
                "status": existing["status"],
                "reporter_token": existing["reporter_token"],
                "replayed": True,
            }

        # Validate the complete active location/authority chain.
        valid_assignment = connection.execute("""
            SELECT 1
            FROM blocks AS b
            JOIN floors AS f ON f.block_id = b.block_id
            JOIN venues AS v ON v.floor_id = f.floor_id
            JOIN authorities AS a ON a.authority_id = ?
            WHERE b.block_id = ?
              AND f.floor_id = ?
              AND v.venue_id = ?
              AND b.is_active = 1
              AND f.is_active = 1
              AND v.is_active = 1
              AND a.is_active = 1
            LIMIT 1
        """, (
            ticket_data["authority_id"],
            ticket_data["block_id"],
            ticket_data["floor_id"],
            ticket_data["venue_id"],
        )).fetchone()

        if valid_assignment is None:
            raise ValueError(
                "The selected block, floor, venue, or authority is invalid or inactive."
            )

        current_year = datetime.now().year

        counter = connection.execute("""
            SELECT counter_id, last_number
            FROM ticket_counters
            WHERE counter_year = ?
            ORDER BY counter_id DESC
            LIMIT 1
        """, (current_year,)).fetchone()

        if counter:
            counter_id = counter["counter_id"]
            last_number = counter["last_number"]
            next_number = last_number + 1

            connection.execute("""
                UPDATE ticket_counters
                SET last_number = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE counter_id = ?
            """, (next_number, counter_id))

        else:
            next_number = 1

            connection.execute("""
                INSERT INTO ticket_counters (
                    counter_year,
                    last_number
                )
                VALUES (?, ?)
            """, (current_year, next_number))

        ticket_number = f"CSA-{current_year}-{next_number:04d}"

        cursor = connection.execute("""
            INSERT INTO tickets (
                ticket_number,
                reporter_name,
                reporter_email,
                reporter_token,
                block_id,
                floor_id,
                venue_id,
                authority_id,
                issue_title,
                issue_description,
                priority,
                status,
                portal_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket_number,
            ticket_data["reporter_name"],
            ticket_data.get("reporter_email"),
            reporter_token,
            ticket_data["block_id"],
            ticket_data["floor_id"],
            ticket_data["venue_id"],
            ticket_data["authority_id"],
            ticket_data["issue_title"],
            ticket_data["issue_description"],
            ticket_data.get("priority", "medium"),
            "open",
            portal_user_id,
        ))

        ticket_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO ticket_status_history (
                ticket_id,
                old_status,
                new_status,
                remarks
            )
            VALUES (?, ?, ?, ?)
        """, (
            ticket_id,
            None,
            "open",
            "Ticket created",
        ))

        # Store the key and payload hash in the same transaction.
        connection.execute("""
            INSERT INTO ticket_idempotency (
                portal_user_id,
                idempotency_key,
                request_hash,
                ticket_id
            )
            VALUES (?, ?, ?, ?)
        """, (
            portal_user_id,
            idempotency_key,
            request_hash,
            ticket_id,
        ))

        connection.commit()

        return {
            "ticket_id": ticket_id,
            "ticket_number": ticket_number,
            "status": "open",
            "reporter_token": reporter_token,
            "replayed": False,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_ticket_by_tracking_credentials(
    ticket_number: str,
    reporter_token: str
):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        ticket = connection.execute("""
            SELECT
                ticket_id,
                ticket_number,
                reporter_name,
                block_id,
                floor_id,
                venue_id,
                authority_id,
                issue_title,
                issue_description,
                priority,
                status,
                created_at,
                updated_at,
                resolved_at
            FROM tickets
            WHERE ticket_number = ?
              AND reporter_token = ?
        """, (
            ticket_number,
            reporter_token
        )).fetchone()

        if ticket is None:
            return None

        history = connection.execute("""
            SELECT
                old_status,
                new_status,
                remarks,
                created_at
            FROM ticket_status_history
            WHERE ticket_id = ?
            ORDER BY history_id ASC
        """, (ticket["ticket_id"],)).fetchall()

        return {
            "ticket": dict(ticket),
            "history": [dict(row) for row in history]
        }

    finally:
        connection.close()


def update_ticket_status(
    ticket_id: int,
    new_status: str,
    changed_by_authority_user_id: int | None,
    changed_by_portal_user_id: int | None,
    authority_id: int | None,
    role: str,
    remarks: str | None = None
):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.row_factory = sqlite3.Row

        if role not in {"authority", "admin"} or authority_id is None:
            connection.rollback()
            raise PermissionError(
                "You are not authorized to update ticket statuses."
            )

        if role == "authority":
            if (
                changed_by_authority_user_id is None
                or changed_by_portal_user_id is not None
            ):
                connection.rollback()
                raise PermissionError("Invalid Authority actor.")

        if role == "admin":
            if (
                changed_by_portal_user_id is None
                or changed_by_authority_user_id is not None
            ):
                connection.rollback()
                raise PermissionError("Invalid Portal Admin actor.")

        ticket = connection.execute("""
            SELECT ticket_id, authority_id, status
            FROM tickets
            WHERE ticket_id = ?
        """, (ticket_id,)).fetchone()

        if ticket is None:
            connection.rollback()
            return None

        if (
            ticket["authority_id"] is None
            or ticket["authority_id"] != authority_id
        ):
            connection.rollback()
            raise PermissionError(
                "You can only update tickets assigned to your authority."
            )

        current_status = ticket["status"]

        if TICKET_STATUS_TRANSITIONS.get(current_status) != new_status:
            connection.rollback()
            raise ValueError(
                f"Invalid status transition: {current_status} to {new_status}"
            )

        connection.execute("""
            UPDATE tickets
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP,
                resolved_at = CASE
                    WHEN ? = 'resolved' THEN CURRENT_TIMESTAMP
                    ELSE resolved_at
                END
            WHERE ticket_id = ?
        """, (new_status, new_status, ticket_id))

        connection.execute("""
            INSERT INTO ticket_status_history (
                ticket_id,
                old_status,
                new_status,
                changed_by,
                changed_by_portal_user_id,
                remarks
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            ticket_id,
            current_status,
            new_status,
            changed_by_authority_user_id,
            changed_by_portal_user_id,
            remarks
        ))

        connection.commit()

        return {
            "ticket_id": ticket_id,
            "old_status": current_status,
            "new_status": new_status
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_tickets_for_portal_user(user: dict):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        if user["role"] in {"student_council", "staff"}:
            tickets = connection.execute("""
                SELECT
                    ticket_id,
                    ticket_number,
                    reporter_name,
                    reporter_email,
                    block_id,
                    floor_id,
                    venue_id,
                    authority_id,
                    issue_title,
                    issue_description,
                    priority,
                    status,
                    portal_user_id,
                    created_at,
                    updated_at,
                    resolved_at
                FROM tickets
                WHERE portal_user_id = ?
                ORDER BY created_at DESC
            """, (user["user_id"],)).fetchall()

        elif user["role"] == "admin":
            tickets = connection.execute("""
                SELECT
                    ticket_id,
                    ticket_number,
                    reporter_name,
                    reporter_email,
                    block_id,
                    floor_id,
                    venue_id,
                    authority_id,
                    issue_title,
                    issue_description,
                    priority,
                    status,
                    portal_user_id,
                    created_at,
                    updated_at,
                    resolved_at
                FROM tickets
                WHERE authority_id = ?
                ORDER BY created_at DESC
            """, (user["authority_id"],)).fetchall()

        else:
            raise PermissionError(
                "You are not allowed to view portal tickets."
            )

        return [dict(ticket) for ticket in tickets]

    finally:
        connection.close()


def get_ticket_status_history_for_portal_user(ticket_id: int, user: dict):
    """Return a ticket's history only within the caller's ticket visibility scope."""
    connection = get_connection()
    try:
        connection.row_factory = sqlite3.Row
        role = user.get("role")
        user_id = user.get("user_id")
        if role in {"student_council", "staff"}:
            ticket = connection.execute(
                "SELECT ticket_id FROM tickets WHERE ticket_id = ? AND portal_user_id = ?",
                (ticket_id, user_id),
            ).fetchone()
        elif role == "admin" and user.get("authority_id") is not None:
            ticket = connection.execute(
                "SELECT ticket_id FROM tickets WHERE ticket_id = ? AND authority_id = ?",
                (ticket_id, user["authority_id"]),
            ).fetchone()
        else:
            raise PermissionError("You are not allowed to view this ticket history.")

        if ticket is None:
            return None

        rows = connection.execute("""
            SELECT
                h.history_id,
                h.ticket_id,
                h.old_status,
                h.new_status,
                h.remarks,
                h.created_at,
                CASE
                    WHEN h.changed_by_portal_user_id IS NOT NULL THEN 'portal_admin'
                    WHEN h.changed_by IS NOT NULL THEN 'authority'
                    ELSE 'system'
                END AS actor_type,
                h.changed_by AS authority_user_id,
                h.changed_by_portal_user_id AS portal_user_id
            FROM ticket_status_history AS h
            WHERE h.ticket_id = ?
            ORDER BY h.history_id ASC
        """, (ticket_id,)).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
