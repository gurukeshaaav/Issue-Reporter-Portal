from fastapi import APIRouter, status, Depends, HTTPException, Header, Response

from app.schemas.ticket_schema import TicketCreate, TicketTrack
from app.schemas.status_schema import TicketStatusUpdate

from app.services.ticket_service import (
    submit_ticket,
    track_ticket,
    get_portal_user_tickets,
    get_portal_ticket_history,
)
from app.services.status_service import change_ticket_status

from app.core.dependencies import (
    get_current_ticket_status_user,
    get_current_portal_user,
)

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={
        200: {"description": "Existing ticket returned for an idempotent replay"}
    },
)
def create_new_ticket(
    ticket: TicketCreate,
    response: Response,
    idempotency_key: str = Header(
        ...,
        alias="Idempotency-Key",
        min_length=1,
        max_length=128,
    ),
    current_user: dict = Depends(get_current_portal_user),
):
    if current_user["role"] not in {"student_council", "staff", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to create tickets",
        )

    idempotency_key = idempotency_key.strip()

    if not idempotency_key:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Idempotency-Key cannot be empty",
        )

    result = submit_ticket(ticket, current_user, idempotency_key)

    response.status_code = (
        status.HTTP_200_OK if result["replayed"]
        else status.HTTP_201_CREATED
    )

    return {"data": result, "meta": {}}


@router.get("/my-tickets")
def get_my_tickets(
    current_user: dict = Depends(get_current_portal_user),
):
    result = get_portal_user_tickets(current_user)
    return {"data": result, "meta": {}}


@router.post("/track")
def track_existing_ticket(payload: TicketTrack):
    result = track_ticket(
        payload.ticket_number,
        payload.reporter_token,
    )
    return {"data": result, "meta": {}}


@router.patch("/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    current_user: dict = Depends(get_current_ticket_status_user),
):
    result = change_ticket_status(
        ticket_id,
        payload,
        current_user,
    )
    return {"data": result, "meta": {}}


@router.get("/{ticket_id}/history")
def get_ticket_history(
    ticket_id: int,
    current_user: dict = Depends(get_current_portal_user),
):
    if ticket_id <= 0:
        raise HTTPException(status_code=422, detail="ticket_id must be positive")
    result = get_portal_ticket_history(ticket_id, current_user)
    return {"data": result, "meta": {}}
