# CS Academy Issue Reporter Portal

Bluecode project — Sprint 1 backend implementation.

This repository currently contains the **FastAPI + SQLite backend** for the
CS Academy Issue Reporter Portal. A frontend is not included in this source
package.

## Main capabilities

- Separate Authority and portal authentication flows.
- Email OTP verification for authorized school portal accounts.
- Student Council, Staff, and Admin portal roles.
- Role-based ticket visibility and status-update authorization.
- Ticket tracking and status history.
- Idempotent ticket creation.
- Numbered SQLite schema migrations and reference-data seeds.

## Getting started

See [`backend/README.md`](backend/README.md) for Windows PowerShell setup,
environment configuration, database initialization, portal account
provisioning requirements, API startup, and regression tests.

## Sprint 1

See [`sprint-1-progress.md`](sprint-1-progress.md) for the Sprint 1 progress
report and verification limitations.

## Security reminders

Do not commit `.env` files, real account lists, credentials, database files,
database backups, virtual environments, or local test data. Reporter-token
storage remains a documented hardening item.
