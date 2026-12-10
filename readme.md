# Bristol Regional Food Network – UFCFTR-30-3 Task 1

Distributed and Enterprise Software Development (2026-27), Task 1: Group Project and In-class Demonstration.

This repository holds the Task 1 work for the **Bristol Regional Food Network** digital marketplace case study. We chose **Use Case 1: Producer Product Listing and Inventory Management** and took it from stakeholder analysis (i\* SD/SR) through strategic and operational BPMN to executable Camunda 8 processes, with Python job workers, a product database and a mock external certification service.

```
i* SD/SR models → Strategic BPMN → Operational BPMN (F1, F2) → Camunda 8 processes + forms → Python workers + Product Database
```

---

## Contents

1. [Group](#group)
2. [Project management](#project-management)
3. [Major functionalities](#major-functionalities)
4. [Deliverables and where to find them](#deliverables-and-where-to-find-them)
5. [Architecture](#architecture)
6. [Repository structure](#repository-structure)
7. [Setup](#setup)
8. [Running F1: Listing and Verification](#running-f1-listing-and-verification)
9. [Running F2: Inventory and Seasonal Availability](#running-f2-inventory-and-seasonal-availability)
10. [Legal, ethical, social and professional issues](#legal-ethical-social-and-professional-issues)
11. [Task 2 integration readiness](#task-2-integration-readiness)
12. [Known limitations](#known-limitations)
13. [Use of generative AI](#use-of-generative-ai)
14. [Contribution Matrix](#contribution-matrix)

---

## Group

| Name | Student number | Role |
|---|---|---|
| Edward Main | 24009759 | Product Owner |
| Shivam Puri | 24004919 | SCRUM Master |
| Lonique Mayoua | 24027974 | BPMN Lead |
| Samuel St Clair | 24022864 | Technical Lead |
| Htet Oo Wai | 24037079 | Analysis Lead |

## Project management

- **Board:** Notion – [Distributed and Enterprise Software Development](https://app.notion.com/p/3f35b7c5c4d680dfbe02d2d8b5b0a5ce) (product backlog, sprint plans, Sprint 3 working pages, test plan, demo script)
- **Backlog export:** [`docs/Product-Backlog.md`](docs/Product-Backlog.md) (Notion is the working copy; the export is refreshed at each sprint review)
- **Version control:** this repository; each member commits under their own account
- **Stand-ups:** weekly, in the scheduled practical sessions

### Sprints

| Sprint | Dates | Focus | Weight |
|---|---|---|---|
| 1 | 12 Oct – 29 Oct 2026 | Strategic BPMN, business process analysis, functional scope, backlog | 20% |
| 2 | 29 Oct – 19 Nov 2026 (review 19 Nov) | i\* SD/SR models, operational BPMN, traceability, initial Camunda automation | 30% |
| 3 | 24 Nov – 10 Dec 2026 (review 10 Dec) | Full automation, integration, LESP evaluation, final demonstration | 50% |

**Final submission:** before 14:00, 10 December 2026.

## Major functionalities

Both functionalities come from Use Case 1 and were agreed with the module team. Full scope: [`docs/Functionalities.md`](docs/Functionalities.md).

### F1 – Listing and Verification

A producer submits a new product (name, category, description, price, quantity, selling unit, farm origin, seasonal dates, harvest / best-before / use-by / sale-end dates, allergens, organic claim). The process:

- validates the details automatically and sends any problems back to the producer to fix and resubmit
- for organic claims, calls an external certification service; an invalid certificate rejects the listing
- if the service is unavailable, catches the error, retries on a timer and after 3 attempts hands over to a Marketplace Admin for manual verification
- refuses a duplicate listing from the same producer
- saves the approved product to the Product Database and notifies the producer that it is live (or why it was rejected)

### F2 – Inventory and Seasonal Availability Management

A producer updates stock quantity, seasonal dates, an optional end-of-season discount and the last sale date. The process validates the update (ownership, no negative stock, date order, discount 1–99 %), works out the selling price and availability, saves it, and reports the outcome (saved / invalid / save failed, with a retry or cancel choice). A daily timer reviews every product and marks it unavailable when stock is 0, the season has not started, or the sale cut-off / use-by date has passed, applying an agreed discount after the season ends.

## Deliverables and where to find them

| Deliverable (assessment brief) | Location |
|---|---|
| i\* Strategic Dependency (SD) model | [`docs/I_Star-Diagrams.md`](docs/I_Star-Diagrams.md); piStar source [`docs/Assests/I_Star-SD-15.txt`](docs/Assests/I_Star-SD-15.txt) |
| i\* Strategic Rationale (SR) model | [`docs/I_Star-Diagrams.md`](docs/I_Star-Diagrams.md); piStar source [`docs/Assests/I_Star-SR-14.txt`](docs/Assests/I_Star-SR-14.txt) |
| Strategic BPMN model | [`Camunda/Strategic BPMN.bpmn`](Camunda/Strategic%20BPMN.bpmn) |
| Business process analysis | [`docs/Major-Business-Processes-and-Responsibilities.md`](docs/Major-Business-Processes-and-Responsibilities.md) |
| Traceability (requirements → strategic BPMN) | [`docs/Strategic-BPMN-Traceability.md`](docs/Strategic-BPMN-Traceability.md) |
| Operational BPMN + executable process – F1 | [`Camunda/F1 - Operational BPMN/`](Camunda/F1%20-%20Operational%20BPMN/) |
| Operational BPMN + executable process – F2 | [`Camunda/F2 - Operational BPMN/`](Camunda/F2%20-%20Operational%20BPMN/) |
| Camunda Forms | `.form` files in the two folders above |
| Service-task code (job workers) | [`F1-workers/`](F1-workers/), [`F2-workers/`](F2-workers/) |
| Product Database (schema, design, data access) | [`database/`](database/) |
| Mock external certification service | [`F1-workers/mock_certificate.py`](F1-workers/mock_certificate.py) |
| LESP evaluation | [`docs/LESP.md`](docs/LESP.md) |
| Product backlog and sprint plans | [`docs/Product-Backlog.md`](docs/Product-Backlog.md) |
| Signed Contribution Matrix | see [Contribution Matrix](#contribution-matrix) |

## Architecture

```
            ┌──────────────────────── Camunda 8 SaaS ────────────────────────┐
 Producer ─▶│ Tasklist (Camunda Forms)   Zeebe engine   Operate (monitoring) │◀─ Marketplace Admin
            └──────────────┬──────────────────────────────────────────────────┘
                           │ job activation (REST, OAuth client credentials)
              ┌────────────┴─────────────┐
              │ Python job workers       │  camunda-orchestration-sdk 9.x
              │  F1-workers/F1workers.py │──── HTTP POST /verify ───▶ Mock certification
              │  F2-workers/main.py      │                            service (Flask, :5001)
              └────────────┬─────────────┘
                           │ database/db.py (one function per job type, one transaction each)
                           ▼
                 Product Database (TiDB Cloud, MySQL-compatible, TLS)
                 producers · products · inventory_updates · audit_log
```

**Who does what**

| Done by | Examples |
|---|---|
| Users (Camunda user tasks + forms) | Producer submits / resubmits a listing; Admin manually verifies a certificate; Producer submits a stock update or chooses retry / cancel after a save failure |
| Process engine (no worker) | `Validate Product Info` FEEL script task, gateways, timer retry loop, error boundary event, daily timer start |
| Job workers (service tasks) | Certificate verification, duplicate check, saving and publishing, notifications, F2 validation / pricing / saving / daily review |
| External service | Mock organic certification service |

**F1 job types**

| BPMN element | Job type | Worker function | Database |
|---|---|---|---|
| Request organic certificate Verification | `organicRequest` | `organic_request` → mock service | – |
| Approve product listing | `approveListing` | `db.approve_listing` | reads `products` |
| Save product data and publish | `DB-SaveListing` | `db.db_save_listing` | inserts `products`, `audit_log` |
| send certificate rejection | `SendProductRejection` | `db.record_listing_outcome` | `audit_log` |
| Notify Producer, Product Live | `SendProductAccept` | `db.record_listing_outcome` | `audit_log` |

**F2 job types** (business logic in `database/db.py`)

`validate-inventory-update`, `determine-product-availability`, `save-inventory-and-availability`, `send-inventory-validation-feedback`, `send-inventory-save-failure`, `send-inventory-update-confirmation`, `load-products-for-review`, `recalculate-seasonal-availability`, `mark-product-unavailable`, `set-normal-price-and-availability`, `apply-agreed-discounted-price`, `save-seasonal-availability`.

**Error handling**

- Verification service unreachable, timing out or returning 5xx → BPMN error `SERVICE_UNAVAILABLE`, caught by the boundary event (retry, then admin).
- Any other worker failure (e.g. database down) → the job fails, Camunda retries it, then raises an **incident** in Operate that can be retried once fixed.
- Every database write runs in a transaction, so a failure leaves no partial rows. LESP rules are enforced twice: by CHECK constraints in `schema.sql` and in `db.py` (TiDB may ignore CHECK constraints).

Design details: [`database/DB_DESIGN.md`](database/DB_DESIGN.md).

## Repository structure

```
.
├── README.md
├── requirements.txt            Python dependencies for both worker projects
├── .env.example                Template for the single .env used by F1 and F2 (copy to .env)
├── Camunda/
│   ├── Strategic BPMN.bpmn
│   ├── F1 - Operational BPMN/  F1 BPMN + Product Submission and Manual Verification forms
│   └── F2 - Operational BPMN/  F2 BPMN + Inventory Update and Save Failure Action forms
├── F1-workers/
│   ├── F1workers.py            F1 job workers (also starts the mock service)
│   ├── mock_certificate.py     Mock organic certification service (Flask)
│   └── README.md               How to run all 9 F1 scenarios, with test data
├── F2-workers/
│   ├── main.py                 Starts the F2 job workers
│   ├── workers.py              F2 worker registration
│   ├── config.py               Validates the .env settings
│   ├── test_connection.py      Checks the Camunda connection
│   ├── test_process.py         Starts an F2 instance for integration testing
│   └── README.md
├── database/
│   ├── schema.sql              Creates the food_network database
│   ├── db.py                   Data access + business rules, one function per job type
│   └── DB_DESIGN.md
└── docs/                       Analysis, i* models, traceability, LESP, backlog, Contribution Matrix
```

## Setup

### Prerequisites

- **Python 3.10+**
- A **Camunda 8 SaaS** cluster (8.9 or 8.10) with an API client that has Zeebe / Orchestration scope
- A **TiDB Cloud** (or other MySQL-compatible) database
- Camunda Web Modeler access to deploy the BPMN files and forms

### 1. Install

```bash
# Mac / Linux
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt

# Windows (PowerShell)
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Check the SDK version: `pip show camunda-orchestration-sdk` must report **9.x**. Version 10 does not work with Camunda 8.9.

### 2. Configure `.env`

Copy `.env.example` to `.env` in the repository root and fill in:

| Variable | Value |
|---|---|
| `CAMUNDA_CLIENT_ID`, `CAMUNDA_CLIENT_SECRET` | From Camunda Console → cluster → API → Create client |
| `CAMUNDA_REST_ADDRESS` | `https://<region>.api.camunda.io/<cluster-id>` (not the `zeebe.camunda.io` form) |
| `CAMUNDA_AUTH_STRATEGY`, `CAMUNDA_OAUTH_URL`, `CAMUNDA_TOKEN_AUDIENCE` | Leave as in the template (required by F2 `config.py`) |
| `TIDB_HOST`, `TIDB_PORT`, `TIDB_USER`, `TIDB_PASSWORD`, `TIDB_DB_NAME` | Database connection (`TIDB_DB_NAME=food_network`) |
| `CA_PATH` | Optional CA bundle; blank uses `certifi` |
| `MOCK_SERVICE` | `true` to start the mock certification service with the F1 workers; `false` to simulate an outage |
| `ORGANIC_VERIFY_URL` | `http://localhost:5001/verify` |

`.env` is git-ignored and must never be committed.

### 3. Create the database

Run [`database/schema.sql`](database/schema.sql) in the TiDB SQL editor. It **drops and recreates** `food_network`, creates the four tables and adds a demo producer (`producer_id = 1`). Optionally run `SET GLOBAL tidb_enable_check_constraint = ON;` first so TiDB enforces the CHECK constraints.

Test the connection:

```bash
python database/db.py      # prints the server version and the table list
```

### 4. Deploy the processes

In Camunda Web Modeler, deploy each operational BPMN file **together with its forms** (user tasks reference forms by id: `ProductListing`, `manual-certificate-verification`, `Form_0kujifq`, `Form_1suxsm8`).

## Running F1: Listing and Verification

```bash
python F1-workers/F1workers.py
```

Expected output:

```
INFO Mock verification service running on http://localhost:5001
INFO Workers ready: organicRequest, approveListing, DB-SaveListing, SendProductRejection, SendProductAccept
```

Then start an instance of **F1 – Listing and Verification** in Camunda, complete **submit product information** in Tasklist and follow it in Operate.

[`F1-workers/README.md`](F1-workers/README.md) has input JSON, expected paths, worker log lines and SQL checks for every scenario:

| # | Scenario | Ends at |
|---|---|---|
| 1 | Non-organic product | Product live |
| 2 | Seasonal product | Product live |
| 3 | Invalid details, corrected by the producer | Product live |
| 4 | Organic, certificate valid (`ORG-GB-1001`) | Product live |
| 5 | Organic, certificate invalid (`ORG-GB-2001` / `3001` / `9999`) | Product rejected |
| 6 | Service down (`MOCK_SERVICE=false`), admin approves | Product live |
| 7 | Service down, admin rejects | Product rejected |
| 8 | Duplicate listing | Product rejected |
| 9 | Database unavailable | Incident, then continues after retry |

## Running F2: Inventory and Seasonal Availability

```bash
python F2-workers/config.py           # validate .env
python F2-workers/test_connection.py  # check the Camunda connection
python F2-workers/main.py             # start the F2 workers
```

`test_process.py` starts an F2 instance at the daily review step. Only run it during coordinated testing, because the review updates shared product records.

F2 uses products created by F1, so run at least one F1 scenario first and use the returned `productId`.

## Legal, ethical, social and professional issues

The full evaluation is in [`docs/LESP.md`](docs/LESP.md). Each issue is linked to an i\* SR element, the BPMN step that handles it and the implementation evidence, for example:

- **Allergen and date information (legal):** listings cannot be saved without allergen confirmation and a best-before or use-by date; food past its sale cut-off or use-by date is taken off sale.
- **Organic claims (legal):** a product can only be stored as organic once the certificate is verified by the service or an admin.
- **Producer control of prices (ethical):** discounts apply only if the producer agreed, between 1 and 99 %, always from the normal price.
- **Non-technical producers (social):** plain-language validation feedback rather than technical errors.
- **Reliability and traceability (professional):** retry and manual fallback when the external service is down; an audit log of every change; idempotent updates; no secrets in the repository; least-privilege database user.

## Task 2 integration readiness

- **Reusable processes:** F1 and F2 are standalone executable processes that the Task 2 product can start through the Camunda API or messages (`inventory_update_submitted` / `inventory_update_result`, correlated on `updateRequestId`).
- **Shared data layer:** all business data and rules live in `database/db.py` and `schema.sql`, separate from the workers, so a Task 2 web front end or API can call the same functions.
- **Planned extensions:** `orders`, `order_items` and `settlements` tables linked to `products` and `producers`; customer orders will decrement `products.quantity` and reuse `calculate_price_and_availability`; a real producer login will replace the default `producerId = 1`.
- **External service boundary:** the certification service is called only through `call_verification_service`, so the mock can be replaced by a real provider by changing `ORGANIC_VERIFY_URL`.

## Known limitations

- `producerId` defaults to 1 until producer authentication is added in Task 2.
- The organic certification service is simulated (`mock_certificate.py`).
- Producer notifications are recorded in `audit_log`, not sent by email.
- There is no time limit yet on listings waiting for admin verification.
- Product description, farm origin, selling unit, harvest date and the allergen lists are collected in the form but not yet stored in the database.

## Use of generative AI

We used generative AI as a coding aid to:

- explain error messages and help debug the job workers, database code and Camunda connection
- suggest approaches for the worker structure, database design and error handling, which we then adapted and tested ourselves
- help with configuration and setup (Camunda SDK, `.env`, TiDB connection)
- help review and tidy documentation

Each member can explain the code they worked on.

## Contribution Matrix

The signed Contribution Matrix is at [`docs/Contribution-Matrix.pdf`](docs/Contribution-Matrix.pdf). It was agreed by all five members and is supported by the commit history, the Notion board and the sprint reviews.
