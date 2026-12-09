
from fastapi import APIRouter

from app.services.location_service import (
    fetch_blocks,
    fetch_floors_by_block,
    fetch_venues_by_floor
)

router = APIRouter(
    prefix="/locations",
    tags=["Locations"]
)


@router.get("/blocks")
def read_blocks():
    result = fetch_blocks()

    return {
        "data": result,
        "meta": {}
    }


@router.get("/blocks/{block_id}/floors")
def read_floors(block_id: int):
    result = fetch_floors_by_block(block_id)

    return {
        "data": result,
        "meta": {}
    }


@router.get("/floors/{floor_id}/venues")
def read_venues(floor_id: int):
    result = fetch_venues_by_floor(floor_id)

    return {
        "data": result,
        "meta": {}
    }
