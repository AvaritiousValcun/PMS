# Development Plan

**Goal:** Deliver a fully functional Pension Management System (PMS) in incremental, test‑driven stages while maintaining high code quality, security, and documentation.

---

## 1. Project Folder Layout
```
PMS/
├─ backend/                # Flask application
│   ├─ app/
│   │   ├─ __init__.py
│   │   ├─ config.py
│   │   ├─ models/          # SQLAlchemy ORM entities
│   │   ├─ schemas/         # Marshmallow / Pydantic schemas
│   │   ├─ resources/       # Flask‑RESTX resources (endpoints)
│   │   ├─ services/        # Business‑logic layer
│   │   ├─ auth/            # JWT auth utilities
│   │   └─ migrations/      # Flask‑Migrate scripts
│   ├─ tests/               # Pytest suite
│   ├─ requirements.txt
│   └─ run.py               # Entry point
├─ frontend/               # React application (TypeScript)
│   ├─ src/
│   │   ├─ api/            # API client wrappers
│   │   ├─ components/     # Reusable UI components
│   │   ├─ pages/          # Role‑specific page containers
│   │   ├─ routes/         # React‑Router configuration
│   │   ├─ store/          # State management (Redux or Context)
│   │   ├─ styles/         # Tailwind/Tailwind config or CSS modules
│   │   └─ App.tsx
│   ├─ public/
│   ├─ tsconfig.json
│   ├─ vite.config.ts      # or CRA config
│   └─ package.json
├─ docs/                    # Additional documentation
│   ├─ DESIGN_GUIDELINES.md
│   └─ UI_MOCKUPS/          # (optional) design screenshots
├─ .env.example            # Template for environment variables
├─ docker-compose.yml       # Optional containers for DB & backend
└─ README.md               # Project overview and setup instructions
```

---

## 2. Phase Breakdown
| Phase | Duration (days) | Deliverables | Acceptance Criteria |
|------|----------------|--------------|---------------------|
| **0 – Setup** | 1 | Repo initialized, docs added, folder structure created | `git init`, all markdown files present, `.gitignore` excludes env files |
| **1 – Database** | 2 | SQLAlchemy models, initial Alembic migration, seed script | `flask db upgrade` creates all tables, `pytest` passes model unit tests |
| **2 – Auth Backend** | 2 | JWT login/refresh/logout, `users` & `roles` endpoints, password hashing | Secure password storage (`bcrypt`), token expiry, admin‑only user management |
| **3 – Member & Employer Modules** | 3 | Endpoints, service layer, validation, basic UI pages (list, create, edit) | CRUD operations succeed, UI forms perform client‑side validation, role‑based guard works |
| **4 – Pension Account & Contributions** | 4 | Transaction handling, contribution verification, balance calculation logic, UI dashboards | Contributions create transaction entries, balance reflects summed verified amounts, duplicate prevention works |
| **5 – Pension Calculator & Reports** | 4 | Calculation service, projection algorithm, PDF/Excel export, reporting UI | Calculations match known test vectors, generated files download correctly, filters work |
| **6 – AI Assistant Integration** | 3 | Backend proxy to LLM (configurable), `/ai/query` endpoint, UI chat widget | AI requests are authenticated, error fallback when API key missing, no secrets exposed to frontend |
| **7 – Security Hardening & Auditing** | 2 | Audit log middleware, CORS config, rate limiting, input sanitisation | All privileged actions logged, security tests (OWASP) pass |
| **8 – Front‑end Polish** | 3 | Responsive layout, theme (navy/gray/green), navigation drawer, role‑specific menus, charts (e.g., chart.js) | UI matches design guidelines, works on desktop browsers, no console errors |
| **9 – Testing & CI** | 2 | Full unit/integration test suite, GitHub Actions workflow | 80%+ coverage, pipeline runs on push, failures block merge |
| **10 – Documentation & Release** | 2 | README, deployment scripts, final project report | Instructions allow a fresh machine to `docker compose up` and access the app |

**Total Estimated Time:** ~27 days (fits the 19‑day implementation plan with some overlap; can be compressed by parallel work).

---

## 3. Immediate Next Steps (to be approved)
1. **Create the folder hierarchy** as shown above and commit the initial skeleton.
2. **Add a basic `requirements.txt`** for the backend (Flask, Flask‑SQLAlchemy, Flask‑Migrate, PyJWT, bcrypt, marshmallow, etc.) and a `package.json` for the frontend (React, TypeScript, Tailwind, react‑router‑dom, axios, chart.js).
3. **Generate the first Alembic migration** from `DATABASE_SCHEMA.md`.
4. **Write a simple health‑check endpoint** (`/api/v1/health`) to verify the backend is running.
5. **Update `PROJECT_STATUS.md`** with these actions.

---

## 4. Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| Scope creep (adding extra modules) | Delays | Freeze scope until core phases complete; add optional features later |
| Missing AI credentials | Functionality loss | Provide fallback static responses; allow environment variable to be optional |
| Database migration conflicts | Data loss | Use version‑controlled migrations, never modify existing tables without new migration |
| Security oversights | Vulnerabilities | Conduct a security checklist after each phase, run static analysis tools |

---

## 5. Communication
- **Branch strategy:** `main` protected, feature branches per module, PRs reviewed by at least one teammate.
- **Stand‑up:** Short daily sync (15 min) to report progress, blockers.
- **Demo:** End of each phase a short demo of completed functionality.

---

*Please review this plan and confirm whether we should proceed with step 1 (folder creation) or adjust any timelines.*