-- Department notification mailboxes were not approved/provided.
-- Clear legacy seed recipients so the app never sends to unverified addresses.
UPDATE authorities
SET email = NULL;
