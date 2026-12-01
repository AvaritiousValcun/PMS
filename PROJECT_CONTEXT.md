# Project Context

## Overview
The **Pension Management System (PMS)** is a web‑based application for an academic Software Construction and Development course (SWE4040 A). It simulates an occupational pension institution, managing members, contributions, accounts, calculations, reporting, and an AI‑assisted help service.

## Goals
- Provide a realistic three‑tier architecture (React front‑end, Flask back‑end, SQLite database).
- Enforce role‑based access control (Administrator, Pension Officer, Pension Member, Auditor).
- Implement core business logic (member registration, contribution processing, pension calculations, reporting).
- Offer a professional, trustworthy UI that follows a financial‑services design language.
- Include an extensible AI assistant layer that can answer pension‑related queries securely.

## Stakeholders
| Role | Responsibility |
|------|----------------|
| **Project Lead (You)** | Architecture, implementation, documentation, testing. |
| **Team Members** (Kariuki Rebeccah, Patrick Henry, …) | Development of assigned modules, code reviews, integration. |
| **Course Instructor** | Evaluation of deliverables, grading. |
| **Future Users (Demo Audience)** | Interact with the system to explore pension workflows. |

## Constraints
- Technology stack must remain as specified (React + TypeScript, Flask, SQLite - decided Dec 2026, replacing MySQL).
- No real personal financial data – synthetic demo data only.
- All secrets (AI API keys, DB passwords) must be stored in environment variables, never committed.
- The system must be fully functional locally; optional cloud deployment is out of scope for the initial sprint.

## Deliverables (Phase 1)
1. Project documentation (this file, plus status, schema, API docs, development plan).
2. Folder structure and build scripts.
3. Database schema definition.
4. API contract (OpenAPI/Swagger style).
5. Basic UI skeleton with role‑specific navigation.
6. Unit‑test skeleton for back‑end services.

---

*The following files flesh out the architecture, schema, and plan.*