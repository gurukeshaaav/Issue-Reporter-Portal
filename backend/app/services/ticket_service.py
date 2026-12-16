import hashlib
import json
import secrets

from fastapi import HTTPException, status

from app.repositories.ticket_repo import (
    create_ticket,
    get_ticket_by_tracking_credentials,
    get_tickets_for_portal_user,
    get_ticket_status_history_for_portal_user,
    IdempotencyConflictError,
)
from app.schemas.ticket_schema import TicketCreate
from app.services.notification_service import notify_department


def submit_ticket(
    ticket: TicketCreate,
    current_user: dict,
    idempotency_key: str,
):
    ticket_data = ticket.model_dump()

    canonical_payload = json.dumps(
        ticket_data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    request_hash = hashlib.sha256(
        canonical_payload.encode("utf-8")
    ).hexdigest()

    reporter_token = secrets.token_urlsafe(32)

    try:
        result = create_ticket(
            ticket_data,
            reporter_token,
            current_user["user_id"],
            idempotency_key,
            request_hash,
        )

    except IdempotencyConflictError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(error),
        ) from error

    notification = {"status": "not_sent_replay"}
    if not result["replayed"]:
        notification = notify_department(
            {
                **ticket_data,
                "ticket_id": result["ticket_id"],
                "ticket_number": result["ticket_number"],
                "status": result["status"],
            },
            "ticket_assignment",
        )

    return {
        "ticket_id": result["ticket_id"],
        "ticket_number": result["ticket_number"],
        "status": result["status"],
        "reporter_token": result["reporter_token"],
        "replayed": result["replayed"],
        "department_notification": notification["status"],
    }


def track_ticket(ticket_number: str, reporter_token: str):
    result = get_ticket_by_tracking_credentials(
        ticket_number,
        reporter_token,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found or invalid tracking credentials",
        )

    return result


def get_portal_user_tickets(current_user: dict):
    if current_user["role"] not in {
        "student_council",
        "staff",
        "admin",
    }:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to view portal tickets",
        )

    return get_tickets_for_portal_user(current_user)


def get_portal_ticket_history(ticket_id: int, current_user: dict):
    if current_user.get("role") not in {"student_council", "staff", "admin"}:
        raise HTTPException(status_code=403, detail="You are not allowed to view ticket history")
    try:
        result = get_ticket_status_history_for_portal_user(ticket_id, current_user)
    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error)) from error
    if result is None:
        # Avoid disclosing whether a ticket exists outside the user's scope.
        raise HTTPException(status_code=404, detail="Ticket not found")
    return result
