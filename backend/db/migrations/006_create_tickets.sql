CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,

    ticket_number TEXT NOT NULL UNIQUE,

    reporter_name TEXT NOT NULL,

    reporter_email TEXT,

    reporter_token TEXT NOT NULL,

    block_id INTEGER NOT NULL,

    floor_id INTEGER NOT NULL,

    venue_id INTEGER NOT NULL,

    authority_id INTEGER NOT NULL,

    issue_title TEXT NOT NULL,

    issue_description TEXT NOT NULL,

    priority TEXT NOT NULL DEFAULT 'medium'
        CHECK (priority IN ('low', 'medium', 'high')),

    status TEXT NOT NULL DEFAULT 'open'
        CHECK (status IN (
            'open',
            'assigned',
            'in_progress',
            'resolved',
            'closed'
        )),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    resolved_at TEXT,

    FOREIGN KEY (block_id) REFERENCES blocks(block_id),

    FOREIGN KEY (floor_id) REFERENCES floors(floor_id),

    FOREIGN KEY (venue_id) REFERENCES venues(venue_id),

    FOREIGN KEY (authority_id) REFERENCES authorities(authority_id)
);