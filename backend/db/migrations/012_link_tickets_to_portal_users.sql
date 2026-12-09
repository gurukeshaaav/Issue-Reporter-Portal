
ALTER TABLE tickets
ADD COLUMN portal_user_id INTEGER
REFERENCES portal_users(user_id);

CREATE INDEX IF NOT EXISTS idx_tickets_portal_user
ON tickets(portal_user_id);
