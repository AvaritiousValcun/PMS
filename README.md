# Pension Management System (PMS)

Web app for managing pension members, employers, contributions, projections and reports, with an AI assistant for pension questions.
**Stack:** React + TypeScript (Vite, Tailwind) · Flask + Flask-RESTX · SQLAlchemy · **SQLite** · JWT auth.

Roles: **admin** (users, rules, audit), **officer** (members, employers, contributions, calculator, reports), **auditor** (read-only contributions, audit log, reports), **member** (own profile, contributions, calculator, statement, assistant).

## Quick start (Windows CMD or any shell)
```
cd backend
python -m venv .venv && .venv\Scripts\activate          (Linux/macOS: source .venv/bin/activate)
pip install -r requirements-dev.txt
copy ..\.env.example .env                                (Linux/macOS: cp ../.env.example .env)
flask db upgrade
flask seed
python run.py                                            -> API on http://localhost:5000, docs at /api/v1/docs

cd ..\frontend
npm install
npm run dev                                              -> http://localhost:3000
```
Demo logins (password = `SEED_DEMO_PASSWORD`, default `Demo@12345`; synthetic data only):
`admin@pms.demo`, `officer@pms.demo`, `auditor@pms.demo`, `amina@pms.demo` (member; also brian, chloe, daniel, esther).

**Windows shortcuts:** `start_backend.bat` (venv, install, migrate, seed, run), `run_frontend.bat`, and `reset_database.bat` (wipe and re-seed).

## Tests
```
cd backend && pytest --cov=app --cov-report=term-missing
cd frontend && npm run typecheck && npm run build
```
Manual role-by-role checklist: [docs/TEST_PLAN.md](docs/TEST_PLAN.md). CI: `.github/workflows/ci.yml` (coverage gate 80%, migration check, build, `npm audit`).

## Docker
`docker compose up --build` -> http://localhost:8080 (SQLite file lives on the `pms-data` volume). See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Security features
Password hashing (Werkzeug), 5-strike account lock, per-IP login rate limit, JWT with server-side revocation (`/auth/logout`, `/auth/refresh`), forced password change for admin-set passwords, backend permission checks on every route, append-only ledger, full audit log, security response headers.

## Documents
[API_DOCUMENTATION.md](API_DOCUMENTATION.md) · [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) · [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) · [PROJECT_STATUS.md](PROJECT_STATUS.md) · [docs/KNOWN_GAPS.md](docs/KNOWN_GAPS.md) · Reports and demo guide: [docs/reports/](docs/reports/)

## Reset the database
Delete `backend/instance/pms.db`, then `flask db upgrade` and `flask seed`.
