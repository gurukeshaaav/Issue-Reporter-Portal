# Backend review notes

## Source package contents

- The backend uses FastAPI, Pydantic, PyJWT, `pwdlib`, and SQLite.
- Schema changes are applied through numbered SQL migrations.
- Location and authority reference records are inserted by repeatable SQL seeds.
- Real portal account records are intentionally not included in this source package.
- Development-only inspection scripts containing local account identifiers were removed.
- The repository is backend-only; no frontend implementation is included.

## Reviewed implementation details

- Migration `013` is a documented compatibility no-op because migration `012`
  already adds `tickets.portal_user_id`; the historical filename is retained.
- Migration `014` creates `portal_user_roles`, preserves legacy supported role
  assignments, and enforces role/authority constraints with unique indexes.
- Ticket creation validates the active block/floor/venue/authority selection
  before allocating a ticket number.
- Ticket creation stores the idempotency key and request hash in the same
  transaction as the ticket and initial history record.
- OTP values are stored as keyed hashes and consumed atomically with expiry
  and attempt limits.
- `.env.example` contains placeholders only. SMTP and signing secrets belong
  in the local, untracked `.env` file.

## Verification performed on the uploaded source snapshot

- Python compilation check passed for all 44 backend Python source and test files
  before the test replacement; the replacement test file also compiled.
- Automated regression suite: 18 tests passed after replacing the obsolete
  portal seed test with generic schema-constraint tests.
- Fresh migration, repeat migration, reference seed repeatability, and
  migration rollback tests passed.
- FastAPI health endpoint smoke check returned HTTP 200.
- These checks were run against temporary review databases, not the user's
  local database.

## Known limitations and future hardening

- Reporter tokens remain stored in their legacy raw format for compatibility.
  A secure hash migration requires a coordinated backfill and compatibility plan.
- OTP request throttling/cooldown and operational monitoring are not implemented.
- A portal account with multiple Admin authority assignments needs an authority
  selection flow at login; the current login token flow rejects ambiguous
  multiple assignments for the same selected Admin role.
- SMTP delivery was not tested against a real school mail account.
- Full browser/frontend end-to-end tests were not possible because the frontend
  is not part of this repository.
- Authorization tests in the uploaded automated suite do not yet comprehensively
  cover every route and cross-authority combination; retain the separate
  functional verification evidence in the Sprint report and expand automated
  integration coverage in a later test task.
