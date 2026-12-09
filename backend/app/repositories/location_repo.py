
import sqlite3

from app.core.database import get_connection


def get_all_blocks():
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                block_id,
                block_name,
                is_active,
                sort_order
            FROM blocks
            WHERE is_active = 1
            ORDER BY sort_order, block_id
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_floors_by_block(block_id: int):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                floor_id,
                block_id,
                floor_name,
                is_active
            FROM floors
            WHERE block_id = ?
              AND is_active = 1
            ORDER BY floor_id
        """, (block_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

def get_venues_by_floor(floor_id: int):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT
                venue_id,
                floor_id,
                venue_name,
                is_active
            FROM venues
            WHERE floor_id = ?
              AND is_active = 1
            ORDER BY venue_id
        """, (floor_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
