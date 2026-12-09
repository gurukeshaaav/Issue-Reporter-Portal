
import sqlite3

from app.core.database import get_connection


def get_all_authorities():
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                authority_id,
                authority_name,
                email,
                is_active,
                sort_order
            FROM authorities
            WHERE is_active = 1
            ORDER BY sort_order, authority_id
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
