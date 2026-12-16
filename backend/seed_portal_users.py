
from app.core.database import get_connection


# Portal user registry
users = [
    # STUDENT COUNCIL
    ("Tharakaa Srinivasan", "erd_s1401823@csacademy.in", "student_council", None),
    ("Nila Murugavel", "erd_s2405836@csacademy.in", "student_council", None),
    ("Sharvak", "erd_s1401654@csacademy.in", "student_council", None),
    ("Varnicka", "erd_s1602282@csacademy.in", "student_council", None),
    ("Tejaswini", "erd_s2305518@csacademy.in", "student_council", None),

    # STAFF
    ("Reeja R", "reeja.r@csacademy.in", "staff", None),
    ("Vinothkumar G", "vinothkumar.g@csacademy.in", "staff", None),
    ("Saranya V", "saranya.v@csacademy.in", "staff", None),
    ("Anuradha", "anuradha@csacademy.in", "staff", None),
    ("Baranitharan", "baranitharan@csacademy.in", "staff", None),

    # ADMIN / ISSUE RECEIVERS
    ("IT Support Admin", "it@csacademy.in", "admin", 2),
    ("Records Admin", "records.erd@csacademy.in", "admin", 6),
    ("Accounts Admin", "accountant.erd@csacademy.in", "admin", 7),
    ("General Communication Admin", "erode@csacademy.in", "admin", 8),
    ("Parent Communication Admin", "parents.erd@csacademy.in", "admin", 9),

    # REGULAR STUDENTS — ACCESS DENIAL TESTING
    ("Gurukeshaav", "erd_s1401800@csacademy.in", "regular_student", None),
    ("Nithish", "erd_s2305327@csacademy.in", "regular_student", None),
    ("Darshan Karthi", "erd_s1401841@csacademy.in", "regular_student", None),
    ("Cibi Ram", "erd_s1401641@csacademy.in", "regular_student", None),
]


def seed_portal_users(connection, user_records=None):
    """
    Create missing portal accounts and idempotently provision base roles.

    Existing account attributes and extra role assignments are preserved.
    Regular students intentionally receive no portal role.
    """

    records = users if user_records is None else user_records

    # Validate all records before modifying the database.
    for full_name, email, seed_role, seed_authority_id in records:
        if not email or not email.strip().lower().endswith("@csacademy.in"):
            raise ValueError(
                f"Invalid school email domain for account: {full_name}"
            )

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Verify that the role table exists.
        roles_table = connection.execute("""
            SELECT 1
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'portal_user_roles'
        """).fetchone()

        if not roles_table:
            raise RuntimeError(
                "portal_user_roles is missing. "
                "Run database migrations before seeding portal users."
            )

        added = 0
        skipped = 0
        assignments_added = 0

        for full_name, email, seed_role, seed_authority_id in records:

            email = email.strip().lower()

            # Validate the permitted portal roles.
            if seed_role not in {
                "student_council",
                "staff",
                "admin",
                "regular_student",
            }:
                raise ValueError(
                    f"Invalid portal role for account: {full_name}"
                )

            # Admin accounts must reference an existing authority.
            if seed_role == "admin":
                if seed_authority_id is None:
                    raise ValueError(
                        f"Admin account requires an authority: {full_name}"
                    )

                authority_exists = connection.execute(
                    "SELECT 1 FROM authorities WHERE authority_id = ?",
                    (seed_authority_id,),
                ).fetchone()

                if not authority_exists:
                    raise ValueError(
                        f"Authority ID {seed_authority_id} does not exist."
                    )

            elif seed_authority_id is not None:
                raise ValueError(
                    f"Non-admin account cannot have an authority: {full_name}"
                )

            # Check whether the portal account already exists.
            existing = connection.execute(
                """
                SELECT user_id, full_name, role, authority_id
                FROM portal_users
                WHERE email = ?
                """,
                (email,),
            ).fetchone()

            if existing:
                user_id, existing_name, role, authority_id = existing

                if existing_name != full_name:
                    raise ValueError(
                        "An existing portal account has a different "
                        "registered name."
                    )

                # Preserve existing account attributes.
                skipped += 1

            else:
                cursor = connection.execute(
                    """
                    INSERT INTO portal_users
                        (full_name, email, role, authority_id)
                    VALUES (?, ?, ?, ?)
                    """,
                    (full_name, email, seed_role, seed_authority_id),
                )

                user_id = cursor.lastrowid
                role = seed_role
                authority_id = seed_authority_id

                added += 1

            # Provision only permitted portal roles.
            # Regular students receive no portal role.
            if role in {"student_council", "staff", "admin"}:

                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO portal_user_roles
                        (user_id, role, authority_id)
                    VALUES (?, ?, ?)
                    """,
                    (user_id, role, authority_id),
                )

                assignments_added += cursor.rowcount

        connection.commit()

        return {
            "accounts_added": added,
            "accounts_preserved": skipped,
            "role_assignments_added": assignments_added,
        }

    except Exception:
        connection.rollback()
        raise


if __name__ == "__main__":

    connection = get_connection()

    try:
        result = seed_portal_users(connection)

        print("\nPORTAL USER REGISTRY CHECK COMPLETED")
        print("------------------------------------")
        print("New accounts:", result["accounts_added"])
        print("Existing accounts preserved:", result["accounts_preserved"])
        print(
            "Missing role assignments added:",
            result["role_assignments_added"],
        )

    finally:
        connection.close()
