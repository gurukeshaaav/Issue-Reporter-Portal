import logging
import re

from app.repositories.notification_repo import (
    create_email_log,
    get_ticket_notification_context,
    finish_email_log,
    get_active_authority_email,
)
from app.services.email_service import send_email

logger = logging.getLogger(__name__)
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def notify_department(ticket: dict, email_type: str) -> dict:
    """Best-effort department notification. Never raises into ticket transactions."""
    try:
        if ticket.get("ticket_id") and not ticket.get("ticket_number"):
            ticket = get_ticket_notification_context(ticket["ticket_id"]) or ticket
        authority_id = ticket.get("authority_id")
        authority = get_active_authority_email(authority_id) if authority_id else None
    except Exception:
        logger.exception("Unable to load department notification context")
        return {"status": "failed", "reason": "notification_context_error"}
    recipient = (authority or {}).get("email")
    if not recipient or not EMAIL_PATTERN.match(recipient.strip()):
        logger.warning("Department notification skipped: no valid email for authority_id=%s", authority_id)
        return {"status": "skipped", "reason": "department_email_not_configured"}

    ticket_number = ticket.get("ticket_number", f"Ticket #{ticket.get('ticket_id')}")
    if email_type == "ticket_assignment":
        subject = f"New issue assigned: {ticket_number}"
        body = (
            f"A new issue has been assigned to {authority['authority_name']}.\n\n"
            f"Ticket: {ticket_number}\nTitle: {ticket.get('issue_title', 'Not provided')}\n"
            f"Priority: {ticket.get('priority', 'medium')}\nStatus: {ticket.get('status', 'open')}\n\n"
            "Please sign in to the CS Academy Issue Reporter Portal to review it."
        )
    elif email_type == "status_update":
        subject = f"Ticket status updated: {ticket_number}"
        body = (
            f"The status of {ticket_number} has changed.\n\n"
            f"Issue: {ticket.get('issue_title', 'Not provided')}\n"
            f"New status: {ticket.get('status', 'updated')}\n\n"
            "Sign in to the CS Academy Issue Reporter Portal for details."
        )
    else:
        raise ValueError("Unsupported department notification type")

    try:
        log_id = create_email_log(ticket["ticket_id"], recipient.strip(), subject, email_type)
        try:
            send_email(recipient.strip(), subject, body)
        except Exception as exc:  # delivery failure must not undo a saved ticket
            finish_email_log(log_id, "failed", type(exc).__name__)
            logger.exception("Department email delivery failed for log_id=%s", log_id)
            return {"status": "failed", "email_log_id": log_id}

        finish_email_log(log_id, "sent")
        return {"status": "sent", "email_log_id": log_id}
    except Exception:
        # Logging/configuration faults must not turn a successful ticket operation into a failure.
        logger.exception("Department notification could not be recorded")
        return {"status": "failed", "reason": "notification_processing_error"}
