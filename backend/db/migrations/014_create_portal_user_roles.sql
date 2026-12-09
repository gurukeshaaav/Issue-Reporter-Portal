
CREATE TABLE portal_user_roles (
    user_role_id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    role TEXT NOT NULL CHECK (
        role IN (
            'student_council',
            'staff',
            'admin'
        )
    ),

    authority_id INTEGER,

    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES portal_users(user_id),

    FOREIGN KEY (authority_id)
        REFERENCES authorities(authority_id),

    CHECK (
        (role = 'admin' AND authority_id IS NOT NULL)
        OR
        (role != 'admin' AND authority_id IS NULL)
    )
);

CREATE UNIQUE INDEX idx_unique_non_admin_role
ON portal_user_roles(user_id, role)
WHERE role != 'admin';

CREATE UNIQUE INDEX idx_unique_admin_authority_role
ON portal_user_roles(user_id, authority_id)
WHERE role = 'admin';

-- Preserve existing portal role assignments.
INSERT INTO portal_user_roles (
    user_id,
    role,
    authority_id
)
SELECT
    user_id,
    role,
    authority_id
FROM portal_users
WHERE role IN (
    'student_council',
    'staff',
    'admin'
);
