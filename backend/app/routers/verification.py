
from fastapi import APIRouter, HTTPException

from app.schemas.verification import OTPRequest, OTPVerification
from app.services.verification_service import (
    request_email_otp,
    verify_email_otp,
    is_school_email
)
from app.services.portal_auth_service import (
    authenticate_portal_user,
    issue_portal_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Email Verification"]
)


@router.post("/request-otp")
def request_otp(payload: OTPRequest):
    email = str(payload.email).strip().lower()

    if not is_school_email(email):
        raise HTTPException(
            status_code=400,
            detail="Only CS Academy email addresses are allowed."
        )

    user = authenticate_portal_user(email)

    if not user:
        raise HTTPException(
            status_code=403,
            detail="This account is not authorized to access the portal."
        )

    try:
        request_email_otp(email)

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Unable to send verification email. Please try again."
        )

    return {
        "data": {
            "message": "Verification OTP sent successfully.",
            "available_roles": [
                assignment["role"]
                for assignment in user["roles"]
            ]
        },
        "meta": {}
    }


@router.post("/verify-otp")
def verify_otp(payload: OTPVerification):
    email = str(payload.email).strip().lower()

    if not is_school_email(email):
        raise HTTPException(
            status_code=400,
            detail="Only CS Academy email addresses are allowed."
        )

    user = authenticate_portal_user(email)

    if not user:
        raise HTTPException(
            status_code=403,
            detail="This account is not authorized to access the portal."
        )

    # Validate role before consuming the OTP.
    available_roles = {
        assignment["role"]
        for assignment in user["roles"]
    }

    if payload.role not in available_roles:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized for the selected role."
        )

    is_valid = verify_email_otp(email, payload.otp)

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OTP."
        )

    try:
        session = issue_portal_token(user, payload.role)

    except ValueError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    return {
        "data": {
            "message": "Portal login successful.",
            **session
        },
        "meta": {}
    }
