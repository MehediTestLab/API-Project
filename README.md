# REST API Testing Project (Pytest & Playwright + Crawl4AI)

An automated REST API testing suite covering three public practice APIs — **Restful-Booker**, **JSONPlaceholder**, and **DummyJSON** — using **Crawl4AI** for API documentation discovery and supporting **two independent testing frameworks** (**Python Pytest + Requests** and **Node.js Playwright Test Runner**) with offline-ready **Executive Dark Graphical HTML Reports**.

> **Working Preference Note:** Both `pytest` (`tests/pytest_tests/`) and `Playwright` (`tests/playwright_tests/`) are maintained in this workspace with 100% cross-framework parity across all 20 unique API scenarios (40 total executions). All tests are executed manually on demand — no automated cron or scheduled background tasks are configured.

---

## Target APIs

1. **Restful-Booker (Suite 01):** [https://restful-booker.herokuapp.com/](https://restful-booker.herokuapp.com/)
   - API Docs: [https://restful-booker.herokuapp.com/apidoc/index.html](https://restful-booker.herokuapp.com/apidoc/index.html)
2. **JSONPlaceholder (Suite 02):** [https://jsonplaceholder.typicode.com/](https://jsonplaceholder.typicode.com/)
3. **DummyJSON (Suite 03):** [https://dummyjson.com/](https://dummyjson.com/)
   - API Docs: [https://dummyjson.com/docs/auth](https://dummyjson.com/docs/auth) & [https://dummyjson.com/docs/products](https://dummyjson.com/docs/products)

---

## Tools & Technologies (100% Free & Open-Source)

| Tool | Purpose |
| :--- | :--- |
| **Crawl4AI** (`crawl4ai`) | Crawls live API documentation (including JavaScript-rendered apidoc pages) into clean Markdown for endpoint analysis (`scripts/crawl_api_docs.py`). |
| **Pytest + Requests** (Python) | Option A test runner — executes REST API tests via Service Object Model clients (`clients/`) with clean Python assertions and auto-generates an Executive Dark HTML dashboard via `conftest.py` + `Jinja2`. |
| **Playwright Test Runner** (`@playwright/test`, Node.js) | Option B test runner — executes the same 20 REST API tests via Playwright's `APIRequestContext` (`request` fixture), producing both Playwright's built-in interactive HTML report and a custom graphical chart dashboard. |
| **Executive Dark Suite Reports & Master Hub** | Offline-ready HTML dashboards (`reports/index.html` + `suite01..03`) featuring Pass/Fail Donut Charts, Response Time Bar Charts, Apache ECharts cross-framework comparisons, interactive filters, and sanitized evidence blocks. |

---

## Project Structure

```text
API Test/
├── clients/                               # API Client Layer (Service Object Model)
│   ├── __init__.py
│   ├── restful_booker_client.py           # Python Requests Session client for Restful-Booker
│   ├── jsonplaceholder_client.py          # Python Requests Session client for JSONPlaceholder
│   ├── dummyjson_client.py                # Python Requests stateless JWT client for DummyJSON
│   ├── restfulBookerClient.js             # Node.js Playwright API client for Restful-Booker
│   ├── jsonPlaceholderClient.js           # Node.js Playwright API client for JSONPlaceholder
│   └── dummyJsonClient.js                 # Node.js Playwright JWT API client for DummyJSON
├── scripts/
│   ├── crawl_api_docs.py                  # Crawl4AI script to crawl API documentation locally
│   └── generate_suite_reports.py          # Generates Master Hub (reports/index.html) + Suite 01-03 reports
├── tests/
│   ├── pytest_tests/                      # Python Pytest + API Client Layer test suite (20 TCs)
│   │   ├── conftest.py                    # Client fixtures, telemetry capture & HTML report hook
│   │   ├── report_generator.py            # Offline Executive Dark Graphical HTML builder
│   │   ├── test_restful_booker.py         # Suite 01: TC-01, TC-02, TC-05, TC-07, TC-09..TC-12
│   │   ├── test_jsonplaceholder.py        # Suite 02: TC-03, TC-04, TC-06, TC-08, TC-13, TC-14
│   │   └── test_dummyjson.py              # Suite 03: TC-15..TC-20 (JWT Auth, Pagination, Search, 404 Matrix)
│   └── playwright_tests/                  # Node.js Playwright + API Client Layer test suite (20 TCs)
│       ├── graphical-reporter.js          # Custom Executive Dark Graphical HTML Reporter
│       ├── restful-booker.spec.js         # Suite 01: TC-01, TC-02, TC-05, TC-07, TC-09..TC-12
│       ├── jsonplaceholder.spec.js        # Suite 02: TC-03, TC-04, TC-06, TC-08, TC-13, TC-14
│       └── dummyjson.spec.js              # Suite 03: TC-15..TC-20 (JWT Auth, Pagination, Search, 404 Matrix)
├── reports/
│   ├── index.html                         # Master API QA Portfolio Hub (Suites 01-03 · S01-TC01..S03-TC06)
│   ├── suite01_restful_booker_report.html # Suite 01: Restful-Booker Parity (S01-TC01..08)
│   ├── suite02_jsonplaceholder_report.html  # Suite 02: JSONPlaceholder Parity (S02-TC01..06)
│   ├── suite03_dummyjson_report.html      # Suite 03: DummyJSON Parity (S03-TC01..06)
│   ├── pytest-report/
│   │   ├── api_test_report.html           # Pytest Graphical HTML Report
│   │   └── results.json                   # Structured JSON test output
│   ├── playwright-report/
│   │   └── index.html                     # Official Playwright Interactive HTML Report
│   └── playwright-graphical-report/
│       ├── api_test_report.html           # Playwright Graphical HTML Report (with charts)
│       └── results.json                   # Structured JSON test output
├── playwright.config.js                   # Playwright configuration
├── package.json                           # Node.js scripts & devDependencies
├── pytest.ini                             # Pytest configuration
├── requirements.txt                       # Python dependencies
├── .gitignore
└── README.md
```

---

## Suite-Scoped Test Matrix (3 Suites · 20 Unique Test Cases · 40 Cross-Framework Runs)

Open **`reports/index.html`** for the Master Portfolio Hub linking all three zero-duplication API Suites (`S01-TC01`–`S01-TC08`, `S02-TC01`–`S02-TC06`, and `S03-TC01`–`S03-TC06`), each verifying Pytest (Python) and Playwright (Node.js) side-by-side. Regenerate anytime via `.\.venv\Scripts\python.exe scripts\generate_suite_reports.py`.

### Suite 01 — Restful-Booker (8 Unique Test Cases)

| Suite ID | Raw ID | Type | Method & Endpoint | What It Checks |
| :--- | :--- | :--- | :--- | :--- |
| **S01-TC01** | TC-01 | Positive | `GET /booking` | HTTP `200 OK`, JSON header, non-empty list, positive integer `bookingid` on every item. |
| **S01-TC02** | TC-02 | Positive | `POST /booking` → `GET /booking/:id` | Creates booking (`200 OK`), verifies echoed payload, and confirms persistence via `GET`. |
| **S01-TC03** | TC-05 | **Negative** | `DELETE /booking/1` (No Auth) | Rejects unauthenticated deletion with HTTP `403 Forbidden`. |
| **S01-TC04** | TC-07 | **Auth CRUD** | `POST /auth` → `POST` → `PUT` → `DELETE` → `GET 404` | Full cookie-authenticated CRUD chain and permanent deletion confirmation. |
| **S01-TC05** | TC-09 | Positive / SLA | `GET /ping` | Liveness health check returns `201 Created` (`"Created"`) within `< 3000 ms` SLA. |
| **S01-TC06** | TC-10 | **Negative** | `POST /auth` (Invalid Creds) | Rejects invalid login with `"Bad credentials"` and refuses token issuance. |
| **S01-TC07** | TC-11 | Positive / CRUD | `GET /booking?firstname&lastname` → `PATCH` → `DELETE` | Verifies query parameter filtering, partial `PATCH` preservation of untouched fields, and cleanup. |
| **S01-TC08** | TC-12 | **Negative / Matrix** | `GET /booking/{0,-1,abc,9999999}` | Data-driven boundary matrix confirming consistent `404 Not Found` and per-request SLA. |

### Suite 02 — JSONPlaceholder (6 Unique Test Cases)

| Suite ID | Raw ID | Type | Method & Endpoint | What It Checks |
| :--- | :--- | :--- | :--- | :--- |
| **S02-TC01** | TC-03 | Positive | `GET /posts/1` | HTTP `200 OK`, JSON header, `id == 1`, `userId == 1`, non-empty `title` and `body`. |
| **S02-TC02** | TC-04 | Positive | `POST /posts` | HTTP `201 Created`, echoes submitted payload, assigns numeric `id > 100`. |
| **S02-TC03** | TC-06 | **Negative** | `GET /posts/99999` | HTTP `404 Not Found`, JSON header, and empty object `{}`. |
| **S02-TC04** | TC-08 | Contract | `PATCH /posts/1` | Partial update (`200 OK`), exact 4-key schema contract, and preserved untouched attributes. |
| **S02-TC05** | TC-13 | Positive / Relational | `GET /posts/1/comments` & `/comments?postId=1` | Route parity across nested & query filters, 5-key comment schema, `postId == 1`, valid emails, and SLA. |
| **S02-TC06** | TC-14 | **Negative / Matrix** | `GET /posts/{0,-1,abc,9999999}` | Data-driven boundary matrix confirming consistent `404 Not Found` + `{}` and per-request SLA. |

### Suite 03 — DummyJSON (6 Unique Test Cases)

| Suite ID | Raw ID | Type | Method & Endpoint | What It Checks |
| :--- | :--- | :--- | :--- | :--- |
| **S03-TC01** | TC-15 | **JWT Auth** | `POST /auth/login` → `GET /auth/me` | Dynamic sandbox login, 3-segment JWT `accessToken` validation, Bearer header profile verification, and SLA. |
| **S03-TC02** | TC-16 | **Negative** | `POST /auth/login` (Wrong Password) | Rejects invalid credentials with `400 Bad Request`, `"Invalid credentials"`, and zero tokens issued. |
| **S03-TC03** | TC-17 | **Negative** | `GET /auth/me` (No Bearer Header) | Rejects unauthenticated profile access with `401 Unauthorized` and no user data exposure. |
| **S03-TC04** | TC-18 | Positive / SLA | `GET /products?limit=5&skip=5&sortBy=price&order=asc` | Pagination metadata, ascending price sort verification, 6-field product schema, and SLA. |
| **S03-TC05** | TC-19 | Positive / Search | `GET /products/search?q=phone` | Full-text search matches, `total >= returned`, positive numeric IDs/prices, and SLA. |
| **S03-TC06** | TC-20 | **Negative / Matrix** | `GET /products/{0,-1,abc,99999}` | Data-driven boundary matrix confirming consistent `404 Not Found` error messages and SLA. |

---

## Installation Instructions

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- **Git**

### 1. Python Setup (Crawl4AI + Pytest)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\crawl4ai-setup.exe
```

### 2. Node.js Setup (Playwright Test Runner)
```powershell
npm install
```
*(No browser binary download is required for Playwright API testing.)*

---

## How to Run Tests Manually

### Run Pytest Suite (Python — 20 TCs)
```powershell
.\.venv\Scripts\pytest.exe
```
*(or `npm run test:pytest`)*

### Run Playwright Suite (Node.js — 20 TCs)
```powershell
npx playwright test
```
*(or `npm run test:playwright`)*

### Regenerate Suite-Scoped Parity Reports & Master Hub
```powershell
.\.venv\Scripts\python.exe scripts\generate_suite_reports.py
```

### Re-crawl API Documentation with Crawl4AI (Optional)
```powershell
.\.venv\Scripts\python.exe scripts\crawl_api_docs.py
```

---

## How to View the Graphical HTML Reports Locally

Double-click any of the generated HTML report files to open them directly in Chrome, Edge, or Firefox:

1. **Master API QA Portfolio Hub (Suites 01–03):** `reports/index.html`
2. **Suite 01 (Restful-Booker Parity):** `reports/suite01_restful_booker_report.html`
3. **Suite 02 (JSONPlaceholder Parity):** `reports/suite02_jsonplaceholder_report.html`
4. **Suite 03 (DummyJSON Parity):** `reports/suite03_dummyjson_report.html`
5. **Pytest Graphical HTML Report:** `reports/pytest-report/api_test_report.html`
6. **Playwright Graphical HTML Report:** `reports/playwright-graphical-report/api_test_report.html`
7. **Playwright Official Interactive Report:** `reports/playwright-report/index.html`

---

## Attribution & Credits

This project tests publicly available practice APIs and uses free, open-source tooling:

- **Restful-Booker** — Created by Mark Winteringham ([mwinteringham/restful-booker](https://github.com/mwinteringham/restful-booker), GPL-3.0). Used strictly as a public API testing playground.
- **JSONPlaceholder** — Created and maintained by typicode ([typicode/jsonplaceholder](https://github.com/typicode/jsonplaceholder), MIT). Used as a free fake REST API for testing.
- **DummyJSON** — Open-source fake REST API ([Ovi/DummyJSON](https://github.com/Ovi/DummyJSON), MIT). Used for JWT Bearer authentication, pagination, sorting, and search testing.
- **Crawl4AI** — Open-source web crawler ([unclecode/crawl4ai](https://github.com/unclecode/crawl4ai), Apache-2.0).
- **Pytest** (MIT), **Requests** (Apache-2.0), **Jinja2** (BSD-3-Clause), and **Playwright** ([microsoft/playwright](https://github.com/microsoft/playwright), Apache-2.0).
