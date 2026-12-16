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