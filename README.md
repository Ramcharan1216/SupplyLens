# SupplyLens

**Supply Chain Intelligence Platform for Small Retail Businesses**

SupplyLens is a final-year college project with the potential to become a retail product. Its central question is *What should I buy this week, given what I can sell, what is on the way and what I can afford?* The store owner makes the final decision.

**Sprint 1 is in progress. S1-01 through S1-06A are complete.** The [four ORM mappings](#account-and-store-schema) passed [offline regression checks](#s1-06a). No migration has been generated or applied. S1-06B awaits owner approval.

[Scope](#scope) Â· [Architecture](#architecture) Â· [Workflows](#workflows) Â· [Database](#logical-database) Â· [Data](#data-strategy) Â· [Intelligence](#intelligence-and-analytics) Â· [Environment](#development-environment) Â· [Roadmap](#roadmap) Â· [Activity log](#development-activity-log)

This README is the project record. [AGENTS.md](AGENTS.md) governs development. [knowme.md](knowme.md) explains the design with examples for the team.

## Scope

### Problem, users and goals

A supermarket can have ten cartons in the stockroom, three past their expiry date and another delivery due too late for tomorrow's customers. A single stock count hides all three problems. General stores and supermarkets need to see sellable quantities, upcoming deliveries and the evidence behind a purchase suggestion.

SupplyLens aims to make inventory visible, reduce stockouts, overstock and expiry losses, and help owners compare suppliers and spending. Its proposed distinction is the combination of daily stock records, existing billing data and explainable purchasing advice in one workflow. Retail KPIs should help owners trace a result to the transactions and data gaps behind it.

**Market considerations.** Validate whether owners can register an unfamiliar product unaided, map their existing billing columns and explain a suggested order. Time spent entering data, differing billing formats and incomplete cost records may limit adoption. Market fit and competitor advantages remain unverified. Electrical shops and other retail sectors are future audiences.

**Design direction.** Use Katana as inspiration for inventory, purchasing, product workflows and navigation. Study Potara Studioâ€™s Quantara Inventory Management Dashboard for KPI cards, chart placement and information hierarchy. Use original SupplyLens layouts, branding and assets. Give owners with limited digital experience plain labels, few required fields, keyboard access, readable contrast and text alongside color indicators.

### Functional requirements and approved MVP

The numbered capabilities below are planned. Estimates stay optional wherever the workflow can proceed safely.

| # | Capability | What the owner or staff member should be able to do |
|---|---|---|
| 1 | Authentication and stores | Sign in and work within an authorized membership and role. |
| 2 | Products and categories | Add and categorize the storeâ€™s own products. |
| 3 | Inventory and movements | Enter known opening stock and trace changes to source events. |
| 4 | Batch expiry | Track different expiry dates for lots of the same product. |
| 5 | Basic sales | Record sale lines, preserve prices and deduct stock atomically. |
| 6 | Standalone mode | Run daily operations and view basic receipts without a billing feed. |
| 7 | Billing integration | Map, preview and confirm CSV or Excel records without double counting. |
| 8 | Suppliers | Compare product sources, lead times and known terms. |
| 9 | Quick purchase | Use the default short workflow for routine purchases. |
| 10 | Planned purchase | Record ordered quantities and follow outstanding lines. |
| 11 | Partial goods receipts | Post accepted quantities across multiple deliveries. |
| 12 | Inbound logistics | Track expected and actual arrivals, shortages and delays. |
| 13 | Reverse logistics | Record returns to suppliers against the affected batches. |
| 14 | Optional expenses | Record operating expenses when available. |
| 15 | Retail analytics | Inspect sales, stock, supplier performance and supported profit estimates. |
| 16 | Data engineering and quality | Trace imported rows and resolve duplicates, gaps and invalid values. |
| 17 | Baseline demand forecast | Compare seven days of projected sales with history. |
| 18 | Risk intelligence | See inventory, expiry, delay and data quality warnings with evidence. |
| 19 | Purchase recommendations | Review suggested quantities, costs, budget impact and input reliability. |

**Non-functional requirements.** Enforce store isolation, secure sessions, transactional consistency and traceable corrections. Imports must be safe to retry. Show actionable failures and missing inputs. Keep the interface responsive and accessible and the backend maintainable on the local laptop. Performance targets remain open.

**Future scope.** Full statutory POS billing, direct billing APIs, invoice OCR, voice entry, advanced barcodes, regional languages, customer home delivery, automated pipeline orchestration and advanced machine learning including scikit-learn follow the MVP.

## Architecture

### High-level design (HLD)

One modular monolith keeps business services, data engineering and intelligence in a single backend deployment. This limits operational work for a small team. The browser communicates exclusively through the API. PostgreSQL is accessible only through the backend.

```mermaid
flowchart LR
    UI[React presentation] --> API[FastAPI REST routes]
    API --> Gate[Pydantic validation and store authorization]
    Gate --> Services[Business services]
    Services --> Imports[Import pipeline]
    Services --> Intel[Forecasts and rules]
    Services --> Access[SQLAlchemy and Psycopg]
    Imports --> Access
    Intel --> Access
    Access --> DB[(PostgreSQL)]
```

### Technology choices

| Area | Why these tools fit |
|---|---|
| Frontend | React reuses controls across screens. TypeScript describes data contracts. Vite runs and builds the client. React Router maps workflows to pages. |
| Interface | Tailwind CSS keeps spacing and typography consistent. shadcn/ui provides adaptable components. Recharts plots KPIs. Lucide React pairs familiar icons with labels. |
| API | Python matches team experience and data work. FastAPI exposes REST resources over HTTP. Pydantic checks request shapes. Uvicorn serves the application. |
| Persistence | PostgreSQL provides relational constraints and transactions. SQLAlchemy maps records and builds queries. Psycopg connects Python to PostgreSQL. Alembic versions schema changes. |
| Data | SQL aggregates records near storage. Pandas reshapes tabular data. OpenPyXL reads Excel workbooks. PyArrow supports columnar formats such as Parquet. Python with Faker can produce labeled fictional examples. |
| Intelligence | NumPy supports numerical comparisons. Pandas handles time series. Simple moving averages, seasonal-naive forecasts and explicit rules make the reasoning inspectable. |
| Tests | Pytest exercises backend behavior, Vitest checks client logic and Playwright follows a user through a browser. |
| Development | VS Code is the editor and Codex assists with scoped tasks. Git records local history and GitHub can support team review. Python venv isolates packages, pip installs Python dependencies and npm manages frontend packages. |

### Low-level design (LLD)

Routes check request types, authenticate the session and authorize store access before dispatch. Services check business rules and group related writes in one transaction. The data access layer scopes queries and joins to the authorized store. Database keys and constraints protect relationships. Imports keep source identities and validation outcomes. Intelligence runs record inputs, time windows and methods. The first four mappings define their columns and indexes. Business endpoints, locking strategy and the remaining physical schema are still planned.

### Security architecture

Hash passwords with Argon2. Use revocable server-side sessions and HttpOnly cookies to limit script access to session identifiers. Use CSRF protection for state changes and appropriate Secure and SameSite attributes. Enforce role permissions and current store membership for every operation, including file previews, analytics and exports. Validate file type, size and contents. Keep secrets in server environment variables and private data out of version control, browser bundles and logs. The application uses its own database role. Administrative access is separate.

## Workflows

1. **Standalone operation.** Establish store membership, register categories and products, then enter known opening quantities as batch movements. Keep unknown stock distinct from zero. Record sales, purchases and deliveries directly. Review basic receipts, KPIs and advice.
2. **Sale.** Check the requested quantity against sellable batches. Allocate dated goods by first-expiring, first-out (FEFO). Protect the check and deduction from concurrent sales. Save the sale, lines, historical prices, known costs and movements together. Roll back on failure. A manual sale updates inventory immediately without waiting for ETL.
3. **Quick or planned purchase.** Quick purchase defaults to a short entry flow. A planned order records lines and expected arrivals. Save related order writes together. An order alone has no stock effect. A quick entry for goods already received must still post a receipt.
4. **Inbound delivery.** Match each arrival to its order lines. Record accepted quantities and batches, including known expiry dates. Post receipt lines and positive movements atomically, exactly once. Receiving 6 of 10 leaves 4 pending. Retain delivery timing for supplier analysis.
5. **Supplier return.** Identify the supplier, batch, quantity and reason. Check available physical units. Post the return lines and outward movements together. Preserve the original receipt and movement history.
6. **Integration.** Upload a billing export, map external fields, review validation failures and possible duplicates, then confirm accepted rows. Match existing manual entries before counting sales. Historical imports affect analytics without deducting today's inventory. Reconcile any difference against a physical count with a separately reviewed adjustment.
7. **Owner review.** Inspect expiry, stock, delivery risks and optional expenses. Compare advice with available cash and input quality. The owner can change or decline a suggestion. Generating advice never places an order.

## Logical database

The 26 approved tables are a logical target. S1-06A maps the first four in Python. The other 22 designs, views and database migrations remain planned. Aim for Third Normal Form (3NF) by storing each fact with its owner. Historical prices belong to the transaction even if catalog prices later change.

| Design rule | Application |
|---|---|
| Keys and constraints | Use BIGINT identifiers, primary and foreign keys, uniqueness and validity checks. Prevent cross-store links. Protect against duplicate posting and repeated imports. |
| Numeric precision | Use NUMERIC(14,2) for amounts, NUMERIC(14,3) for quantities and NUMERIC(14,4) for unit costs and prices. |
| Dates and metadata | Use DATE for business and expiry dates, TIMESTAMPTZ for events and JSONB for variable import data. |
| Inventory | Stock movements are authoritative. Use explicit correction movements. Never silently delete or rewrite history. Exclude expired and damaged units from sellable stock. Prevent overselling through transactional concurrency control. |
| Change control | Use Alembic for future migrations. Treat missing stock, costs and expiry dates as unknown. |

### Table dictionary

| Module | Table | Purpose and primary relationships |
|---|---|---|
| Identity | users | Login identity with sessions and store memberships. |
| Identity | stores | Business owning memberships, catalog, suppliers, transactions, imports and analysis. |
| Identity | store_memberships | Connects a user and store with a role and membership status. |
| Identity | sessions | Revocable sign-in state belonging to a user. |
| Catalog | categories | Store-specific grouping for products. |
| Catalog | products | Store catalog entry linked to a category, batches, sale lines and suppliers. |
| Inventory | inventory_batches | Lot of a product with expiry and receipt or opening context. |
| Inventory | stock_movements | Signed changes for a store, product and batch traceable to their source event. |
| Sales | sales | Store transaction header and business date grouping sale items. |
| Sales | sale_items | Product and quantity on a sale with the original selling price and known cost. |
| Supply | suppliers | Storeâ€™s trading partners for orders, product terms and returns. |
| Supply | supplier_products | Many-to-many supplier and product link carrying known terms and lead time. |
| Purchasing | purchase_orders | Quick or planned order for a store and supplier, grouping lines and deliveries. |
| Purchasing | purchase_order_items | Product, ordered quantity and quoted unit cost on an order. |
| Inbound | goods_receipts | Individual delivery for an order, grouping accepted lines. |
| Inbound | goods_receipt_items | Received quantity linking a receipt to its ordered item and received inventory batch. |
| Reverse | supplier_returns | Store and supplier return header with status and reason. |
| Reverse | supplier_return_items | Quantity from a specific batch on a supplier return. |
| Finance | expenses | Optional dated operating expense of a store. |
| Imports | import_jobs | Store import with source, mapping, counts and processing state. |
| Imports | import_rows | Original row, normalized fields, duplicate evidence and validation outcome within a job. |
| Intelligence | forecast_runs | Store, method, history window and evaluation context for a forecast. |
| Intelligence | forecasts | Product and horizon values with reliability for a forecast run. |
| Intelligence | risk_alerts | Evidence and status of a store risk linked to an affected product or supplier where relevant. |
| Intelligence | recommendation_runs | Store, input snapshot, rules, budget and generation time for an advice run. |
| Intelligence | recommendations | Product quantity, rationale and owner response within a recommendation run. |

### Account and store schema

S1-06A describes the proposed PostgreSQL schema in [the model package](backend/app/models/__init__.py). The definitions below reflect the current SQLAlchemy metadata. No SQL has been executed against PostgreSQL.

All columns are required except `stores.address` and `sessions.revoked_at`. Every primary key is `BIGINT GENERATED BY DEFAULT AS IDENTITY`. Each `created_at` is `TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP`. Each `is_active` is `BOOLEAN DEFAULT true`. These defaults run on the server.

| Mapping | Columns | Rules |
|---|---|---|
| [User](backend/app/models/user.py) / `users` | `user_id` PK, `full_name VARCHAR(150)`, `email VARCHAR(254)`, `password_hash TEXT`, `is_active`, `created_at` | Nonblank name and hash. Unique, nonempty lowercase email without leading or trailing whitespace. Input normalization and email syntax validation belong to the authentication task. |
| [Store](backend/app/models/store.py) / `stores` | `store_id` PK, `store_name VARCHAR(150)`, `business_type VARCHAR(30)`, `operating_mode VARCHAR(20)`, `address TEXT` nullable, `currency VARCHAR(3) DEFAULT 'INR'`, `timezone VARCHAR(64) DEFAULT 'Asia/Kolkata'`, `is_active`, `created_at` | Nonblank store name, currency and timezone. Business type must be `general_store` or `supermarket`. Mode must be `standalone` or `integration`. |
| [StoreMembership](backend/app/models/store_membership.py) / `store_memberships` | `membership_id` PK, `user_id BIGINT` FK, `store_id BIGINT` FK, `role VARCHAR(20)`, `is_active`, `created_at` | Unique pair `(user_id, store_id)`. Allowed roles are `owner` and `staff`. Index on `store_id`. |
| [AuthSession](backend/app/models/session.py) / `sessions` | `session_id` PK, `user_id BIGINT` FK, `token_hash VARCHAR(64)`, `created_at`, `expires_at TIMESTAMPTZ`, `revoked_at TIMESTAMPTZ` nullable | Unique token digest matching `^[0123456789abcdef]{64}$`. Expiry must be later than creation. Separate indexes on `user_id` and `expires_at`. |

Both `user_id` foreign keys reference `users.user_id`. The membership's `store_id` references `stores.store_id`. All three specify `ON DELETE RESTRICT`. Each relationship uses `back_populates` in both directions. A user can have many sessions and can belong to many stores through memberships. Each store can have many members. Use deactivation and session revocation to retain history. Store access still requires server-side checks in a later task.

#### Validation and account protection

- PostgreSQL 17 [`btrim`](https://www.postgresql.org/docs/17/functions-string.html) removes ordinary spaces by default. The named checks for `full_name`, `password_hash`, `store_name`, `currency` and `timezone` now require a match for `[^[:space:]]`. This requires at least one character outside the [POSIX whitespace class](https://www.postgresql.org/docs/17/functions-matching.html). Empty strings and combinations of spaces, tabs and newlines fail that condition. The database locale can affect how non-ASCII whitespace is classified.
- Email must be nonempty, equal to `lower(email)` and free of whitespace at either end. The constraint rejects an unnormalized value without rewriting it. Each required column also has `NOT NULL` because a [PostgreSQL check](https://www.postgresql.org/docs/17/ddl-constraints.html) can accept an unknown result for a null input.
- The digest pattern lists the permitted ASCII characters explicitly to avoid locale-dependent ranges. Only 64 lowercase hexadecimal characters match. SQLAlchemy [defers the hash columns and raises on implicit loads](https://docs.sqlalchemy.org/en/21/orm/queryguide/columns.html). Future authentication queries must explicitly select the needed hash. Exclude hashes from logs and responses even when loaded.
- Parent collections use [`passive_deletes="all"`](https://docs.sqlalchemy.org/en/21/orm/relationship_api.html). When deleting a parent, SQLAlchemy leaves the foreign keys intact for PostgreSQL to enforce `RESTRICT`.

### Module ER diagrams

Read each relationship from left to right. A fork on the right means many records are possible. A circle allows zero. The sketches focus on primary relationships and omit repeated store links for readability.

**Membership and sessions**

```mermaid
erDiagram
    USERS ||--o{ STORE_MEMBERSHIPS : holds
    STORES ||--o{ STORE_MEMBERSHIPS : grants
    USERS ||--o{ SESSIONS : opens
```

**Catalog, inventory, sales and expenses**

```mermaid
erDiagram
    STORES ||--o{ CATEGORIES : defines
    STORES ||--o{ PRODUCTS : owns
    CATEGORIES ||--o{ PRODUCTS : groups
    PRODUCTS ||--o{ INVENTORY_BATCHES : has
    INVENTORY_BATCHES ||--o{ STOCK_MOVEMENTS : records
    STORES ||--o{ SALES : records
    SALES ||--|{ SALE_ITEMS : contains
    PRODUCTS ||--o{ SALE_ITEMS : identifies
    STORES ||--o{ EXPENSES : incurs
```

**Suppliers, purchasing, deliveries and returns**

```mermaid
erDiagram
    STORES ||--o{ SUPPLIERS : registers
    SUPPLIERS ||--o{ SUPPLIER_PRODUCTS : offers
    PRODUCTS ||--o{ SUPPLIER_PRODUCTS : appears_in
    SUPPLIERS ||--o{ PURCHASE_ORDERS : receives
    PURCHASE_ORDERS ||--|{ PURCHASE_ORDER_ITEMS : lists
    PRODUCTS ||--o{ PURCHASE_ORDER_ITEMS : identifies
    PURCHASE_ORDERS ||--o{ GOODS_RECEIPTS : receives
    GOODS_RECEIPTS ||--|{ GOODS_RECEIPT_ITEMS : contains
    PURCHASE_ORDER_ITEMS ||--o{ GOODS_RECEIPT_ITEMS : fulfilled_by
    INVENTORY_BATCHES ||--o{ GOODS_RECEIPT_ITEMS : identifies
    SUPPLIERS ||--o{ SUPPLIER_RETURNS : accepts
    SUPPLIER_RETURNS ||--|{ SUPPLIER_RETURN_ITEMS : contains
    INVENTORY_BATCHES ||--o{ SUPPLIER_RETURN_ITEMS : supplies
```

**Imports and intelligence**

```mermaid
erDiagram
    STORES ||--o{ IMPORT_JOBS : owns
    IMPORT_JOBS ||--o{ IMPORT_ROWS : contains
    STORES ||--o{ FORECAST_RUNS : owns
    FORECAST_RUNS ||--o{ FORECASTS : produces
    PRODUCTS ||--o{ FORECASTS : concerns
    STORES ||--o{ RISK_ALERTS : receives
    STORES ||--o{ RECOMMENDATION_RUNS : owns
    RECOMMENDATION_RUNS ||--o{ RECOMMENDATIONS : produces
    PRODUCTS ||--o{ RECOMMENDATIONS : concerns
```

## Data strategy

| Source | Planned use | Limits |
|---|---|---|
| [FreshRetailNet-50K](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K) Â· [Research paper](https://arxiv.org/abs/2505.16319) | Primary real-world forecast evaluation and stockout analysis | CC BY 4.0. Sales quantities are normalized. Never interpret them as physical stock units or money. |
| [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) | Secondary Excel ingestion, billing validation, duplicate, cancellation and return detection | CC BY 4.0. Preserve the source context of a UK online retailer. It cannot represent an Indian supermarket. |
| SupplyLens FreshMart | Proposed fictional Indian supermarket in INR, one store, about 100 products, 10 suppliers and 12 months | Label all outputs synthetic. Reconcile sales, purchases, returns and batch movements. Include supplier delays, expiry, expenses, logistics and deliberate quality issues. |

Keep the three histories separate. Preserve attribution and describe transformations when reusing the licensed sources. No datasets were downloaded or generated during initialization.

### ETL architecture

Extract, transform and load (ETL) describes the import path. Bronze retains source metadata and unchanged rows. Silver maps product identifiers, normalizes units and dates, flags missing values, identifies cancellations and returns, and checks for duplicates within and across uploads. Show ambiguous matches for review. Confirming the same data twice must have a single effect. Gold presents store-scoped SQL views over accepted data and operational records.

```mermaid
flowchart TB
    Upload[CSV or Excel] --> Bronze[Bronze raw rows and source]
    Bronze --> Silver[Silver validation and normalization]
    Silver --> Review[Preview and confirm]
    Review --> History[Accepted history without stock deduction]
    History --> Gold[Gold views and summaries]
    Manual[Manual sale] --> Tx[Sale and movements in one transaction]
    Tx --> Gold
    Gold --> Forecast[Seven-day baseline]
    Gold --> Risks[Risk and quality checks]
    Forecast --> Risks
    Inputs[Expiry, suppliers, sellable stock and arrivals] --> Risks
    Risks --> Advice[Explain proposed quantities and costs]
    Budget[Optional budget] --> Advice
    Advice --> Owner[Owner decision]
```

## Intelligence and analytics

### Forecasts and risks

Forecast the next seven days for each store and product. A moving average uses recent observations. A seasonal-naive baseline repeats the corresponding prior period, such as last week's weekdays. Evaluate on later dates using only information known at the cutoff. Report mean absolute error (MAE) in the seriesâ€™ own units. Use weighted absolute percentage error (WAPE) only when total absolute actuals are meaningfully above zero.

Flag insufficient history, missing days and stockouts that hide unmet demand. Never invent accuracy or confidence probabilities. Check daily projected balances for shortages, slow demand against excess stock, lots unlikely to sell before expiry, late supplier deliveries and data gaps. Explain which observations triggered each alert.

### Purchase baseline

`Recommended quantity = max(0, forecasted demand + safety stock - sellable stock - confirmed incoming stock)`

Use consistent units. Omit optional safety stock when absent and show that assumption. Count incoming quantities only when confirmed and due in time. Compare each day's projected balance with arrivals and remaining shelf life. A delivery on Friday cannot prevent a shortage on Tuesday. Flag lead times longer than the seven-day horizon. Do not extrapolate silently.

Estimate spending from suggested quantities and known unit costs. If the owner supplies a budget, keep the total proposed spend within it and show any unmet need. Separate unpriced lines from a budget-checked proposal. Missing history or lead times lower reliability. If stock is unknown, request a count before giving a firm quantity. Show the arithmetic and let the owner decide.

### Business KPIs and proposed views

| Question | Proposed store-scoped views | Interpretation |
|---|---|---|
| What is on hand and usable? | `vw_inventory_balance`, `vw_sellable_stock`, `vw_expiring_products` | Derive physical quantities from movements, separate unsellable units and flag expiry. Value remaining stock only where batch costs are known. |
| What sold? | `vw_daily_product_sales`, `vw_monthly_revenue` | Sum accepted sales at historical selling prices, accounting for confirmed returns and cancellations once. |
| What is still due? | `vw_supplier_performance`, `vw_pending_purchases` | Compare promised and actual deliveries and ordered versus posted quantities. |
| Can we trust the result? | `vw_data_quality_summary` | Report missing inputs, duplicates, rejected rows and coverage. |
| What did sales earn? | `vw_product_profitability` | Cost of goods sold (COGS) uses the historical cost of units sold. Gross profit equals revenue less COGS. Estimated operating profit subtracts recorded operating expenses from gross profit. |

Never deduct purchases again after COGS. Disclose how much of the period has known costs. Withhold full profit or inventory totals when costs are incomplete. Show any supported subset with its coverage. Optional expenses may be absent, in which case operating profit is unavailable.

## Development environment

| Evidence | Observation |
|---|---|
| Earlier environment audit | Windows 10, Python 3.12.10 (64-bit), pip 25.0.1, venv available, Node.js 26.14.0, npm 11.21.3 via `npm.cmd`, Git 2.52.0.windows.1 and VS Code installed. |
| Earlier PostgreSQL audit | PostgreSQL 17.10 binaries were available. Existing services were running and ports 5432 and 5433 accepted connections. Leave those instances untouched. The default CLI tools resolved to PostgreSQL 16 at audit time. |
| Owner confirmation and local Git check | The laptop has 16 GB RAM according to the owner. The owner reports a successful initial push to the private GitHub repository. A local `origin` remote is configured. No push occurred during S1-02 finalization. |
| Owner confirmation after the audit | The owner initialized and started the dedicated PostgreSQL cluster, created the application role and development database, and checked access separately. The Python backend has yet to connect to PostgreSQL. |

**Dedicated development configuration reported by the owner**

| Setting | Value |
|---|---|
| Server | PostgreSQL 17.10 at `127.0.0.1:55432` |
| Database | `supplylens_dev` |
| Administrator / application roles | `supplylens_admin` / `supplylens_app` |
| Authentication | SCRAM-SHA-256 |
| Startup | Manual with PostgreSQL 17 `pg_ctl` |
| Data directory | `%LOCALAPPDATA%\SupplyLens\PostgreSQL17\data` |

Use the version 17 tools explicitly when a database task is authorized. Keep passwords out of documentation. Verify Node compatibility when choosing frontend package versions.

## Planned repository structure

Create each directory when its work is approved. Sprint 0 created the four root files and local Git metadata. S1-01 added `backend/`, S1-02 added `backend/app/` and `backend/tests/`, S1-03 added `backend/app/core/` for validated settings, S1-04 added `backend/app/db/` for connection management, and S1-05 added the Alembic scaffold and an empty trackable `versions/` directory. S1-06A added `backend/app/models/`.

| Directory | Responsibility |
|---|---|
| `frontend/` | React pages, reusable UI, API client and frontend tests |
| `backend/` | Python dependencies, application, migrations and backend tests |
| `backend/app/` | Assemble the backend modules into one application |
| `backend/app/api/` | REST routes and HTTP responses |
| `backend/app/models/` | SQLAlchemy persistence models |
| `backend/app/schemas/` | Pydantic requests and responses |
| `backend/app/services/` | Business rules and transaction boundaries |
| `backend/app/core/` | Configuration, authentication and security |
| `backend/app/db/` | Database sessions and data access |
| `backend/app/intelligence/` | Forecasts, risks and purchase recommendations |
| `backend/app/pipelines/` | Import mapping, validation and transformation |
| `backend/tests/` | Pytest checks |
| `backend/alembic/` | Versioned database migrations |
| `data/` | Local dataset workspace |
| `data/raw/` | Original source exports |
| `data/processed/` | Cleaned local outputs |
| `data/synthetic/` | Labeled fictional records |
| `scripts/` | Approved repeatable developer utilities |
| `docs/` | Additional specifications linked from this README |

## Development methodology

Start with an owner-approved task and its acceptance criteria. Read the rulebook, inspect existing work, explain the proposed design and make the smallest coherent change. Verify success and failure cases, record results here, update the learning guide when needed and stop for owner review.

- **Approved design** means the owner accepted a decision.
- **Planned** means work remains.
- **Implemented** requires an identifiable working change.
- **Tested** requires recorded checks and outcomes. State the exact behavior covered and any failures.

### Testing and deployment

Use Pytest for store isolation, transaction rollback, concurrent overselling, FEFO, partial receipts, duplicate imports, historical sales, forecast cutoffs and budgets. Use Vitest for input validation, totals, accessible controls and missing-data messages. Use Playwright to exercise a standalone sale and a reviewed billing import through the browser. The current Pytest suite covers configuration, API health, database connectivity code, ORM metadata and session lifecycle. The [S1-06A tests](backend/tests/test_account_models.py) inspect the account and store mappings, compile PostgreSQL definitions and verify Alembic registration in isolation. See [verification results](#s1-06a). Business workflow tests remain planned.

Demonstrate locally first. Render for application hosting and Neon for PostgreSQL are proposed demo options. Recheck free-tier eligibility, quotas, suspension, storage, retention and privacy before any deployment. Use labeled synthetic data for the demo. No paid services are authorized.

## Roadmap

This four-person final-year project has approximately one month, 1–2 hours per day from the main developer and zero additional budget. The sequence below is a proposal. Delivering all 19 capabilities within that time is uncertain.

| Sprint | Focus | Status |
|---|---|---|
| 0 | Documentation, ignore rules and local Git | Complete |
| 1 | Backend foundation, authentication, store isolation, catalog and migrations | In progress. Virtual environment, health endpoint and validated configuration complete. Database connectivity is owner-verified. S1-05 ORM, session and migration scaffolding is implemented and owner-verified. S1-06A mappings and offline checks are complete. The initial migration and store authorization remain pending. |
| 2 | Inventory, batch movements, sales, purchases and receipts | Planned |
| 3 | Imports, quality, baseline forecasts, analytics and UI | Planned |
| 4 | Integrated checks, fictional demo and presentation | Planned |

**Team contributions.** Individual assignments and completed contributions await confirmation from the four team members.

**Current limitations.** The owner reports that the API health route, settings validation, and database health route succeeded. S1-04 runtime checks have not been independently repeated during documentation finalization. The Starlette HTTPX deprecation warning remains, and the cause of recurring PostgreSQL shutdowns has not been established. Alembic 1.20.1 is installed. Online migration execution and live PostgreSQL constraint enforcement are untested. No application schema has been applied. Business workflows, migration revisions, datasets, forecast evaluation and deployment remain planned. OneDrive synchronization may cause file locks or concurrent edits. The approved workspace stays in place. Git ignore rules do not control OneDrive synchronization.

### Technical decision log

| Decision | Reason | Status |
|---|---|---|
| Modular monolith and REST | Keep deployment simple and enforce a single authorization boundary | Approved |
| Dedicated PostgreSQL 17 cluster | Isolate development from existing installations | Owner reports configured |
| Movement history and posted receipts | Trace balances and avoid counting undelivered goods | Approved |
| Quick purchase by default | Reduce steps for everyday buying | Approved |
| Separate historical imports | Protect current inventory from double deductions | Approved |
| Seven-day baselines and owner review | Make assumptions visible and preserve purchasing authority | Approved |
| Local development under OneDrive | Use the owner-selected workspace without relocation | Approved |

Docker is unnecessary for Version 1. Introducing Docker, Spark, Kafka, Airflow, Kubernetes, Redis, TensorFlow or microservices requires approval.

## Development activity log

For each task record the ID, date, objective, implementation details, files changed, commands executed, technical concepts, verification, actual results, issues and solutions, remaining limitations and completion status. Never include secrets in command records.

### S0 Â· 2026-12-26 Â· Local initialization

- **Objective and work.** Establish a documentation-first project. Created README.md, AGENTS.md, knowme.md and .gitignore in the approved empty folder. Initialized the local repository once with `git init -b main`.
- **Commands and concepts.** Used `Get-ChildItem -Force`, `git rev-parse --show-toplevel`, `Set-Content`, `git symbolic-ref --short HEAD`, `git status --short --branch`, `git remote -v` and `git check-ignore --no-index` to inspect the workspace, write the documents and check Git tracking.
- **Verification and resolution.** The sandbox user differed from the folder owner. A per-command `safe.directory` setting scoped to this repository allowed verification. All four files existed and were untracked on main, with zero commits or remotes. Git ignored debug.log and allowed .env.example.
- **Outcome.** Complete for initialization. No application tests or database checks were run. The OneDrive limitation remains.

### S0-R1 Â· 2026-12-26 Â· Requirements review

- **Objective and work.** Align the existing four files with the revised Sprint 0 brief. Document receipt relationships, budget and timing rules, financial coverage, team learning examples and portable paths. Refine exclusions for local data and secrets.
- **Preflight.** `Get-Location`, `Get-ChildItem -Force`, `Get-Content`, `Get-FileHash`, `git rev-parse --show-toplevel`, `git -C .. rev-parse --show-toplevel`, `git status --short --branch --untracked-files=all` and `git remote` confirmed the expected root, no parent repository and four untracked files on main. Reused the existing repository.
- **Changes and concepts.** Updated README.md, AGENTS.md, knowme.md and .gitignore in place using PowerShell and `[System.IO.File]::WriteAllText` with file hash checks. Covered transactional posting, import idempotency, data sufficiency and budget limits.
- **Verification.** Read back UTF-8 content and checked 19 MVP capabilities, exactly 26 table names, nine proposed views, two flowcharts, four ER diagrams, 25 local links and 20 interview or viva questions. A pattern scan found no personal profile paths or common secret formats. Diagram rendering was not tested.
- **Problems and solutions.** The initial piped `git check-ignore --no-index --stdin` check yielded inconsistent matches. Passing paths directly to `git check-ignore --no-index` confirmed 31 exclusions and 16 trackable examples. The first document check counted a table heading and mishandled question marks in links. Corrected the checks and verified all targets.
- **Outcome.** Complete for Sprint 0. `git symbolic-ref --short HEAD`, `git status --short --branch`, `git ls-files --stage` and `git remote` confirmed main, four untracked files, no staged entries, no commits and no remote. The secret scan was limited to the four files. No application tests, database connections or dataset operations ran.

**Sprint 0 planning note.** The proposed first business workflow covers signing in, selecting an authorized store and denying access to another store.

### S1-02 Â· 2026-12-26 Â· FastAPI backend foundation

**Status at initial implementation:** Source completed while dependency installation and runtime checks were pending. See S1-02 finalization below for the later owner-reported results.

The verified first local documentation commit is `5156eb56046b0c7e79fd51487517a3b120309459` with message `docs: initialize SupplyLens project documentation and architecture`. The project owner reports that the initial push to `origin/main` succeeded. The owner also reports S1-01 complete, with the Python 3.12 virtual environment at `%LOCALAPPDATA%\SupplyLens\venv`. This places installed packages and cache files outside the OneDrive project folder, reducing synchronization conflicts and unnecessary cloud storage. The current task did not modify the environment.

**Implementation:** Created `backend/app/__init__.py`, `backend/app/main.py`, `backend/tests/test_health.py`, `backend/requirements.txt`, and `backend/requirements-dev.txt`. The single FastAPI application has title SupplyLens, a project description, version `0.1.0`, and automatic OpenAPI documentation at `/docs`. `GET /api/health` returns HTTP 200 with `{"status":"ok","service":"SupplyLens"}`. The endpoint reports only API process responsiveness. It does not check database availability or business workflows.

**Dependencies at initial implementation:** The application list contained FastAPI, Uvicorn and Pydantic. The development list included the application list plus Pytest and HTTPX. Versions were left unresolved at that stage. Exact pins and evidence are recorded in the finalization below.

**Owner commands, from the project root in PowerShell:**

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
& $venvPython -m pip install -r backend\requirements-dev.txt
Set-Location backend
& $venvPython -m pytest tests\test_health.py -q
& $venvPython -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

While Uvicorn runs, open `http://127.0.0.1:8000/docs` for Swagger UI or `http://127.0.0.1:8000/api/health` for the response. Run the test and server commands from `backend/` so `app` imports correctly. Stop the local server with Ctrl+C.

**Verification:** Before editing, `git status --short --branch` showed a clean `main` tracking `origin/main`. The owner-created virtual environment existed and reported Python 3.12.10, but none of the five packages was installed there. Source syntax and file presence were checked after creation. The Pytest test was written to assert status 200 and exact JSON, but it was not run. At that point, runtime API behavior and dependency resolution were unverified. No database connection was attempted.

**Technical concepts:** ASGI application, REST GET endpoint, OpenAPI documentation, dependency separation, TestClient, and virtual environments. **Issues and limits at initial implementation:** Dependency versions were still open then. A health response cannot indicate database health. No authentication, models, migrations, frontend code or deployable production configuration was added. **Files changed:** the five backend files above, README.md and knowme.md. **Commands used:** repository inspection, package metadata lookup, virtual environment version and package inspection, file creation, and read-only syntax verification.

### S1-02 finalization · 2026-12-26

**Objective and implementation status:** Finalize direct dependency pins and document the owner's successful runtime checks. The foundation remains limited to the FastAPI application, `GET /api/health`, and its Pytest test. The endpoint responds with HTTP 200 and `{"status":"ok","service":"SupplyLens"}` according to the owner. Swagger UI is available at `/docs` when the server is running.

| Requirement file | Direct dependencies and exact installed versions |
|---|---|
| `backend/requirements.txt` | FastAPI 0.168.5, Uvicorn 0.58.0, Pydantic 2.14.4 |
| `backend/requirements-dev.txt` | Includes `requirements.txt`, then Pytest 9.2.0 and HTTPX 0.29.0 |

The exact versions above were read from installed distribution metadata in the existing Python 3.12.10 virtual environment at `%LOCALAPPDATA%\SupplyLens\venv`. The owner reports that installation and `pip check` succeeded. This task did not install, upgrade, or resolve dependencies. Pins apply to the five approved direct packages. Transitive packages are not locked here.

**Owner-reported runtime verification:** Dependency installation succeeded. The pip compatibility check passed. Pytest passed. The FastAPI server started. `GET /api/health` returned the expected response. Swagger UI loaded. No test count, timing, HTTP transcript or command output was supplied, so none is asserted. Codex did not rerun those checks in this finalization.

**Startup and checks from the project root in PowerShell:**

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
Set-Location backend
& $venvPython -m pip check
& $venvPython -m pytest tests\test_health.py -q
& $venvPython -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

While the server runs, inspect `http://127.0.0.1:8000/api/health` and `http://127.0.0.1:8000/docs`. Stop it with Ctrl+C. The health route confirms the API process answers requests. It does not probe PostgreSQL or prove authentication or inventory behavior.

**Files changed:** `backend/requirements.txt`, `backend/requirements-dev.txt`, `README.md`, and `knowme.md`. **Concepts:** direct versus development dependencies, exact version pins, ASGI startup, REST health checks, TestClient and owner-reported evidence. **Commands used by Codex:** read AGENTS.md and README.md, inspect Git and installed package metadata, update the four files, and check file content and diffs. **Remaining limits:** The Pytest count and timing are unknown. No independent runtime test was run during finalization. This task did not connect to PostgreSQL, change application behavior, commit, or push.

### Secure environment configuration

**S1-03 · Implemented 2026-12-26 · Finalized 2026-12-27**

The backend now validates configuration on demand. The project owner supplied the installation and runtime results below. Sprint 1 continues. Python database connectivity remains unimplemented.

#### Owner-reported results

| Check | Result |
|---|---|
| Installation | `pydantic-settings 2.16.4` installed successfully. It brought in `python-dotenv 1.2.5` as a dependency. |
| `pip check` | `No broken requirements found.` |
| BUG-001 | Resolved by the owner, who added `from pathlib import Path` to `backend/tests/test_config.py`. |
| Pytest | **16 passed, 1 warning in 1.14 seconds.** The Starlette HTTPX deprecation warning remains unresolved. |
| Private configuration | The directory was initially missing. The owner created it and copied `backend/.env.example` to `%LOCALAPPDATA%\SupplyLens\config\.env`. The private file exists outside OneDrive and Git. |
| Settings load | `load_settings()` executed successfully. This confirms that the effective settings passed validation. It establishes neither server reachability nor database permissions. |

#### How settings load

The [settings module](backend/app/core/config.py) defines a Pydantic `Settings` class. Importing the module does not load credentials. A caller requests a validated instance through `load_settings()`. The existing `GET /api/health` route works independently of this loader.

1. An explicit `SUPPLYLENS_ENV_FILE` selects a private file. A blank override is invalid.
2. Without an override, Windows uses `%LOCALAPPDATA%\SupplyLens\config\.env`. Other platforms use process environment variables alone.
3. Process environment variables override matching file entries. The loader validates the combined values before returning a settings object.

| Variable | Purpose and accepted values |
|---|---|
| `SUPPLYLENS_APP_ENV` | Application mode, one of `development`, `test` or `production`. |
| `SUPPLYLENS_DB_HOST` | Non-blank database host. The template uses `127.0.0.1`. |
| `SUPPLYLENS_DB_PORT` | Integer from 1 to 65535. The template uses `55432`. |
| `SUPPLYLENS_DB_NAME` | Non-blank database name. The template uses `supplylens_dev`. |
| `SUPPLYLENS_DB_USER` | Non-blank application role. The template uses `supplylens_app`. |
| `SUPPLYLENS_DB_PASSWORD` | Required, non-blank `SecretStr`. The example deliberately leaves it empty. |

The settings representation omits the password. Normal `SecretStr` display masks it, and formatted validation errors hide input values. Keep credentials out of logs, API responses, terminal history and Git. The private file is plain text.

#### Windows setup and verification

The owner has already completed setup. For a new machine with the S1-01 virtual environment, run the following in PowerShell from the repository root. The copy runs only when the destination is missing. The final `$false` prevents overwriting an existing file.

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
& $venvPython -m pip install -r backend\requirements-dev.txt
& $venvPython -m pip check

$configDir = Join-Path $env:LOCALAPPDATA 'SupplyLens\config'
$configFile = Join-Path $configDir '.env'
New-Item -ItemType Directory -Path $configDir -Force | Out-Null
if (-not (Test-Path -LiteralPath $configFile)) {
    $template = (Resolve-Path -LiteralPath 'backend\.env.example').Path
    [System.IO.File]::Copy($template, $configFile, $false)
}
```

For a new copy, fill in the application role's password privately in the local file using an editor. Leave the repository template blank. The tests use temporary files and dummy credentials. The final command below is a separate local check for the owner. It loads the effective configuration and prints only a success message.

```powershell
Set-Location backend
& $venvPython -m pytest tests\test_config.py tests\test_health.py -q
& $venvPython -c "from app.core.config import load_settings; load_settings(); print('Configuration valid')"
```

#### Troubleshooting

| Symptom | What to check |
|---|---|
| Destination directory missing | Run the directory creation step before copying. Confirm the private filename is exactly `.env` and has no `.txt` extension. |
| Settings missing or unexpected | Check whether `SUPPLYLENS_ENV_FILE` points elsewhere. Check variable names and precedence without printing values. Verify that the private password field is populated and the port is in range. |
| Python cannot import `app` or `pydantic_settings` | Run from `backend/` with the S1-01 interpreter. Confirm the development requirements were installed into that same environment. |
| BUG-001 · `Path` undefined in the configuration tests | The type annotations referenced `Path` without importing it. The owner added `from pathlib import Path` at module scope. Run Pytest to check collection and execution. Syntax parsing alone missed the missing name. |
| Starlette warns about HTTPX | The test run succeeded with this warning. Keep it open for a separate dependency review. A successful `pip check` only confirms declared package requirements are satisfied. |

#### Activity and evidence

- **Implementation, 2026-12-26.** Added `backend/app/core/__init__.py`, `backend/app/core/config.py`, `backend/.env.example` and `backend/tests/test_config.py`. Added `pydantic-settings==2.16.4` to `backend/requirements.txt` and updated both guides. The configuration tests cover field validation, overrides, masking and Windows path selection.
- **Initial checks.** At `bcfa7b8`, Codex checked Python syntax and Git ignore rules. The existing health test passed with one Starlette warning. The settings package was absent at that stage, so the new configuration tests had to wait for installation.
- **Finalization, 2026-12-27.** Updated `README.md` and `knowme.md` with the owner's results, BUG-001 resolution, setup and troubleshooting. Codex reviewed the loader and import using `Get-Content` and `rg`, then checked the documentation with `git diff --check` and `git status`. Codex did not repeat the owner's runtime checks, read the private file or connect to PostgreSQL.

### S1-04 · 2026-12-27 · PostgreSQL database connectivity

**Objective and status.** Implement a secure synchronous connection path from the backend to the dedicated PostgreSQL instance. The source and mock tests are written. No new packages were installed and no real database connection or new test suite was run by Codex during this task. The latest local commit verified before work was `e57a8f0` (`feat(backend): add secure environment configuration`). The project owner reports that this commit was pushed to GitHub. No commit or push was made for S1-04.

**Files and responsibilities.** `backend/app/db/connection.py` owns URL creation, lazy engine creation, a read-only probe and disposal. `backend/app/db/__init__.py` identifies the package. `backend/app/main.py` exposes the new health route and disposes the engine during application shutdown. `backend/tests/test_database_connection.py` covers these behaviors using dummy settings and mocks. `backend/requirements.txt` adds the two approved direct dependencies. README.md and knowme.md explain the design.

| Direct dependency | Reason and compatibility evidence |
|---|---|
| [SQLAlchemy 2.1.10](https://pypi.org/project/SQLAlchemy/2.1.10/) | Supplies the engine, URL type, connection pool and SQL execution. PyPI lists a CPython 3.12 Windows x86-64 wheel. |
| [`psycopg[binary] 3.3.11`](https://pypi.org/project/psycopg/3.3.11/) | Psycopg 3 is the PostgreSQL driver used by `postgresql+psycopg`. PyPI lists a matching [binary wheel](https://pypi.org/project/psycopg-binary/3.3.11/) for CPython 3.12 on Windows x86-64. |

The prior FastAPI, Uvicorn, Pydantic and pydantic-settings pins remain unchanged. These versions were verified from release metadata. The owner subsequently reported successful installation and a passing dependency compatibility check. See the S1-04 finalization record below. This task did not independently inspect the installed environment.

#### Connection flow and lifecycle

The database module reuses `load_settings()` from S1-03. It extracts the `SecretStr` value only inside `build_database_url()` and passes it to SQLAlchemy `URL.create()`. The driver name is `postgresql+psycopg`. URL components are never manually concatenated. Neither the URL nor the password is logged or returned by the endpoint.

`get_engine()` creates one engine on the first database operation and reuses it across requests within the process. A lock protects first creation. `create_engine()` prepares the pool and the first `connect()` opens a connection. The pool holds up to five regular connections and permits two temporary overflow connections. `pool_pre_ping=True` checks a reused connection. The pool wait timeout and Psycopg connection timeout are each five seconds. SQL echo is off and SQLAlchemy hides bound parameters in its formatted errors. The `with` block around the probe returns the connection to the pool. The FastAPI lifespan handler calls `dispose_engine()` at shutdown.

The probe executes only `SELECT 1`. It does not create tables or change business data. `GET /api/health/db` reports HTTP 200 with `{"status":"ok","database":"connected"}` on success. A failed probe or expected configuration or connection error reports HTTP 503 with `{"status":"unavailable","database":"disconnected"}`. The response contains no raw exception, URL, password or server detail. `GET /api/health` continues to return `{"status":"ok","service":"SupplyLens"}` without loading settings or opening a database connection. A 503 means a dependency required by this endpoint is unavailable. It does not, by itself, diagnose the cause.

#### Install and verify on the owner's machine

Run the installation and mock tests from the project root. The tests replace the settings loader, engine and query execution with dummy objects. They must never read the private configuration file or contact PostgreSQL.

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
& $venvPython -m pip install -r backend\requirements-dev.txt
& $venvPython -m pip check
Set-Location backend
& $venvPython -m pytest tests\test_database_connection.py tests\test_config.py tests\test_health.py -q
```

For a separate manual check after installation, inspect the owner-managed PostgreSQL 17 instance and start it only if it is stopped. The commands below target the dedicated SupplyLens data directory and port. They must not be run against the existing services on ports 5432 or 5433.

```powershell
$pgCtl = Join-Path $env:ProgramFiles 'PostgreSQL\17\bin\pg_ctl.exe'
$dataDir = Join-Path $env:LOCALAPPDATA 'SupplyLens\PostgreSQL17\data'
& $pgCtl -D $dataDir status
# If stopped:
& $pgCtl -D $dataDir -o "-h 127.0.0.1 -p 55432" start
```

From `backend/`, run `& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. A request to `http://127.0.0.1:8000/api/health/db` then exercises the configured application role without printing credentials. The existing API health route is at `http://127.0.0.1:8000/api/health`. Stop Uvicorn with Ctrl+C. The private `.env` remains outside OneDrive and Git.

**Automated tests.** The new test module checks URL fields and a special-character dummy password, lazy engine reuse and disposal, `SELECT 1` with connection release, HTTP 200 and 503 responses, sanitized configuration and SQLAlchemy failures, API health independence, and lifespan shutdown. It patches settings and database operations so tests cannot reach the real instance. The owner subsequently reported that automated tests passed. The owner reported `25 passed, 1 warning in 1.60 seconds`; the warning is the existing Starlette HTTPX deprecation warning.

**Initial implementation verification.** Before editing, Git showed a clean `main` at `e57a8f0`. Codex parsed the new Python files successfully and observed that SQLAlchemy, Psycopg and its binary distribution were absent from the existing virtual environment. Source review and `git diff --check` were performed. Runtime imports, dependency resolution, the mock tests and actual connectivity were unverified at that initial stage. The previously owner-reported S1-03 result of 16 passed and one warning is historical evidence and does not include S1-04 tests. The Starlette HTTPX deprecation warning remains unresolved. There are no ORM models, migrations, business tables or authentication in this task.

#### S1-04 finalization

**Status, 2026-12-28.** S1-04 is complete and verified by the project owner. The local HEAD is `daa1fdc` (`feat(backend): establish PostgreSQL connectivity`), verified with `git log -1`; the owner reports that this implementation commit was pushed successfully. The owner installed SQLAlchemy and Psycopg, and the dependency compatibility check passed. Codex did not repeat the runtime checks or access PostgreSQL during this documentation update.

| Owner-verified check | Actual result |
|---|---|
| Pytest | `25 passed, 1 warning in 1.60 seconds` |
| Warning | Existing Starlette HTTPX deprecation warning remains |
| PostgreSQL readiness | `127.0.0.1:55432` accepting connections |
| Direct `psql` authentication | Successful for database `supplylens_dev` as application user `supplylens_app` |
| `GET /api/health` | HTTP 200 |
| `GET /api/health/db` after recovery | HTTP 200, database connected |

**Observed troubleshooting sequence.** PostgreSQL was temporarily unavailable and FastAPI correctly returned HTTP 503 from the database health endpoint. The owner restarted the dedicated PostgreSQL instance, verified direct database authentication, then observed HTTP 200 with the database connected from `GET /api/health/db`. The cause of recurring PostgreSQL shutdowns has not been independently established. Do not treat the successful restart as a diagnosis of why the instance stopped.

**Startup and troubleshooting.** Use only the dedicated `%LOCALAPPDATA%\SupplyLens\PostgreSQL17\data` directory and PostgreSQL 17 `pg_ctl.exe` commands above. Check `status`, then start the instance on `127.0.0.1:55432` if it is stopped. Check readiness with `& (Join-Path $env:ProgramFiles 'PostgreSQL\17\bin\pg_isready.exe') -h 127.0.0.1 -p 55432`, then retry the database route. If it remains unavailable, review the selected configuration path, non-secret host and port values, and server status without printing credentials. Leave existing services on ports 5432 and 5433 untouched.

**Documentation update and verification.** This update changes only README.md and knowme.md. Codex read AGENTS.md and the existing README and learning guide, inspected Git status and the local HEAD, reviewed the documentation, and ran `git diff --check`. No application code, requirements, credentials, schema, migrations, commit, or push were changed. The owner's Pytest and HTTP results are reported as supplied and were not independently repeated.

### S1-05

**Task and date.** S1-05, 2026-12-28. **Objective and implementation status.** Establish shared ORM metadata, a synchronous session dependency and migration infrastructure. S1-05 code and tests are written. The local branch was clean `main` at `ac497da` before work. No business models, database tables, migration revisions or database operations were created or run.

**Files.** Added `backend/app/db/base.py`, `backend/app/db/session.py`, `backend/alembic.ini`, `backend/alembic/env.py`, `backend/alembic/script.py.mako`, `backend/alembic/versions/.gitkeep`, and focused tests in `backend/tests/test_db_base.py`, `test_db_session.py`, and `test_alembic_scaffold.py`. Added only `alembic==1.20.1` to `backend/requirements.txt`. Updated README.md and knowme.md. Existing pins and application routes remain unchanged.

**Dependency decision.** [Alembic 1.20.1 release metadata](https://pypi.org/pypi/alembic/1.20.1/json) lists Python 3.12 support, `Requires-Python >=3.10`, `SQLAlchemy>=2.0`, and a platform-independent Python wheel. This fits the owner's Python 3.12 and installed SQLAlchemy 2.1.10. At initial implementation this was metadata compatibility evidence, before installation. The owner subsequently reported that Alembic 1.20.1 installed successfully. The exact dependency resolver output was not supplied.

**ORM and sessions.** `Base` extends SQLAlchemy `DeclarativeBase` with shared `MetaData` and deterministic `pk_`, `fk_`, `uq_`, `ck_`, and `ix_` naming. Future check constraints must supply a descriptive name for the `ck_` convention. At the end of S1-05 there were no mapped tables. `get_session()` creates a synchronous `Session` only when a future request dependency is consumed, using the existing lazy engine. It yields one session, rolls back on a propagated failure, and closes in all cases. Closing an uncommitted session releases resources and abandons pending work. It never commits automatically; business services must explicitly commit successful transaction units. No route uses this dependency yet.

**Alembic configuration.** `alembic.ini` locates the scaffold and contains no database URL. `env.py` points to `Base.metadata`. Online migration execution calls the existing `get_engine()`, which loads the validated private settings only when needed, and closes the connection and disposes the engine afterward. Offline `--sql` mode uses the PostgreSQL dialect without reading settings or connecting to a server. It renders SQL to output and cannot inspect live schema state. The [Alembic offline guide](https://alembic.sqlalchemy.org/en/latest/offline.html) explains the `--sql` behavior. Future models must be imported into the migration environment before autogeneration can see their tables. `versions/.gitkeep` keeps the empty revision directory in Git; it is not a migration.

**Owner verification workflow.** The owner reports that installation, automated tests, and the Alembic `history` and `heads` checks completed. The commands below document the intended local workflow; neither Alembic inspection command applies schema changes.

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
& $venvPython -m pip install -r backend\requirements-dev.txt
& $venvPython -m pip check
Set-Location backend
& $venvPython -m pytest -q
& $venvPython -m alembic -c alembic.ini history
& $venvPython -m alembic -c alembic.ini heads
```

Review the mapped tables first, then inspect the candidate produced by `revision --autogenerate` before applying it. A revision is a versioned source file. `upgrade head` applies approved revisions to a database, while `downgrade -1` reverses one revision if its downgrade is valid and data effects are understood. These commands are **future steps**, not S1-05 actions. Online upgrade and downgrade require a running database and valid private settings. Offline `upgrade head --sql` renders SQL without connecting, but no revisions exist yet. Never accept an autogenerated migration without reviewing its DDL, data impact and store isolation.

**Initial Codex verification before owner installation.** Codex inspected the settings and connection modules and checked Alembic release metadata and the existing environment without reading private configuration. Alembic was absent. A first full Pytest attempt failed because the sandbox could not enumerate Pytest's default temporary directory, and the local `alembic/` namespace directory fooled the initial package skip guard. The skip guard was corrected to check `alembic.config`. UTF-8 byte order marks written by PowerShell were removed from the new files. The final rerun used a fresh isolated temporary path and reported **29 passed, 1 skipped, 1 warning in 0.91s**. The skipped test is Alembic revision discovery pending installation. The warning is the existing Starlette HTTPX deprecation warning. No real database connection, migration command, or schema change was run. Codex parsed the six new Python files, parsed the Alembic INI, confirmed `versions/.gitkeep` is trackable, and ran `git diff --check`. No new source, test or documentation file contains a database credential.

**Commands used by Codex.** `Get-Content` and `rg` inspected existing code and documentation; `git status` checked the workspace; `pip show` checked installed packages; `python -m pytest -p no:cacheprovider --basetemp <fresh temporary path> -q` ran the suite; Python AST and INI parsing checked the new files; `git diff --check` checked tracked changes; and `git ls-files --others --exclude-standard` confirmed the versions marker is trackable. No migration command was run.

**Remaining limitations after initial implementation.** ORM, session and Alembic scaffold code was complete. Alembic runtime discovery was pending installation at that stage. The owner's later verification is recorded below. No first migration, business tables, authentication or live session use exists.

#### S1-05 finalization

**Date, status and objective.** 2026-12-28. Mark S1-05 ORM and Alembic infrastructure verification complete using the owner's installation and command results. This is a documentation update only.

| Owner-reported check | Result |
|---|---|
| Alembic installation | Version 1.20.1 installed successfully |
| Automated tests after installation | All passed; exact Pytest count, warnings and duration were not supplied for this run |
| `alembic history` | Completed without error and showed no revisions |
| `alembic heads` | Completed without error and showed no revision heads |
| Migration execution | No revision generated or applied |

**What this verifies.** Alembic is available in the owner's environment and can discover the configured script directory and its intentionally empty revision graph. `history` and `heads` inspect migration scripts; they do not test a live PostgreSQL migration. The earlier local result of 29 passed, one skipped and one warning in 0.91 seconds was recorded before Alembic installation and is not the owner's post-installation test summary. Codex did not rerun the tests or Alembic commands during this finalization.

**Next recommended task.** S1-06 should define its first approved model and migration scope, review the generated revision, then verify online migration execution only when explicitly authorized. S1-05 created no business tables or migration revision, and online upgrade or downgrade remains unverified.

**Files, commands, concepts and limits.** Updated only README.md and knowme.md. Codex read AGENTS.md and the existing documentation, inspected Git status, checked for stale S1-05 status text with `rg`, and ran `git diff --check`. Concepts recorded are migration script discovery, empty heads, and the distinction between migration infrastructure verification and online schema execution. No credentials, application code, dependencies, database schema, commit or push were changed.

### S1-06A

**2026-12-28 | User and store ORM models | Complete for the approved offline scope**

Starting from `15fea40` on `main`, added the four [account and store mappings](#account-and-store-schema) and their exports in `backend/app/models/`. The classes reuse `Base`, typed `Mapped` attributes, `mapped_column` and the shared constraint names. [Alembic's environment](backend/alembic/env.py) imports the package before using `Base.metadata`. The existing S1-05 tests retain their original assertions.

**Initial verification.** The original suite ran with `python -B -m pytest -p no:cacheprovider --basetemp <fresh-temp-directory> -q --tb=short` from `backend/` and reported **30 passed, 1 warning in 1.34s**. Starlette warned about HTTPX. Separate in-memory checks used a fresh interpreter, a mocked Alembic context and the SQLAlchemy PostgreSQL dialect. The base started empty. The migration environment registered exactly four tables. All 27 column definitions, keys, unique constraints, indexes, relationship pairs and compiled checks were inspected. Ordinary model representations omitted dummy hash values. No private settings, live database or revision was needed.

#### Model refinement and regression testing

The owner explicitly authorized completion after the initial approval block. The objective was to close the whitespace gap and verify the approved four tables and 27 columns. The model review preserved the three restricted foreign keys, identity keys, unique email, token and membership constraints, lookup indexes, role and store choices, and strict session expiry.

- Refined `user.py`, `store.py`, `store_membership.py` and `session.py` under `backend/app/models/`. The [schema notes](#validation-and-account-protection) explain the PostgreSQL checks and hash handling. Type-only imports resolve relationship annotations without circular runtime imports.
- Added [test_account_models.py](backend/tests/test_account_models.py) with 19 regression cases. The previous [base test](backend/tests/test_db_base.py) now loads the base module in isolation so collecting mapped classes cannot invalidate its empty-registry assertions. Updated README.md and [knowme.md](knowme.md).
- Ran `python -B -m pytest -p no:cacheprovider --basetemp <fresh-temp-directory> -q --tb=short` in `backend/` using the existing Python 3.12.10 virtual environment. The complete suite reported **49 passed, 1 warning in 2.50s**. The existing Starlette HTTPX deprecation warning remains. SQLAlchemy 2.1.10 and Alembic 1.20.1 were available without dependency changes.
- Inspected files with `Get-Content` and `rg`, reviewed `git status --short --branch -uall` and `git diff`, and ran `git diff --check` successfully. Git reported line-ending conversion notices. `Get-ChildItem` showed only `.gitkeep` in the versions directory.

**Verification boundary.** Tests inspect metadata and relationships, compile table and index SQL using the PostgreSQL dialect, and check hash loading and object representations. A fresh Python process loads the real Alembic environment with a mocked context and blocked engine and settings access. It confirms that `Base.metadata` starts empty and contains exactly the four mappings after registration. No PostgreSQL connection was opened. Real constraint violations, online migrations, authentication and store authorization remain untested.

**Next step pending S1-06B approval.** After reviewing the models, the owner can generate a candidate from the repository root. This command connects to the configured database to compare its schema with the metadata and writes a revision for review.

```powershell
$venvPython = Join-Path $env:LOCALAPPDATA 'SupplyLens\venv\Scripts\python.exe'
& $venvPython -m alembic -c backend/alembic.ini revision --autogenerate -m "create users stores memberships and sessions"
```

Review the candidate for exactly these four tables, their constraints, indexes and downgrade order. Check for unrelated operations. Generation and application are separate steps. Neither ran in S1-06A. Registration, login and session handling remain future work.
