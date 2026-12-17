# CS Academy Issue Reporter Portal — Final Release Notes

## Included in this release

- FastAPI + SQLite backend and browser frontend.
- School-email OTP authentication restricted to `@csacademy.in` accounts.
- Active-role discovery and authorization on the server.
- Automatic role selection for a single active role; explicit selection for multi-role accounts, enforced by the API.
- Existing account `erd_s1401800@csacademy.in` provisioned for Student Council, Staff, and Admin (IT Support authority ID 2) in the supplied project database; the included provisioning script can restore these assignments in an existing database.
- Role-aware ticket creation, ticket list, tracking and history.\n- Unapproved legacy department notification recipients are cleared by migration 018; notifications skip delivery until approved department addresses are configured.
- Admin-only status changes scoped to the assigned authority.
- CS Academy red-and-white interface styling based on the supplied reference screenshot.
- Test suite and setup documentation.

## Verification performed for this package

- Backend automated tests: **55 passed** (including the failed-email OTP cleanup regression test).
- Python compilation: see final verification command in the handover instructions.
- Frontend JavaScript syntax: see final verification command in the handover instructions.
- Tests use isolated temporary SQLite databases and mocked notification delivery. No live email was sent.

## Not claimed as complete

- Live OTP email delivery and department notification delivery require approved SMTP credentials. Department email addresses were not supplied, so notification delivery remains deferred.
- Browser acceptance with the school's live accounts and SMTP service has not been performed here.
- Production hosting, HTTPS, production CORS configuration, and deployment sign-off remain deployment tasks.
- The current backend ticket schema does not store reporter class/section, and the current portal does not generate the planned jsPDF report. These plan items remain outstanding rather than being represented as implemented.

## Security and packaging

- The distributed source archive intentionally excludes `.env`, SQLite database files, virtual environments, caches and compiled Python files.
- Run migrations and seed reference data on the target machine after taking a backup of any existing database.
- Keep real credentials only in a locally managed `.env` file; never commit it.
