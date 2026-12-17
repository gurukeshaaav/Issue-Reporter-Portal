# Sprint 3 automated test report

## Automated test suite

Command:

```powershell
python -m unittest discover -s tests -v
```

Result: **47 tests passed** (`Ran 47 tests ... OK`).

## Additional verification

- Python compilation: `python -m compileall -q app` — passed.
- Dependency validation: `python -m pip check` — no broken requirements found.

## Test environment

The test run used temporary, test-only environment values for the required JWT, OTP HMAC, and SMTP settings. No real SMTP credentials were used.

The notification tests mock email delivery. This report does not claim that live email delivery to school mailboxes has been tested.
## Final release package verification — 17 December 2026

The final release package was verified separately from the original Sprint 3 test run.

- Automated test suite: **55 tests passed** (`Ran 55 tests ... OK`).
- OTP verification tests: 3 passed, including failed-email cleanup.
- Database migration checks: all migrations checked successfully.
- SQLite integrity check: `ok`.
- Notification delivery tests use mocks; live school email delivery remains unverified.
