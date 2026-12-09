
import sqlite3

from app.core.database import get_connection


def get_user_by_username(username: str):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT
                user_id,
                authority_id,
                username,
                password_hash,
                role,
                is_active
            FROM authority_users
            WHERE username = ?
        """, (username,)).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()


def get_active_user_by_id(user_id: int):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT
                user_id,
                authority_id,
                username,
                role,
                is_active
            FROM authority_users
            WHERE user_id = ?
              AND is_active = 1
        """, (user_id,)).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()


def update_last_login(user_id: int):
    connection = get_connection()

    try:
        connection.execute("""
            UPDATE authority_users
            SET last_login_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (user_id,))

        connection.commit()

    finally:
        connection.close()
