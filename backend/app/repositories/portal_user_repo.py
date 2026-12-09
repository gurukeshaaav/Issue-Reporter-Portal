
import sqlite3

from app.core.database import get_connection


def get_active_portal_user_by_email(email: str):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT
                user_id,
                full_name,
                email,
                is_active
            FROM portal_users
            WHERE email = ?
              AND is_active = 1
        """, (email.strip().lower(),)).fetchone()

        if not user:
            return None

        user = dict(user)

        roles = connection.execute("""
            SELECT
                role,
                authority_id
            FROM portal_user_roles
            WHERE user_id = ?
              AND is_active = 1
            ORDER BY role
        """, (user["user_id"],)).fetchall()

        user["roles"] = [
            {
                "role": row["role"],
                "authority_id": row["authority_id"]
            }
            for row in roles
        ]

        return user

    finally:
        connection.close()


def get_active_portal_user_by_id(user_id: int):
    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT
                user_id,
                full_name,
                email,
                is_active
            FROM portal_users
            WHERE user_id = ?
              AND is_active = 1
        """, (user_id,)).fetchone()

        if not user:
            return None

        user = dict(user)

        roles = connection.execute("""
            SELECT
                role,
                authority_id
            FROM portal_user_roles
            WHERE user_id = ?
              AND is_active = 1
            ORDER BY role
        """, (user_id,)).fetchall()

        user["roles"] = [
            {
                "role": row["role"],
                "authority_id": row["authority_id"]
            }
            for row in roles
        ]

        return user

    finally:
        connection.close()
