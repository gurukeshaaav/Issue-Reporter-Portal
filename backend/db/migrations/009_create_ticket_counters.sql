CREATE TABLE IF NOT EXISTS ticket_counters (
    counter_id INTEGER PRIMARY KEY AUTOINCREMENT,

    counter_year INTEGER NOT NULL UNIQUE,

    last_number INTEGER NOT NULL DEFAULT 0
        CHECK (last_number >= 0),

    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);