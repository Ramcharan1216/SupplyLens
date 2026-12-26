# SupplyLens development rulebook

Read this file before every task. The project owner authorizes each task. The store owner makes the final purchasing decision.

## Start and stop rules

1. Read the relevant [README](README.md) sections. Confirm the approved workspace, inspect Git status and understand the existing implementation before editing. Preserve working behavior and unrelated changes.
2. Identify the task ID, date, objective and acceptance criteria. Explain major decisions and assumptions in terms the owner can review. Work only on the approved scope.
3. Follow the architecture, stack and business rules below. Keep changes readable, modular and limited to the task.
4. Run relevant checks, including failure cases. Record actual outcomes, errors, remedies and gaps. State clearly when a check could not run.
5. Update README.md after every task. Update [knowme.md](knowme.md) when features or technical concepts change.
6. Report the result and stop for approval. Never start the next task automatically.

## Project and constraints

SupplyLens aims to help general stores and supermarkets see available stock, reduce shortages, excess purchases and expiry losses, compare suppliers, integrate billing exports and understand retail performance. Recommendations must explain the evidence, consider data quality and respect the owner's budget.

This final-year project has four people, about a month, 1–2 hours daily from the main developer, a 16 GB Windows laptop and no additional budget. Keep a local demo feasible. Use original visuals, accessible controls, simple navigation and easy product registration. Katana and Quantara are design references only. Complete statutory POS billing is outside Version 1.

## Architecture and tools

Use a modular monolith. React calls FastAPI REST routes. Validate requests and authorize store access before invoking business services. Services own transactions. Data access uses SQLAlchemy and Psycopg with PostgreSQL. Data pipelines and intelligence live in the same backend. The browser must never access PostgreSQL directly.

| Area | Approved choices |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, React Router, Recharts, Lucide React |
| Backend | Python, FastAPI, Uvicorn, Pydantic, REST APIs |
| Database | PostgreSQL, SQLAlchemy, Psycopg, Alembic |
| Data | Python, SQL, Pandas, OpenPyXL, PyArrow and Faker for synthetic data |
| Intelligence | Pandas, NumPy, moving averages, seasonal-naive forecasting and explainable rules |
| Testing | Pytest, Vitest and Playwright |
| Development | VS Code, Codex, Git, GitHub, Python venv, pip and npm |
| Deployment | Local first. Render and Neon are proposals. Recheck free terms before any approved demo deployment. |

Scikit-learn is future work. Do not introduce Spark, Kafka, Airflow, Kubernetes, Redis, TensorFlow, Docker or microservices without approval. Do not add unapproved features or dependencies, change the architecture or stack, use paid services without approval, or copy proprietary interfaces, branding or assets.

## Directory responsibilities

Create directories only when the approved task needs them.

| Path | Responsibility |
|---|---|
| `frontend/` | React pages, API client, components and client tests |
| `backend/` and `backend/app/` | Python project and assembly of application modules |
| `backend/app/api/` and `backend/app/schemas/` | HTTP routes and Pydantic contracts |
| `backend/app/models/` and `backend/app/db/` | ORM mappings, sessions and data access |
| `backend/app/services/` and `backend/app/core/` | Business transactions and shared security or configuration |
| `backend/app/pipelines/` and `backend/app/intelligence/` | Imports and transformations, then forecasts, risks and advice |
| `backend/tests/` and `backend/alembic/` | Backend tests and versioned migrations |
| `data/` | Keep original exports in `raw/`, transformed outputs in `processed/` and labeled fiction in `synthetic/`. Keep all three out of Git. |
| `scripts/` and `docs/` | Repeatable utilities and supporting specifications |
| Root | README.md records decisions and progress. AGENTS.md governs work. knowme.md teaches the team. .gitignore excludes local artifacts. |

## Coding standards and security

- Use descriptive names, small functions, Python type hints and explicit TypeScript contracts. Keep routes thin and rules in services. Reuse existing patterns. Explain non-obvious calculations, rounding and date handling.
- Validate API inputs and imported file size, format and content. Expose useful errors without secrets or retailer data. Never suppress errors to pass a test.
- Use Argon2 password hashing, revocable server-side sessions, HttpOnly cookies, appropriate Secure and SameSite settings, and CSRF protection on state changes. Enforce roles and membership on every store-owned read and write. Check linked records belong to the same store.
- Keep secrets in server environment variables. Never expose credentials, tokens or private records in source, client bundles, logs, documentation, chat or fixtures. Use portable paths such as `%LOCALAPPDATA%` in documentation. Never bypass security for a demo.

## Database and operational integrity

- Treat the README's 26 tables as a logical design. Use Alembic for future schema changes. Avoid destructive operations, password resets and unrelated databases. Use the dedicated development instance only within authorized database work. Leave ports 5432 and 5433 untouched.
- Aim for 3NF. Enforce BIGINT primary and foreign keys, constraints and tenant isolation. Use NUMERIC(14,2) for amounts, NUMERIC(14,3) for quantities, NUMERIC(14,4) for unit prices and costs, DATE for business dates and expiry, TIMESTAMPTZ for events, and JSONB for variable import data.
- Treat movements as authoritative. Never silently rewrite or delete stock history. Record an explicit correction. Distinguish physical and sellable quantities, track expiry by batch and apply first-expiring, first-out where appropriate.
- Preserve historical selling prices and known costs. Protect availability checks against concurrent writes. Commit manual sales and deductions together, independent of import ETL. Roll back related writes on failure.
- Default to quick purchase. Planned orders support partial deliveries. Only posted receipts increase purchased stock. Link receipt items to ordered lines and batches. Record supplier returns against the affected batches. Keep related writes atomic and prevent duplicate posting.

## Data quality and recommendations

Keep original rows and source metadata in Bronze, validate and normalize in Silver, and expose store-scoped metrics in Gold. Detect bad units, invalid dates, duplicates, cancellations and returns. Preview and obtain confirmation before applying an import. Retrying must not double count. Historical sales must never deduct current stock. Reconcile discrepancies separately.

Keep FreshRetailNet-50K normalized research data separate from UCI's UK transactions and fictional FreshMart. Label synthetic data. Preserve attribution and units. Never invent missing stock, expiry, cost or expenses. Initial estimates and expenses stay optional. Identify gaps before reporting profit and never deduct purchase costs twice.

Evaluate seven-day baselines chronologically. Explain the data behind alerts. Account for sellable stock, lead time, timely incoming quantities, expiry, optional safety stock and optional budget. Reduce reliability when inputs are weak. Do not claim budget fit without costs or invent model accuracy or confidence. The owner decides whether to order.

## Verification and Git workflow

- Select relevant tests. Use Pytest for authorization, rollback, concurrent sales, expiry, partial receipts, duplicate imports, time splits and budget constraints. Use Vitest for UI behavior and Playwright for complete user journeys. For documentation changes check accuracy, links, referenced files and applicable Git behavior.
- Inspect Git status before and after work. Keep source, tests, migration history, dependency lockfiles and documentation trackable. Keep private data, downloads, credentials and database backups outside version control. Verify ignore behavior where relevant.
- Never modify unrelated projects, delete important data or perform destructive database operations. Do not stage, commit, rewrite history, push, provision services or deploy without explicit authorization. Do not configure a GitHub remote during Sprint 0.

## Definition of done

The approved scope and acceptance criteria are met, relevant checks have run, security and store boundaries are preserved, and the owner can review the evidence. Record task ID, date, objective, implementation details, changed files, commands without secrets, concepts, verification, actual results, problems, solutions, remaining limitations and status in the README activity log. Keep approved design, planned functionality, implementation and tested behavior distinct.

Report missing criteria as partial or blocked. Never fabricate facts, APIs, libraries, datasets, development history or test results. Never claim incomplete work is finished. Stop and await owner approval.
