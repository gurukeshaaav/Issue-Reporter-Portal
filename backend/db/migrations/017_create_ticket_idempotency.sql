CREATE TABLE IF NOT EXISTS ticket_idempotency (
    idempotency_id INTEGER PRIMARY KEY AUTOINCREMENT,

    portal_user_id INTEGER NOT NULL,

    idempotency_key TEXT NOT NULL,

    request_hash TEXT NOT NULL,

    ticket_id INTEGER NOT NULL,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (portal_user_id)
        REFERENCES portal_users(user_id),

    FOREIGN KEY (ticket_id)
        REFERENCES tickets(ticket_id),

    UNIQUE (portal_user_id, idempotency_key)
);

CREATE INDEX IF NOT EXISTS idx_ticket_idempotency_ticket
ON ticket_idempotency(ticket_id);
