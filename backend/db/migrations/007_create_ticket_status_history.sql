CREATE TABLE IF NOT EXISTS ticket_status_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,

    ticket_id INTEGER NOT NULL,

    old_status TEXT,

    new_status TEXT NOT NULL
        CHECK (new_status IN (
            'open',
            'assigned',
            'in_progress',
            'resolved',
            'closed'
        )),

    changed_by INTEGER,

    remarks TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (ticket_id)
        REFERENCES tickets(ticket_id),

    FOREIGN KEY (changed_by)
        REFERENCES authority_users(user_id)
);