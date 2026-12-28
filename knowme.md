# SupplyLens team learning and viva guide

**Current milestone.** S1-06A defines four SQLAlchemy models for users, stores, memberships and login sessions. Their metadata and compiled SQL passed offline tests. No migration has been generated or applied. All retail examples below are fictional.

[Pitch](#what-is-supplylens) Â· [Store example](#one-day-at-freshmart) Â· [Design](#how-the-parts-fit-together) Â· [Data](#from-a-spreadsheet-to-a-report) Â· [Purchasing](#how-much-should-we-buy) Â· [KPIs](#reading-the-business-numbers) Â· [Interview](#interview-practice) Â· [Viva](#college-viva-practice) Â· [Demo](#proposed-demonstration)

## What is SupplyLens?

SupplyLens is a planned web application for small retail businesses. It should help the people running a shop understand what they can sell, what is likely to run out or expire and what they can afford to order.

### 30-second pitch

â€œImagine a shop with milk in the fridge, some about to expire and more arriving late. How much should the owner buy today? Weâ€™re designing SupplyLens to combine sales, batches, deliveries and billing exports. It will show a seven-day estimate, highlight risks and explain a suggested purchase within the owner's budget. The owner makes the decision.â€

### Two-to-five-minute explanation

â€œGeneral stores and supermarkets make purchasing decisions every day. A stock count can include items that have expired. A supplier may deliver only part of an order. A sales report can show zero sales because the shelf was empty, even though customers wanted the product. We want to help owners see these differences.

Our design supports two starting points. A shop can register products and opening stock, record sales and receive goods directly. A shop that already has billing software can upload a CSV or Excel export. It can check the column mapping, preview rejected rows and confirm the import. Yesterday's imported sales must never deduct today's stock again.

We plan to keep an inventory history for each batch. A sale and its stock deductions should succeed or fail together. Ordering ten cartons and receiving six should add six to inventory and leave four pending. A return to the supplier should identify the original batch. This gives the owner a way to trace the quantity on screen.

For purchasing, we plan to compare a recent average with last week's pattern. We will consider what can be sold, what will arrive in time, what may expire and what the owner wants to spend. If cost data is missing, we cannot promise that an order fits the budget. If a delivery comes too late, the owner should see the likely shortage even when the week's totals look adequate.

React will display the workflows. A Python backend using FastAPI will check permissions and business rules. PostgreSQL will store related records together. We chose one backend with separate modules to keep development manageable for four people. Our first milestone is documentation and local Git setup. The workflows, evaluation and demonstration are future work.â€

The intended distinction is the connection between everyday operations and an explanation the owner can question. Market fit remains to be tested. Version 1 excludes full statutory point-of-sale (POS) billing. Electrical shops and other retailers are possible later audiences.

## One day at FreshMart

Imagine a fictional Indian supermarket selling packets of milk. These numbers illustrate the design and do not come from a real store.

| Event | What a team member should explain |
|---|---|
| Opening count | The owner registers milk in Dairy. Batch A has 6 packets and expires tomorrow. Batch B has 8 and expires later. All 14 are sellable now. |
| A customer buys 5 | First-expiring, first-out (FEFO) takes 5 from A. There are 9 left, 1 in A and 8 in B. The sale and stock deduction must be saved together. |
| The remaining packet in A expires | There are still 9 on site, but only 8 can be sold. Expiry belongs to a batch because packets of one product can expire on different dates. |
| Supplier delivers 6 of 10 ordered | Posting the accepted receipt adds 6 to a new batch. Physical stock reaches 15 and sellable stock reaches 14. Four remain on order. |
| One packet from the delivery is returned | Posting a supplier return against that batch removes 1. The store now holds 14 packets, of which 13 are sellable. The original receipt remains visible. |
| An export includes the morning sale | Flag the possible match before confirmation. Counting the same sale again would overstate demand. Replaying the deduction would understate stock. |

Quick purchase is the default for routine buying. A planned purchase helps track multiple deliveries. Inbound logistics follows expected and accepted deliveries. Reverse logistics follows goods sent back. The owner can start without guessing costs or estimates. Show unknowns and explain which conclusions must wait.

## How the parts fit together

**High-level design (HLD)** describes who talks to whom. React shows the screens. The browser sends a request over HTTP to a FastAPI REST endpoint. The backend checks access and calls a service. SQLAlchemy and Psycopg let that service work with PostgreSQL. Only the backend handles database access. A modular monolith groups related work into modules but lets the team run one backend.

**Low-level design (LLD)** describes one action in detail. Imagine two cashiers trying to sell the last packet.

1. Validate the product and quantity and check the user's role in this store.
2. Begin a transaction, a group of changes that must succeed together.
3. Protect the relevant inventory from competing updates and recheck sellable quantity. Allocate dated lots using FEFO.
4. Save sale lines, historical prices, known costs and batch movements. Commit makes them durable together. Rollback cancels the changes if a step fails.
5. The other sale must see the updated balance or retry safely. It cannot also sell the last packet. The exact concurrency mechanism is still open.

### Understanding the database

A primary key identifies one record. A foreign key points to a related record. Third Normal Form (3NF) keeps each fact with the thing it describes. A supplier's details belong with the supplier. The price charged yesterday belongs to yesterday's sale line because tomorrow's catalog price may change.

| Relationship | Business meaning |
|---|---|
| Users â†” stores | A membership connects one user and one store with a role. A person can work at several stores. A session represents a signed-in user. |
| Category â†’ products â†’ batches â†’ movements | Follow a product from the catalog to a specific lot and its history. Sum signed movements to explain physical stock. |
| Sale â†’ sale items | One checkout can have multiple products. Each line keeps the quantity and actual price. |
| Suppliers â†” products | A supplier can offer many products and a product can have several suppliers. Their link holds terms such as lead time. |
| Purchase order â†’ lines and deliveries | A receipt item identifies the ordered line and received batch. Several deliveries can satisfy one line. Supplier return items identify the batches sent back. |
| Import job â†’ rows | A file has many source rows. Keeping their status lets us explain rejections and retries. |
| Run â†’ results | Forecast and recommendation runs group product results by method and time. Risk alerts preserve evidence. Expenses are optional store records. |

See the [26-table dictionary](README.md#table-dictionary) for exact names. The diagrams describe an approved logical model. No tables were created in Sprint 0.

## From a spreadsheet to a report

ETL means extract, transform and load. Think of an invoice export with columns called Item, Qty and Bill Date.

1. **Bronze** preserves the original rows and their origin. This is provenance, or knowing where a number came from.
2. **Silver** maps the fields to products, quantities and dates. Check units, missing identifiers, duplicate lines, cancellations and returns. Two lines can share an invoice number legitimately. Review uncertain matches.
3. **Confirmation** lets the owner inspect and accept valid rows. Processing the same import twice must produce the same business totals as processing it once. This property is called idempotency.
4. **Gold** uses SQL views to summarize accepted records by store and period. Historical imports inform analytics. Reconciliation is a separate review of differences in current stock.

Manual sales follow the direct transaction path. Waiting for a spreadsheet import would leave the till working with stale stock.

**Why three data sources?** FreshRetailNet-50K supports forecast research and includes stockout information. Its normalized sales cannot be read as packets or rupees. UCI Online Retail is a UK online retailer's data for Excel validation and cancellation tests. Both sources are CC BY 4.0. The planned FreshMart demonstration is fictional, with one Indian store, INR, about 100 products, 10 suppliers and 12 months of history. Keep all three separate. See the [source links and limitations](README.md#data-strategy).

## How much should we buy?

First estimate the next seven days. A moving average smooths recent sales. If daily sales were 4, 8 and 6, the three-day average is 6. A seasonal-naive baseline uses the comparable earlier period, such as last Monday for next Monday. A promotion or change in opening hours may make either estimate unreliable.

**How to evaluate.** Use older dates to make predictions and later dates to score them. Using future sales in training would leak the answer. Mean absolute error (MAE) is the average size of a miss. Weighted absolute percentage error (WAPE) is total absolute error divided by total absolute actual sales, expressed as a percentage. Skip WAPE when that denominator is zero and flag very small totals. A stockout can hide unmet demand, so recorded sales alone may underestimate what customers wanted.

### A separate ordering exercise

Suppose a shop expects to sell 28 tins this week. It wants 4 extra tins as a buffer. It has 10 sellable tins and 6 more confirmed to arrive before they are needed.

- Start with demand plus optional safety stock. Subtract sellable stock and timely confirmed arrivals. Never suggest a negative purchase.
- The baseline gives **max(0, 28 + 4 âˆ’ 10 âˆ’ 6) = 16 tins**.
- At â‚¹30 per tin, 16 would cost â‚¹480. A â‚¹300 budget covers **10 tins** if tins can be bought individually and this is the only item. Show the remaining gap of 6 and let the owner decide.
- If those incoming tins arrive too late, the daily balance can fall below zero earlier in the week. Check lead time and flag needs beyond the seven-day horizon.

**Five risks to explain.** Demand can exhaust sellable stock. Slow sales can leave excess stock. Batches can expire before sale. A supplier can deliver late. Missing or duplicated records can distort all four signals. Show weak evidence explicitly. Unknown cost prevents a budget guarantee and unknown stock prevents a firm quantity. Never invent a confidence percentage.

## Reading the business numbers

A key performance indicator (KPI) helps answer a business question. In a separate fictional example, a store sells 10 items at â‚¹50 each. Each sold item cost â‚¹32. Assume no returns and â‚¹60 in relevant operating expenses for that period.

| KPI | Calculation | Interpretation |
|---|---|---|
| Revenue | 10 Ã— â‚¹50 = â‚¹500 | Value of sales |
| Cost of goods sold (COGS) | 10 Ã— â‚¹32 = â‚¹320 | Cost attributable to sold items |
| Gross profit | â‚¹500 âˆ’ â‚¹320 = â‚¹180 | Sales after covering those goods |
| Estimated operating profit | â‚¹180 âˆ’ â‚¹60 = â‚¹120 | Gross profit after recorded operating expenses |
| Inventory value | 5 remaining items at â‚¹32 = â‚¹160 | Cost of those unsold units, assuming the same known unit cost |

Subtracting purchases again would double count costs. If costs are missing, report known coverage and withhold unsupported totals. Optional expenses left blank do not mean zero expenses. Other useful measures include sellable quantities, units nearing expiry, open order quantities and late deliveries.

## Authentication and security

Authentication answers â€œWho signed in?â€ Authorization asks â€œMay this person perform this action in this store?â€ A valid login alone cannot grant access to another shop.

The planned backend will check passwords using Argon2 hashes. A server-side session remembers the login and can be revoked. An HttpOnly cookie limits JavaScript access to the session identifier. Cross-site request forgery (CSRF) protection helps stop another site from submitting an unwanted change using a signed-in browser. Every request needs the appropriate role and store membership. Secrets belong in server environment variables. The browser never receives a database password.

## Why these technologies?

| Job | Selection and reason |
|---|---|
| Screens | React reuses product forms and tables. TypeScript catches mismatched fields during development. Vite runs and builds the frontend. React Router connects pages. |
| Visual clarity | Tailwind CSS keeps layout consistent. shadcn/ui offers adaptable components. Lucide React supplies icons to complement labels. Recharts draws charts for business trends. |
| Backend | The team can use Python for rules and data work. FastAPI handles REST requests, Pydantic checks their structure and Uvicorn runs the server. |
| Storage | PostgreSQL enforces relationships and transactions. SQLAlchemy maps application records and builds queries. Psycopg connects Python to PostgreSQL. Alembic tracks schema changes over time. |
| Data and forecasts | OpenPyXL reads Excel, PyArrow handles columnar data, Pandas cleans tables and groups dates, SQL summarizes stored records and NumPy supports numerical calculations. Faker can create fictional examples. |
| Testing | Pytest checks backend rules, Vitest checks interface behavior and Playwright verifies complete browser journeys. |
| Development | VS Code provides the editor and Codex assists with approved work. Git tracks local versions and GitHub can support team review. A Python virtual environment isolates packages, pip manages Python dependencies and npm manages frontend dependencies. |
| Demonstration | The local laptop avoids hosting costs. Render and Neon are proposed options for a hosted app and PostgreSQL database if their free terms still fit at deployment time. |

### Concepts to practise

- **Python.** Type hints document expected values. Runtime validation checks real input. Decimal arithmetic helps preserve price precision. A context manager can manage a transaction and ensure cleanup. Exceptions should explain why a write failed. A pure function can calculate a suggested quantity from inputs without changing stock.
- **SQL.** JOIN connects related records. GROUP BY combines sale lines by product and date. NULL means unknown. A unique constraint can prevent repeat identifiers within a store. A view gives a reusable query a name. An index can speed up lookups. A window function can show a running balance while retaining each movement.
- **Common reporting mistake.** Joining one order line to two receipt lines repeats the ordered quantity. Add up receipts by order line first, then compare each total with the quantity ordered.

## Interview practice

1. **Why a modular monolith?** One backend is manageable for four people. Clear module boundaries keep imports and forecasts separate from immediate sales processing.
2. **Why PostgreSQL?** Constraints preserve relationships, transactions group changes and SQL supports analysis of the same records.
3. **How would you test store isolation?** Sign in as a member of store A and request store B's records. Expect denial for reads and writes, with no data disclosed or modified.
4. **Why keep movement history?** It explains how each balance arose. Record corrections as new movements so earlier events remain visible.
5. **How do you prevent overselling?** Protect the availability check and write inside the transaction. Test two simultaneous attempts to sell the last unit. At most one should succeed.
6. **How can one order have two receipts?** Each delivery has its own header. Receipt lines link the delivered quantity to an ordered line and a batch.
7. **What makes an import safe to retry?** Stable source identifiers, duplicate checks and confirmation ensure repeated rows have only one effect.
8. **Why use chronological evaluation?** Forecasts must only use information available on the day they would have been made.
9. **How could a forecast fail despite low historical error?** A stockout, unusual promotion or changed buying pattern can make the past unrepresentative.
10. **How do you handle an unknown cost?** Mark the gap, withhold unsupported profit totals and keep the item outside a budget-verified proposal.

## College viva practice

1. **What is the projectâ€™s main objective?** Help small retailers make informed stock and purchasing decisions while retaining control.
2. **Why track expiry at batch level?** Deliveries of the same product can expire on different dates.
3. **What is the difference between a purchase and a receipt?** An order records intent. A posted receipt records accepted goods and adds the received quantity.
4. **Why can physical stock exceed sellable stock?** Expired or damaged items can still be on the premises.
5. **Can a shop use SupplyLens without existing billing software?** Standalone entry is planned for that situation. Full statutory POS billing is future scope.
6. **Why keep the datasets separate?** They have different origins, units and purposes. Combining them would create a false business history.
7. **Why start with simple forecasts?** The owner can follow the arithmetic and the team can measure a baseline before considering advanced models.
8. **What if the owner skips expense entry?** Gross profit may be available if costs are known. Estimated operating profit needs adequate expense records.
9. **Can a recommendation order stock?** No. The owner reviews, changes or declines the suggestion.
10. **What has actually been completed?** The backend has validated settings, API and database health checks, an ORM base, session management and Alembic infrastructure. Four account and store models passed offline checks. Physical tables, login and retail workflows are still pending.

## Proposed demonstration

After implementation, introduce FreshMart as fictional. Four teammates can rehearse one sequence together. These are suggested speaking parts, with no assignments confirmed.

1. **Problem and shop.** Sign in, select the store, register a product, and show two batches with different expiry dates.
2. **Operations.** Sell from the earlier batch. Show the movement, a quick purchase, a partial planned delivery and a supplier return.
3. **Data and trust.** Preview a billing export with a duplicate and cancellation. Explain why confirmed history leaves current stock unchanged. Show the data quality summary.
4. **Decision.** Explain a seven-day estimate, an expiry warning, a budget limit and any missing cost. Ask the owner to choose the final order and summarize what remains uncertain.

## Limits and future scope

This demonstration has yet to run. The owner previously checked access to the dedicated PostgreSQL instance separately. The owner reports that the Python backend connection probe succeeded after the dedicated instance was restarted. Forecast quality and an online demo remain unverified. The one-month schedule may require prioritizing one complete workflow. OneDrive can cause file conflicts.

Possible later work includes full POS billing, direct billing APIs, invoice OCR, voice entry, advanced barcode workflows, regional languages, scikit-learn after baseline evaluation, home delivery and pipeline orchestration. Update this guide with real evidence as the [project record](README.md#development-activity-log) changes.

## First backend request (S1-02)

**What is FastAPI?** It is the Python framework that receives HTTP requests and maps a URL to a function. The initial SupplyLens application is in `backend/app/main.py`. Its metadata names the service and sets version 0.1.0.

**What is Uvicorn?** It is the ASGI server process that runs the FastAPI application and listens for HTTP requests. It does not contain the SupplyLens business rules.

**What is a REST API?** It is an HTTP interface organized around resources and standard methods. A client sends a request such as GET to a URL and receives a status and response body. This first GET reads API process status and does not change business data.

**What is a health endpoint?** `GET /api/health` is a small route that confirms the API process can answer a request. It is not a database connection test. The expected response is `{"status":"ok","service":"SupplyLens"}`.

**What is HTTP 200?** It is the success status for this GET request. A 200 response paired with the expected JSON is what `backend/tests/test_health.py` checks.

**What is Swagger UI?** FastAPI generates an interactive view of its OpenAPI description at `/docs`. After the server starts, a developer can inspect and try the health route there.

**Request path.** For a live request, Uvicorn passes the browser's GET request to FastAPI. FastAPI selects `get_health` and returns HTTP 200 with JSON. The automated test uses `TestClient` to call the app in process without starting Uvicorn. Both paths work independently of database settings.

The code and Pytest check have been written. The owner reports that the dependencies were installed, the test passed, the server started, the health endpoint responded, and Swagger UI loaded. These are owner-reported runtime results, not checks repeated by Codex.

### Verified backend milestone reported by the project owner

The existing Python 3.12 virtual environment contains FastAPI 0.168.5, Uvicorn 0.58.0, Pydantic 2.14.4, Pytest 9.2.0 and HTTPX 0.29.0. The application requirements pin the first three. The development requirements include those application pins and add the last two. This separation lets the runtime installation avoid test tools.

The owner reports a successful `pip check`, Pytest run, FastAPI server startup, `GET /api/health` response and Swagger UI visit. No test count or duration was supplied. The health response proves the API can respond at that moment. It does not assess database connectivity or the future business modules. Codex did not run the test or start the server during finalization.

## Secure environment configuration

**S1-03 is complete.** The project owner reported that `load_settings()` succeeded and Pytest finished with **16 passed, 1 warning in 1.14 seconds**. The Starlette HTTPX deprecation warning remains unresolved. See the [setup and verification record](README.md#secure-environment-configuration).

### How does the app get its settings?

An **environment variable** is a named value a process receives when it runs. Imagine the private file specifies port `55432`, but a test process sets `SUPPLYLENS_DB_PORT` to `6000`. The test gets port `6000` without editing the file. That priority rule also explains why changing a file might appear to have no effect.

- **Shared template.** `backend/.env.example` records the variable names and local defaults. The password is blank so everyone can use the same template safely.
- **Private configuration.** The owner created the missing directory and copied the template to `%LOCALAPPDATA%\SupplyLens\config\.env`, outside Git and OneDrive. Separating credentials lets each developer change a password without editing shared code. The file holds plain text and needs to stay private.
- **File selection.** `SUPPLYLENS_ENV_FILE` can select a different file. Windows uses the private default when no override is set. Other platforms can supply everything through the process environment.

### What does Pydantic Settings do?

Calling `load_settings()` builds a typed `Settings` object. The owner installed `pydantic-settings 2.16.4`, which brought in `python-dotenv 1.2.5` to parse dotenv files. The loader converts a port written as text into a Python integer and checks that it falls between 1 and 65535. It rejects blank database fields and accepts `development`, `test` or `production` as the application mode.

**SecretStr** masks the password during ordinary display. SupplyLens also omits the password from the settings object's representation and hides input values in formatted validation errors. Masking reduces accidental disclosure. The value still exists in memory, and masking does not encrypt the file. Keep the settings object out of logs and API responses.

### What did BUG-001 teach us?

The test module used `tmp_path: Path` in type annotations. Pytest supplies the temporary directory through the `tmp_path` fixture, but Python still needs to know what the name `Path` means when it evaluates the annotation. The import was missing in `backend/tests/test_config.py`. The owner fixed it by adding `from pathlib import Path`.

A syntax check can parse a valid annotation without resolving its names. During test collection, Pytest imports the module and Python can encounter an undefined name before a test body runs. The lesson is to check collection and execution with the project interpreter after changing annotations.

### Does successful validation mean PostgreSQL is connected?

A valid port can point to a stopped server. A non-empty password can still be incorrect. Each check answers a different question.

| Check | What it establishes |
|---|---|
| `pip check` | The installed packages satisfy their declared requirements. The owner saw `No broken requirements found.` A library may still warn that an interface is deprecated. |
| Configuration tests | Temporary files and dummy credentials exercise the validation rules without using the owner's private file. |
| `load_settings()` | The effective values satisfy the application's rules. This step opens no database connection. |
| `GET /api/health` | The API can respond to a request independently of the database. |
| New `GET /api/health/db` | The S1-04 code attempts a connection and runs `SELECT 1`. The owner reports that this route was verified after restarting the dedicated PostgreSQL instance. Codex has not repeated the check. |

## First PostgreSQL connection (S1-04)

**Implementation and verification status.** S1-04 is complete and verified by the owner. SQLAlchemy and Psycopg were installed, and the dependency compatibility check passed. Pytest reported `25 passed, 1 warning in 1.60 seconds`. The existing Starlette HTTPX deprecation warning remains. The owner observed `GET /api/health` return HTTP 200 and `GET /api/health/db` return HTTP 200 with the database connected after restarting PostgreSQL. Codex did not repeat these runtime checks or connect to the instance during documentation finalization.

### Which tool does what?

**SQLAlchemy** gives the backend an engine and a connection pool. The engine is the application's shared entry point to the database driver. This task uses SQLAlchemy Core to run a small SQL statement. ORM models, table mappings and migrations are later work.

**Psycopg 3** is the PostgreSQL driver used by SQLAlchemy. The `psycopg[binary]` requirement installs a suitable binary package for local development. The driver name `postgresql+psycopg` tells SQLAlchemy which database and driver to use.

A **database URL** holds the host, port, database, user and password. SupplyLens creates it from validated settings with `URL.create()`. This handles special characters in a password without hand-building a string. Treat the URL object as sensitive. Printing even a masked URL is unnecessary for normal operation.

### What happens on a database health request?

1. A client calls `GET /api/health/db`. FastAPI invokes the database probe.
2. The first probe calls `load_settings()`, builds the URL and creates a SQLAlchemy engine. Later probes reuse that engine.
3. The pool lends a connection. `pool_pre_ping` helps detect a stale reused connection.
4. The probe runs `SELECT 1`, a read-only SQL expression that does not require an application table. A successful result confirms basic reachability and query execution using the configured role at that moment.
5. The `with` block releases the connection back to the pool. At application shutdown, the engine disposes its pooled connections.
6. FastAPI returns HTTP 200 and `{"status":"ok","database":"connected"}` when the probe succeeds. An expected configuration or connection failure produces HTTP 503 and `{"status":"unavailable","database":"disconnected"}`. Raw exceptions and credentials do not appear in the response.

A **connection pool** reuses opened connections so each request need not open a fresh network session. The configured pool holds five regular connections and permits two temporary overflow connections. The pool wait and initial connect timeouts are both five seconds. SQL statements are not echoed, and bound parameter values are hidden from formatted SQLAlchemy errors.

**The stopped-instance lesson.** PostgreSQL became temporarily unavailable, and the database health endpoint returned HTTP 503. The owner restarted the dedicated instance, confirmed that `127.0.0.1:55432` accepted connections, and authenticated directly with `psql` to `supplylens_dev` as `supplylens_app`. The database health endpoint then returned HTTP 200 and reported a connected database. A running FastAPI server alone cannot establish database availability. The cause of recurring PostgreSQL shutdowns has not been independently established.

**API health and database health answer different questions.** `GET /api/health` proves the FastAPI process can respond. It works even when PostgreSQL is stopped or settings are missing. `GET /api/health/db` tries the configured database and reports whether this probe succeeds. A 503 means that dependency is unavailable to the route. It does not tell the browser whether the cause was a missing setting, a stopped server or rejected credentials.

### Interview and viva practice

1. **Why use `URL.create()`?** It keeps connection components separate and handles reserved characters in the password correctly.
2. **When does the engine connect?** Constructing the engine sets up the pool. The first `connect()` opens a database connection.
3. **Why reuse an engine?** It maintains one pool per application process and avoids building a new pool for every request.
4. **Why use `pool_pre_ping`?** It checks a reused connection and reduces failures caused by stale pooled connections.
5. **Why `SELECT 1`?** It checks that a simple read-only query can execute without requiring business tables.
6. **What does HTTP 503 mean here?** The database health dependency is unavailable. The response deliberately omits internal details.
7. **Does a passing API health test prove PostgreSQL works?** No. That route never loads database settings or opens a connection.
8. **How are connections returned?** The probe uses a `with` block, and shutdown disposes the shared engine.
9. **What did the owner verify?** Dependency installation and compatibility, Pytest (`25 passed, 1 warning in 1.60 seconds`), direct database authentication, API health HTTP 200, and database health changing from HTTP 503 during unavailability to HTTP 200 after recovery. The warning remains the existing Starlette HTTPX deprecation warning.
10. **What does a stopped PostgreSQL instance teach us?** Check the server state and the database route separately. The API route can still respond while a database dependency is unavailable. A restart can restore service without identifying why the instance stopped.

## ORM and migration foundation (S1-05)

**Current status.** S1-05 ORM and Alembic infrastructure is implemented and owner-verified. The owner reports that Alembic 1.20.1 installed, all automated tests passed, and `alembic history` and `alembic heads` completed without errors and displayed no revisions. The exact post-installation Pytest count and duration were not supplied. The earlier Codex run, before installation, was 29 passed, one skipped and one warning in 0.91 seconds. At the end of S1-05 no business models, tables or revisions existed.

An **ORM** maps a Python class to a relational table so services can work with objects while SQLAlchemy manages SQL and row conversion. S1-05 established the shared base. S1-06A adds four mapped classes. `DeclarativeBase` is SQLAlchemy's modern parent class for future models. Its `metadata` is a collection of table definitions and constraints. Empty metadata means this foundation alone cannot create a table. The naming convention gives future keys, checks and indexes predictable names, which helps Alembic compare and change them.

A **database session** is a short-lived unit of ORM work. A future request will receive one session from `get_session()`. The shared engine provides connections, while each session manages its own work. On failure, the dependency rolls back and closes the session. On success, a business service must deliberately `commit()` its related writes together. Closing without a commit abandons pending changes. A session should not be shared between unrelated requests.

**Alembic migrations** are reviewed, ordered files that describe schema changes. `alembic.ini` points to the scripts and contains no password. `env.py` links Alembic to `Base.metadata`. A future `revision --autogenerate` can draft a change after real models exist, but the developer must inspect it. `upgrade` applies an approved revision to the database. `downgrade` attempts to reverse one, but it may lose data or be impossible for some changes. The empty `versions/` directory has a `.gitkeep` file and no revision.

**Migration discovery and execution.** `alembic history` lists revision scripts, and `alembic heads` lists the latest revision on each branch. The owner ran both successfully and saw no revisions, which matches the empty `versions/` directory. These inspection commands do not connect to PostgreSQL or apply schema changes. Online migrations use the application's validated settings and a real database connection. Offline `--sql` mode emits PostgreSQL SQL without connecting. An online migration requires separate approval after the model review.

### S1-05 interview and viva practice

1. **What is the difference between an engine and a session?** The engine owns the database connection pool. A session groups one unit of ORM work and borrows connections as needed.
2. **Why use `DeclarativeBase`?** It gives future mapped classes one metadata collection and naming convention. No business table is defined by the base alone.
3. **Who commits a sale and its stock movement?** The business service must commit both related writes together. The session dependency closes or rolls back but does not choose when work is complete.
4. **When does rollback happen?** On a propagated failure, `get_session()` calls rollback before closing. Closing a successful but uncommitted session also abandons pending work.
5. **Why name constraints consistently?** Stable names make schema differences and migration operations easier to review and maintain.
6. **What does Alembic `upgrade` do?** It applies approved revision steps to the target database. A `downgrade` attempts the defined reverse steps and requires care with data.
7. **Why was Alembic discovery skipped in the first local run?** Alembic was absent then. The owner later installed version 1.20.1, reported all tests passing, and confirmed that `history` and `heads` found no revisions.
8. **Does an empty Alembic history prove database migration works?** No. It verifies script discovery and the absence of revision files. Online execution against PostgreSQL remains a separate check.

## Users, stores and login sessions (S1-06A)

A SQLAlchemy model describes how a Python object corresponds to a row. `Mapped` describes the Python value and `mapped_column` defines its database column. Importing the model package registers the definitions in `Base.metadata`. An approved migration is still needed to create the tables. See the [schema and constraints](README.md#account-and-store-schema).

**Who can work in which store?** Imagine a person who owns Store A and works as staff at Store B. Their one `User` has two `StoreMembership` records. Each membership carries its own role and active flag. The combination of user and store must be unique. Reactivating a membership can reuse that same record.

- A primary key identifies one row. PostgreSQL will assign a numeric identity by default.
- A foreign key links a membership to a valid user and store. Restrictive deletion protects these links. Deactivating an account retains the history.
- One user can have many memberships and many login sessions. One store can have many memberships. The membership rows make the user-to-store relationship many-to-many. `back_populates` keeps both directions of each ORM link consistent.
- A unique constraint prevents duplicates across rows. A check constraint validates a single row, such as accepting only `owner` or `staff` or requiring expiry after creation.

### Multi-tenancy and store isolation

SupplyLens will let several stores use one application. Each store is a tenant with its own business records. A user can have different permissions in each store because the role belongs to `StoreMembership`. `AuthSession` points to a user. A valid session alone grants no store permissions.

Imagine a staff member at Store B changes a request to refer to an order from Store A. The planned service must check the active user, store, membership and role for the requested action. It must also look up the order within the authorized store. Looking up an order by its ID alone could expose another store's data. The four mappings support these checks. Server-side authorization and store-scoped queries are future work.

### Why the constraints matter

- A column marked `NOT NULL` still accepts an empty string unless another rule rejects it. A name made of a tab and a newline could survive trimming ordinary spaces. The new PostgreSQL check requires a non-whitespace character. The space inside a name like Fresh Mart is fine.
- Email must already be lowercase with no whitespace at either end. This lets a unique constraint reject duplicate normalized addresses. Full email validation will come later.
- Allowed values limit the business type, operating mode and membership role. An owner at Store A can be staff at Store B. The unique pair prevents a second membership for that same person at Store A.
- A session must expire strictly after creation. Deactivating a membership or revoking a session preserves the record. Restricted foreign keys protect existing links from parent deletion.

**What is a login session?** `AuthSession` represents a revocable sign-in. The SQLAlchemy `Session` used for database work has a different purpose. Future login code should issue a high-entropy random token and store only its SHA-256 digest as 64 lowercase hexadecimal characters. The format check alone cannot prove a token was random. Check expiry and revocation for each login session. Passwords use the separate planned Argon2 scheme. Both hashes must stay out of logs and responses.

**What has been checked?** All 49 tests passed with one existing Starlette HTTPX warning. Metadata tests check the mapped columns, keys, relationships, indexes and defaults. Compilation tests check the SQL that SQLAlchemy would send. A separate test verifies that Alembic sees exactly the four mappings using a mocked context. None of these sends a row to PostgreSQL. Testing actual rejection of invalid rows requires a later approved database task. See the [S1-06A record](README.md#s1-06a).
