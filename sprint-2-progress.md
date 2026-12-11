# Sprint 2 Progress Report — Ticket Lifecycle and History Integrity

**Project:** CS Academy Issue Reporter Portal
**Sprint:** Sprint 2
**Scope status:** Implemented and locally verified in the local Git working tree
**Automated regression tests:** 23 passed

## 1. Sprint objective

Strengthen ticket lifecycle rules, protect ticket-history access using the existing portal visibility rules, and verify that ticket updates and their history records remain atomic.

## 2. Completed implementation

- Centralized the permitted status-transition map in the ticket repository:
  - `open` → `assigned`
  - `assigned` → `in_progress`
  - `in_progress` → `resolved`
  - `resolved` → `closed`
- Kept the existing rule that only an Authority user or Portal Admin assigned to the ticket's authority may change status.
- Added authenticated `GET /api/v1/tickets/{ticket_id}/history`.
- Enforced history visibility: Student Council and Staff can view history only for their own tickets; Admin can view history only for tickets assigned to their authority. Out-of-scope tickets return 404 to avoid confirming their existence.
- History results are ordered by `history_id` and identify the actor category (`system`, `authority`, or `portal_admin`) without exposing actor contact details.
- Preserved transactional status update behavior: ticket status and history insertion occur in the same SQLite transaction.

## 3. Verification
## 3. Verification

The complete automated test suite was run from the local Git working tree.

```text
Ran 23 tests in 3.630s

OK
```

Additional operational checks:
- FastAPI application started successfully using Uvicorn.
- Health endpoint returned `healthy`.
- Swagger UI displayed the ticket-history endpoint.
- Ticket-history authorization logic was reviewed in the router, service, and repository.

Sprint 2 tests added:
- All permitted lifecycle transitions and ordered history.
- Rejection of skipped, reversed, and terminal-state transitions.
- Rejection of updates by a different authority without mutation.
- Rollback of the ticket status update when history insertion is deliberately forced to fail.
- History visibility for owner Staff and assigned Admin, with cross-user and cross-authority isolation.

**Verification limitation:** The authorization implementation was reviewed in code; a complete live, role-by-role API authorization test has not yet been performed.


## 4. Operational notes and remaining hardening

- No database migration was required; the existing history table already stores the required actor references and timestamps.
- Reporter tokens remain in their legacy raw storage format. A secure hash migration is intentionally not included in this sprint because existing tracking credentials need a coordinated backfill and compatibility plan. Keep this as a security-hardening task before production use.
- SMTP throttling/cooldown and comprehensive route-level end-to-end tests remain future work.
- The complete automated test suite has now passed in the local Git working tree.

## 5. API addition

`GET /api/v1/tickets/{ticket_id}/history`

Requires a valid Portal JWT. Student Council/Staff access is limited to tickets created by that portal user. Admin access is limited to the Admin's selected authority.
