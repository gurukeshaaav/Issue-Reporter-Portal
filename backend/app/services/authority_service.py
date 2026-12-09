
from app.repositories.authority_repo import get_all_authorities


def fetch_authorities():
    """
    Retrieve all active authorities from the database.
    """
    authorities = get_all_authorities()

    return {
        "items": authorities,
        "total": len(authorities)
    }
