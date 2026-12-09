
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt.exceptions import InvalidTokenError

from app.core.config import settings
from app.core.security import ALGORITHM

from app.repositories.auth_repo import get_active_user_by_id
from app.repositories.portal_user_repo import get_active_portal_user_by_id


bearer_scheme = HTTPBearer()


def get_current_authority(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_active_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authority account is inactive or unavailable",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user


def get_current_portal_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        if payload.get("account_type") != "portal":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid portal authentication token",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user_id = int(payload.get("sub"))
        selected_role = payload.get("role")
        token_authority_id = payload.get("authority_id")

        if selected_role not in {
            "student_council",
            "staff",
            "admin"
        }:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid portal role in authentication token",
                headers={"WWW-Authenticate": "Bearer"}
            )

    except (InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_active_portal_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Portal account is inactive or unavailable",
            headers={"WWW-Authenticate": "Bearer"}
        )

    matching_assignment = next(
        (
            assignment
            for assignment in user["roles"]
            if assignment["role"] == selected_role
            and assignment["authority_id"] == token_authority_id
        ),
        None
    )

    if not matching_assignment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your selected portal role is no longer active.",
        )

    user["role"] = matching_assignment["role"]
    user["authority_id"] = matching_assignment["authority_id"]

    return user

def get_current_ticket_status_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))
        account_type = payload.get("account_type")

    except (InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Portal Admin authentication
    if account_type == "portal":
        selected_role = payload.get("role")
        token_authority_id = payload.get("authority_id")

        if selected_role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only Portal Admins can update ticket statuses."
            )

        user = get_active_portal_user_by_id(user_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Portal account is inactive or unavailable",
                headers={"WWW-Authenticate": "Bearer"}
            )

        matching_assignment = next(
            (
                assignment
                for assignment in user["roles"]
                if assignment["role"] == "admin"
                and assignment["authority_id"] == token_authority_id
            ),
            None
        )

        if not matching_assignment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your Admin role or authority assignment is no longer active."
            )

        user["role"] = "admin"
        user["authority_id"] = matching_assignment["authority_id"]

        return user

    # Existing Authority authentication
    if account_type is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication account type",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = get_active_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authority account is inactive or unavailable",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if (
        payload.get("role") != "authority"
        or user["role"] != "authority"
        or payload.get("authority_id") != user["authority_id"]
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid Authority role or authority assignment."
        )

    return user
