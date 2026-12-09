CREATE TABLE IF NOT EXISTS authorities (
    authority_id INTEGER PRIMARY KEY AUTOINCREMENT,

    authority_name TEXT NOT NULL UNIQUE,

    email TEXT,

    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),

    sort_order INTEGER NOT NULL DEFAULT 0,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);