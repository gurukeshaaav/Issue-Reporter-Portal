"""Regression tests for portal multi-role schema constraints."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from db.migrate import run_migrations


BACKEND_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = BACKEND_DIR / "db" / "migrations"


class PortalRoleSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_dir.name) / "portal_roles.sqlite3"
        run_migrations(self.database, MIGRATIONS_DIR)

        self.connection = sqlite3.connect(self.database)
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO authorities (authority_name) VALUES ('Test Authority A')"
        )
        self.connection.execute(
            "INSERT INTO authorities (authority_name) VALUES ('Test Authority B')"
        )
        self.connection.commit()

    def tearDown(self):
        self.connection.close()
        self.temp_dir.cleanup()

    def create_user(self, name, email, legacy_role, authority_id=None):
        cursor = self.connection.execute(
            """
            INSERT INTO portal_users (full_name, email, role, authority_id)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, legacy_role, authority_id),
        )
        self.connection.commit()
        return cursor.lastrowid

    def test_council_and_staff_roles_can_be_assigned_to_same_user(self):
        user_id = self.create_user(
            "Council Staff Member", "multi@example.invalid", "student_council"
        )

        self.connection.executemany(
            """
            INSERT INTO portal_user_roles (user_id, role)
            VALUES (?, ?)
            """,
            [
                (user_id, "student_council"),
                (user_id, "staff"),
            ],
        )
        self.connection.commit()

        roles = {
            row[0]
            for row in self.connection.execute(
                "SELECT role FROM portal_user_roles WHERE user_id = ?",
                (user_id,),
            )
        }
        self.assertEqual(roles, {"student_council", "staff"})

    def test_admin_requires_authority_and_non_admin_must_not_have_one(self):
        admin_id = self.create_user(
            "Admin User", "admin@example.invalid", "admin", 1
        )
        council_id = self.create_user(
            "Council User", "council@example.invalid", "student_council"
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO portal_user_roles (user_id, role) VALUES (?, 'admin')",
                (admin_id,),
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO portal_user_roles (user_id, role, authority_id)
                VALUES (?, 'student_council', 1)
                """,
                (council_id,),
            )

    def test_role_values_and_duplicate_assignments_are_rejected(self):
        user_id = self.create_user(
            "Staff User", "staff@example.invalid", "staff"
        )

        self.connection.execute(
            "INSERT INTO portal_user_roles (user_id, role) VALUES (?, 'staff')",
            (user_id,),
        )
        self.connection.commit()

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO portal_user_roles (user_id, role) VALUES (?, 'staff')",
                (user_id,),
            )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO portal_user_roles (user_id, role) VALUES (?, 'regular_student')",
                (user_id,),
            )

    def test_admin_can_have_distinct_authority_assignments_but_not_duplicates(self):
        user_id = self.create_user(
            "Multi Authority Admin", "admin.multi@example.invalid", "admin", 1
        )

        self.connection.executemany(
            """
            INSERT INTO portal_user_roles (user_id, role, authority_id)
            VALUES (?, 'admin', ?)
            """,
            [(user_id, 1), (user_id, 2)],
        )
        self.connection.commit()

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                """
                INSERT INTO portal_user_roles (user_id, role, authority_id)
                VALUES (?, 'admin', 1)
                """,
                (user_id,),
            )


if __name__ == "__main__":
    unittest.main()
