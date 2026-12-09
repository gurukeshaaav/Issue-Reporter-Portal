CREATE TABLE IF NOT EXISTS email_logs (
    email_log_id INTEGER PRIMARY KEY AUTOINCREMENT,

    ticket_id INTEGER,

    recipient_email TEXT NOT NULL,

    subject TEXT NOT NULL,

    email_type TEXT NOT NULL
        CHECK (email_type IN (
            'ticket_confirmation',
            'status_update',
            'ticket_assignment'
        )),

    delivery_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (delivery_status IN (
            'pending',
            'sent',
            'failed'
        )),

    error_message TEXT,

    sent_at TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (ticket_id)
        REFERENCES tickets(ticket_id)
);