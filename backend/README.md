# CS Academy Issue Reporter — Backend

FastAPI + SQLite backend for the CS Academy Issue Reporter portal.

## Requirements

- Python 3.12
- A school SMTP account or app password for email OTP delivery

## Local setup (Windows PowerShell)

Run these commands from the repository root:

```powershell
cd backend
py -3.12 -m venv venv
.\\venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` locally. Use different long, random values for
`JWT_SECRET_KEY` and `OTP_HMAC_SECRET`. Add the SMTP account details required
for OTP delivery. Never commit or share `.env`.

## Database setup

Run these commands from the `backend` directory:

```powershell
python -m db.migrate
python -m db.seed
```

`db.migrate` applies the numbered schema migrations. `db.seed` inserts the
location and authority reference data. Both operations are safe to repeat.

### Provisioning portal accounts

This source package does not include real student or staff account records.
Portal accounts must be provisioned by an authorized school administrator
using approved school email addresses. Each account needs a row in
`portal_users` and one or more active assignments in `portal_user_roles`.
Authority login accounts are managed separately in `authority_users` and must
also be provisioned by an authorized operator. This package does not include
real portal or authority account records or a production account-provisioning
interface.

The supported portal roles are `student_council`, `staff`, and `admin`.
Admin role assignments require an `authority_id`; Student Council and Staff
assignments must have `authority_id` set to `NULL`. Ordinary students are not
eligible for portal access.

Do not put real account lists, personal details, passwords, or OTP secrets in
source control. Use a controlled provisioning process for the school's users.

Back up the SQLite database before applying migrations to an existing
installation. The application does not automatically run migrations at startup.

## Run the API

```powershell
python -m uvicorn app.main:app --reload --port 4000
```

- Swagger UI: `http://127.0.0.1:4000/docs`
- Portal ticket history: `GET /api/v1/tickets/{ticket_id}/history` (authenticated; Student Council/Staff see their own tickets, Admin sees tickets assigned to their authority).
- Health check: `http://127.0.0.1:4000/api/v1/health`

## Run regression tests

```powershell
python -m unittest discover -s tests -v
```

The tests use temporary SQLite databases and do not open or modify the local
`data/csa_issues.db` file.

## Important operational notes

- Keep `.env`, `data/*.db`, database backups, and the virtual environment out
  of source-control commits and shared archives.
- Reporter tokens are currently stored in the database in their legacy raw
  format for compatibility. A secure hash migration needs a coordinated
  backfill and compatibility plan for existing tracking credentials.
- OTP request throttling/cooldown and operational monitoring are future
  hardening tasks.
- This repository contains the backend only; it does not include a frontend.
