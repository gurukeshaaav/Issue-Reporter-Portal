
from fastapi import APIRouter

from app.services.authority_service import fetch_authorities

router = APIRouter(
    prefix="/authorities",
    tags=["Authorities"]
)


@router.get("")
def read_authorities():
    result = fetch_authorities()

    return {
        "data": result,
        "meta": {}
    }
