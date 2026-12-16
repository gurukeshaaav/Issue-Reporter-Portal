
import sqlite3

DB_PATH = "data/csa_issues.db"
EMAIL = "erd_s1401800@csacademy.in"
AUTHORITY_ID = 2

connection = sqlite3.connect(DB_PATH)

try:
    connection.execute("BEGIN IMMEDIATE")

    account = connection.execute(
        """
        SELECT user_id
        FROM portal_users
        WHERE email = ? AND is_active = 1
        """,
        (EMAIL,),
    ).fetchone()

    if not account:
        raise ValueError("Active Gurukeshaav account not found.")

    user_id = account[0]

    authority = connection.execute(
        "SELECT 1 FROM authorities WHERE authority_id = ?",
        (AUTHORITY_ID,),
    ).fetchone()

    if not authority:
        raise ValueError("IT Support authority not found.")

    connection.execute(
        """
        UPDATE portal_users
        SET role = 'student_council'
        WHERE user_id = ?
        """,
        (user_id,),
    )

    roles = [
        (user_id, "student_council", None),
        (user_id, "staff", None),
        (user_id, "admin", AUTHORITY_ID),
    ]

    connection.executemany(
        """
        INSERT OR IGNORE INTO portal_user_roles
            (user_id, role, authority_id)
        VALUES (?, ?, ?)
        """,
        roles,
    )

    connection.commit()

    print("Gurukeshaav portal roles assigned successfully.")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
