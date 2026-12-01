# Deployment

## Docker (recommended)
1. `cp .env.example .env` at the repo root and set strong `SECRET_KEY`, `JWT_SECRET_KEY`, `SEED_DEMO_PASSWORD`.
2. `docker compose up --build`. The backend container runs `flask db upgrade`, seeds once, then serves with gunicorn; nginx serves the built frontend and proxies `/api/` to it.
3. Open http://localhost:8080. Data persists in the `pms-data` volume (`/data/pms.db`).
4. Back up by copying the SQLite file: `docker compose cp backend:/data/pms.db ./backup.db`.

## Without Docker
Run `flask db upgrade && flask seed` then `gunicorn -w 2 -b 0.0.0.0:5000 run:app` in `backend/`; `npm run build` in `frontend/` and serve `dist/` behind a proxy that forwards `/api/` to the backend (or set `VITE_API_BASE_URL` at build time).

Optional front-end build settings are listed in `frontend/.env.example` (currency, API origin, footer text).

## Production checklist
- Replace both secrets; never ship `Demo@12345`. Set `SEED_FORCE_PASSWORD_CHANGE=1` before seeding if demo users must exist.
- Serve over HTTPS. Keep `FLASK_DEBUG=0`.
- Use a single gunicorn host: the login rate limiter is in-process memory (see KNOWN_GAPS).
- SQLite allows one writer at a time; fine for this scale, and the ledger's balance logic relies on transactions, not row locks.
