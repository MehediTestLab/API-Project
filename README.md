# REST API Testing Project (Pytest & Playwright + Crawl4AI)

An automated REST API testing suite covering two public practice APIs — **Restful-Booker** and **JSONPlaceholder** — using **Crawl4AI** for API documentation discovery and supporting **two independent testing frameworks** (**Python Pytest + Requests** and **Node.js Playwright Test Runner**) with offline-ready **Graphical HTML Reports**.

> **Working Preference Note:** Both `pytest` (`tests/pytest_tests/`) and `Playwright` (`tests/playwright_tests/`) are maintained in this workspace so future test cases can be added to whichever framework you prefer (or both). All tests are executed manually on demand — no automated cron or scheduled background tasks are configured.

---

## Target APIs

1. **Restful-Booker:** [https://restful-booker.herokuapp.com/](https://restful-booker.herokuapp.com/)
   - API Docs: [https://restful-booker.herokuapp.com/apidoc/index.html](https://restful-booker.herokuapp.com/apidoc/index.html)
2. **JSONPlaceholder:** [https://jsonplaceholder.typicode.com/](https://jsonplaceholder.typicode.com/)

---

## Tools & Technologies (100% Free & Open-Source)

| Tool | Purpose |
| :--- | :--- |
| **Crawl4AI** (`crawl4ai`) | Crawls live API documentation (including JavaScript-rendered apidoc pages) into clean Markdown for endpoint analysis (`scripts/crawl_api_docs.py`). |
| **Pytest + Requests** (Python) | Option A test runner — executes REST API tests with clean Python assertions and auto-generates a graphical HTML dashboard via `conftest.py` + `Jinja2`. |
| **Playwright Test Runner** (`@playwright/test`, Node.js) | Option B test runner — executes the same REST API tests via Playwright's `APIRequestContext` (`request` fixture), producing both Playwright's built-in interactive HTML report and a custom graphical chart dashboard. |
| **Graphical HTML Reporters** | Offline-ready HTML dashboards featuring Pass/Fail Donut Charts, Response Time Bar Charts, Per-API breakdown cards, interactive filters, and expandable Request/Response/Assertion details. |

---

## Project Structure

```text
API Test/
├── clients/                               # API Client Layer (Service Object Model)
│   ├── __init__.py
│   ├── restful_booker_client.py           # Python Requests Session client for Restful-Booker
│   ├── jsonplaceholder_client.py          # Python Requests Session client for JSONPlaceholder
│   ├── restfulBookerClient.js             # Node.js Playwright API client for Restful-Booker
│   └── jsonPlaceholderClient.js           # Node.js Playwright API client for JSONPlaceholder
├── scripts/
│   ├── crawl_api_docs.py                  # Crawl4AI script to crawl API documentation locally
│   └── generate_suite_reports.py          # Generates Master Hub (reports/index.html) + Suite 01-02 reports
├── tests/
│   ├── pytest_tests/                      # Python Pytest + API Client Layer test suite
│   │   ├── conftest.py                    # Client fixtures, telemetry capture & HTML report hook
│   │   ├── report_generator.py            # Offline Executive Dark Graphical HTML builder
│   │   ├── test_restful_booker.py         # TC-01, TC-02, TC-05 (Negative) & TC-07 (Auth CRUD)
│   │   └── test_jsonplaceholder.py        # TC-03, TC-04, TC-06 (Negative) & TC-08 (PATCH)
│   └── playwright_tests/                  # Node.js Playwright + API Client Layer test suite
│       ├── graphical-reporter.js          # Custom Executive Dark Graphical HTML Reporter
│       ├── restful-booker.spec.js         # TC-01, TC-02, TC-05 (Negative) & TC-07 (Auth CRUD)
│       └── jsonplaceholder.spec.js        # TC-03, TC-04, TC-06 (Negative) & TC-08 (PATCH)
├── reports/
│   ├── index.html                         # Master API QA Portfolio Hub (Suites 01-02 · S01-TC01..S02-TC04)
│   ├── suite01_restful_booker_report.html # Suite 01: Restful-Booker Parity (S01-TC01..04)
│   ├── suite02_jsonplaceholder_report.html  # Suite 02: JSONPlaceholder Parity (S02-TC01..04)
│   ├── pytest-report/
│   │   ├── api_test_report.html           # Pytest Graphical HTML Report (open directly in browser)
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

## Suite-Scoped Test Matrix (2 Suites · 8 Unique Test Cases · Cross-Framework Parity)

Open **`reports/index.html`** for the Master Portfolio Hub linking both zero-duplication API Suites (`S01-TC01`–`S01-TC04` for Restful-Booker and `S02-TC01`–`S02-TC04` for JSONPlaceholder), each verifying Pytest (Python) and Playwright (Node.js) side-by-side. Regenerate anytime via `python scripts/generate_suite_reports.py`.

## Test Cases (8 Total — 4 per Website: 6 Positive/CRUD + 2 Negative)

| ID | Website | Type | Method & Endpoint | What It Checks | Why It Matters |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Restful-Booker | Positive | `GET /booking` | HTTP `200 OK`, `application/json` header, non-empty array, every element has a positive integer `bookingid`. | Confirms service availability and core listing contract. |
| **TC-02** | Restful-Booker | Positive | `POST /booking` → `GET /booking/:id` | Creates a new booking (`200 OK`), verifies returned `bookingid` & payload, then fetches `/booking/{id}` to verify persistence. | Validates end-to-end CRUD write + read data integrity. |
| **TC-03** | JSONPlaceholder | Positive | `GET /posts/1` | HTTP `200 OK`, JSON header, `id == 1`, `userId == 1`, non-empty `title` and `body` strings. | Verifies single-resource schema and contract stability. |
| **TC-04** | JSONPlaceholder | Positive | `POST /posts` | HTTP `201 Created`, echoes submitted `title`, `body`, `userId`, and assigns a new numeric `id` (`> 100`). | Confirms REST-compliant resource creation status and payload handling. |
| **TC-05** | Restful-Booker | **Negative** | `DELETE /booking/1` (No Auth) | Rejects unauthenticated deletion with HTTP `403 Forbidden` and `"Forbidden"` response body. | Confirms access-control enforcement on destructive endpoints. |
| **TC-06** | JSONPlaceholder | **Negative** | `GET /posts/99999` | Returns HTTP `404 Not Found`, JSON header, and empty object `{}` for non-existent post ID. | Verifies proper REST error handling for missing resources. |
| **TC-07** | Restful-Booker | **Auth CRUD** | `POST /auth` → `POST` → `PUT` → `DELETE` → `GET 404` | Obtains live auth token, creates booking, updates via Cookie-authenticated `PUT`, deletes via `DELETE` (`201`), and confirms `404` on subsequent `GET`. | Validates stateful token chaining, update integrity, and permanent cleanup across the full REST lifecycle. |
| **TC-08** | JSONPlaceholder | **Contract** | `PATCH /posts/1` | Updates only `title` via `PATCH` (`200 OK`), verifies exact 4-key schema contract and untouched `id`, `userId`, and `body` data types. | Ensures partial updates never corrupt untouched attributes or downstream JSON schemas. |

---

## Installation Instructions

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** (tested on Node.js v26)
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

### Run Pytest Suite (Python)
```powershell
.\.venv\Scripts\pytest.exe
```
*(or `npm run test:pytest`)*

### Run Playwright Suite (Node.js)
```powershell
npx playwright test
```
*(or `npm run test:playwright`)*

### Re-crawl API Documentation with Crawl4AI (Optional)
```powershell
.\.venv\Scripts\python.exe scripts\crawl_api_docs.py
```

---

## How to View the Graphical HTML Reports Locally

Double-click any of the generated HTML report files to open them directly in Chrome, Edge, or Firefox (no local web server required for the graphical dashboards):

1. **Pytest Graphical HTML Report (with Charts):**
   `reports/pytest-report/api_test_report.html`
2. **Playwright Graphical HTML Report (with Charts):**
   `reports/playwright-graphical-report/api_test_report.html`
3. **Playwright Official Interactive HTML Report:**
   `reports/playwright-report/index.html` (or run `npx playwright show-report reports/playwright-report`)

---

## Attribution & Credits

This project tests publicly available practice APIs and uses free, open-source tooling:

- **Restful-Booker** — Created by Mark Winteringham ([mwinteringham/restful-booker](https://github.com/mwinteringham/restful-booker), GPL-3.0). Used strictly as a public API testing playground.
- **JSONPlaceholder** — Created and maintained by typicode ([typicode/jsonplaceholder](https://github.com/typicode/jsonplaceholder), MIT). Used as a free fake REST API for testing.
- **Crawl4AI** — Open-source web crawler ([unclecode/crawl4ai](https://github.com/unclecode/crawl4ai), Apache-2.0).
- **Pytest** (MIT), **Requests** (Apache-2.0), **Jinja2** (BSD-3-Clause), and **Playwright** ([microsoft/playwright](https://github.com/microsoft/playwright), Apache-2.0).

