# Sprint 3 Progress Report — Department Notifications and Frontend Portal

**Project:** CS Academy Issue Reporter Portal
**Sprint:** Sprint 3
**Baseline:** Sprint 2 merged source archive supplied for this work
## Sprint objective

Add best-effort department email notifications to ticket creation and status changes, and provide a browser-based portal frontend that consumes the existing FastAPI APIs.

## Implemented in this delivery

- Added a notification repository for department email lookup and `email_logs` lifecycle updates.
- Added a notification service for ticket-assignment and status-update messages.
- Integrated notifications after ticket persistence; delivery failures do not roll back ticket creation or status changes.
- Prevented notification resend when ticket creation is an idempotent replay.
- Added notification tests for missing department email, successful delivery, and SMTP failure handling.
- Added CORS origins for local frontend development.
- Added a responsive vanilla HTML/CSS/JavaScript frontend with OTP login, role selection, dashboard ticket list, ticket creation, tracking, history display, and Admin status progression.

## Configuration and deployment notes

- Department notification addresses are read from the existing `authorities.email` column. Configure only verified, department-owned `@csacademy.in` addresses in the deployment database before enabling live SMTP delivery.
- Existing seed addresses using `@csacademy.edu` are retained as source data and must be reviewed/updated by the school administrator; this delivery does not invent real department mailboxes.
- SMTP credentials remain environment variables and must never be committed.
- The frontend defaults to `http://127.0.0.1:4000/api/v1`; change the API URL in browser local storage key `csa_api_url` when deploying elsewhere.
- This frontend is a functional starter portal using the existing API contract. It does not replace production hosting, HTTPS, security review, or accessibility testing.

## Verification status

- Automated backend suite: **47 tests passed** (`Ran 47 tests ... OK`).
- Python source compilation: passed with `python -m compileall -q app`.
- Dependency validation: passed with `python -m pip check` (`No broken requirements found`).
- Notification behavior tests use mocked SMTP and verify missing address, successful delivery, and failed delivery logging.
- No live SMTP delivery is claimed. A full browser/API acceptance run against the school's Windows environment, production database, and real role accounts remains to be performed.

## Remaining production tasks

- Replace placeholder department emails with school-approved addresses.
- Restrict CORS to the exact production frontend origin.
- Serve the frontend over HTTPS and configure the production API URL.
- Perform role-by-role browser acceptance testing with real test accounts.
- Configure SMTP credentials securely and perform an approved end-to-end email test.
