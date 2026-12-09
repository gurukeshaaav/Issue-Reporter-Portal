
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings
from app.core.security import ALGORITHM
from app.repositories.portal_user_repo import (
    get_active_portal_user_by_email,
    get_active_portal_user_by_id
)


ALLOWED_PORTAL_ROLES = {
    "student_council",
    "staff",
    "admin"
}


def create_portal_access_token(user: dict) -> str:
    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    )

    payload = {
        "sub": str(user["user_id"]),
        "authority_id": user["authority_id"],
        "role": user["role"],
        "account_type": "portal",
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=ALGORITHM
    )


def authenticate_portal_user(email: str):
    user = get_active_portal_user_by_email(email)

    if not user:
        return None

    active_roles = [
        assignment
        for assignment in user["roles"]
        if assignment["role"] in ALLOWED_PORTAL_ROLES
    ]

    if not active_roles:
        return None

    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "roles": active_roles
    }


def issue_portal_token(user: dict, selected_role: str):
    if selected_role not in ALLOWED_PORTAL_ROLES:
        raise ValueError("Invalid portal role.")

    # Re-fetch current assignments to prevent stale role access.
    current_user = get_active_portal_user_by_id(user["user_id"])

    if not current_user:
        raise ValueError("Portal account is inactive or unavailable.")

    matching_roles = [
        assignment
        for assignment in current_user["roles"]
        if assignment["role"] == selected_role
    ]

    if not matching_roles:
        raise ValueError("You are not authorized for this role.")

    if len(matching_roles) > 1:
        raise ValueError("Multiple authority assignments require selection.")

    assignment = matching_roles[0]

    session_user = {
        "user_id": current_user["user_id"],
        "full_name": current_user["full_name"],
        "email": current_user["email"],
        "role": assignment["role"],
        "authority_id": assignment["authority_id"]
    }

    token = create_portal_access_token(session_user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": settings.JWT_EXPIRE_MINUTES * 60,
        "user": session_user
    }
