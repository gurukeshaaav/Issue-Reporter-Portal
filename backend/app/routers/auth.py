# PORTAL AUTHENTICATION UPDATE
from fastapi import APIRouter, Depends

from app.schemas.auth_schema import LoginRequest
from app.services.auth_service import login_authority
from app.core.dependencies import get_current_portal_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
def authority_login(credentials: LoginRequest):
    result = login_authority(
        credentials.username,
        credentials.password
    )

    return {
        "data": result,
        "meta": {}
    }


@router.get("/portal-me")
def get_portal_profile(
    current_user: dict = Depends(get_current_portal_user)
):
    return {
        "data": {
            "user_id": current_user["user_id"],
            "full_name": current_user["full_name"],
            "email": current_user["email"],
            "role": current_user["role"],
            "authority_id": current_user["authority_id"]
        },
        "meta": {}
    }
