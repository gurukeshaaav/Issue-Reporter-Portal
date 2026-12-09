from app.core.config import settings
from fastapi import HTTPException, status

from app.repositories.auth_repo import (
    get_user_by_username,
    update_last_login
)

from app.core.security import (
    verify_password,
    create_access_token
)


def login_authority(username: str, password: str):
    user = get_user_by_username(username)

    if not user or not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    if not verify_password(password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    update_last_login(user["user_id"])

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": settings.JWT_EXPIRE_MINUTES * 60
    }
