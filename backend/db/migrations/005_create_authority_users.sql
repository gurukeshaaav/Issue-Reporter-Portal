CREATE TABLE IF NOT EXISTS authority_users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,

    authority_id INTEGER NOT NULL UNIQUE,

    username TEXT NOT NULL UNIQUE,

    password_hash TEXT NOT NULL,

    role TEXT NOT NULL DEFAULT 'authority'
        CHECK (role IN ('authority', 'admin')),

    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),

    last_login_at TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (authority_id)
        REFERENCES authorities(authority_id)
);