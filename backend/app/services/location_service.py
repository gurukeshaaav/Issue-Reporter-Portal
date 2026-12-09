
from app.repositories.location_repo import (
    get_all_blocks,
    get_floors_by_block,
    get_venues_by_floor
)


def fetch_blocks():
    """
    Retrieve all active blocks from the database.
    """
    blocks = get_all_blocks()

    return {
        "items": blocks,
        "total": len(blocks)
    }


def fetch_floors_by_block(block_id: int):
    """
    Retrieve all active floors belonging to a block.
    """
    floors = get_floors_by_block(block_id)

    return {
        "items": floors,
        "total": len(floors)
    }

def fetch_venues_by_floor(floor_id: int):
    """
    Retrieve all active venues belonging to a floor.
    """
    venues = get_venues_by_floor(floor_id)

    return {
        "items": venues,
        "total": len(venues)
    }
