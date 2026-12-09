
CREATE TABLE portal_users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE COLLATE NOCASE,

    role TEXT NOT NULL CHECK (
        role IN (
            'student_council',
            'regular_student',
            'staff',
            'admin'
        )
    ),

    authority_id INTEGER,

    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (authority_id)
        REFERENCES authorities(authority_id),

    CHECK (
        (role = 'admin' AND authority_id IS NOT NULL)
        OR
        (role != 'admin' AND authority_id IS NULL)
    )
);

CREATE INDEX idx_portal_users_role
ON portal_users(role);

CREATE INDEX idx_portal_users_authority
ON portal_users(authority_id);
