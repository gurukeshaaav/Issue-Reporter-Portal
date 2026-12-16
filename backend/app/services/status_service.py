
from fastapi import HTTPException, status

from app.repositories.ticket_repo import update_ticket_status
from app.schemas.status_schema import TicketStatusUpdate
from app.services.notification_service import notify_department


def change_ticket_status(
    ticket_id: int,
    update_data: TicketStatusUpdate,
    current_user: dict
):
    role = current_user["role"]

    authority_user_id = None
    portal_user_id = None

    if role == "authority":
        authority_user_id = current_user["user_id"]

    elif role == "admin":
        portal_user_id = current_user["user_id"]

    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update ticket statuses."
        )

    try:
        result = update_ticket_status(
            ticket_id=ticket_id,
            new_status=update_data.status,
            changed_by_authority_user_id=authority_user_id,
            changed_by_portal_user_id=portal_user_id,
            authority_id=current_user["authority_id"],
            role=role,
            remarks=update_data.remarks
        )

        if result is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )

        notification = notify_department(
            {
                "ticket_id": ticket_id,
                "authority_id": current_user["authority_id"],
                "status": result["new_status"],
            },
            "status_update",
        )
        result["department_notification"] = notification["status"]
        return result

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
