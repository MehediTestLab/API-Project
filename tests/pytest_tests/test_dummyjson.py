"""DummyJSON API Test Cases (Pytest + API Client Layer).

Target API: https://dummyjson.com/
Covers JWT Bearer Auth, Negative Auth (400 & 401), Pagination & Sorting, Search, and Boundary 404 Matrix.
"""

from __future__ import annotations

import time
from clients.dummyjson_client import DummyJsonClient


def _record_assertion(entry: dict, label: str, condition: bool) -> None:
    entry["assertions"].append({"label": label, "passed": bool(condition)})
    assert condition, f"Assertion failed: {label}"


def test_tc15_jwt_bearer_auth_login_and_me(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-15: Authenticate via POST /auth/login and access protected GET /auth/me using JWT Bearer token."""
    sla_ms = 3000.0
    endpoint = f"{dummyjson_client.base_url}/auth/login -> GET /auth/me"

    report_entry.update(
        {
            "test_id": "TC-15",
            "name": "JWT Bearer Token Authentication & Protected Profile (POST /auth/login -> GET /auth/me)",
            "short_name": "JWT Bearer Auth Flow",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "POST",
            "endpoint": endpoint,
            "expected_status": "Login 200 (JWT) | /auth/me 200",
            "description": (
                "Fetches a public sandbox user dynamically, authenticates via POST /auth/login, validates the "
                "3-segment JWT accessToken structure, and sends Authorization: Bearer <token> to GET /auth/me "
                "to confirm identity resolution."
            ),
            "why_important": (
                "Validates modern stateless JWT Bearer authentication end-to-end, confirming token issuance "
                "and protected route authorization without storing hardcoded secrets."
            ),
            "request_payload": {
                "auth_flow": "Dynamic sandbox user -> POST /auth/login -> GET /auth/me (Bearer JWT)",
                "credentials": "***fetched dynamically from public sandbox***",
            },
        }
    )

    start = time.perf_counter()
    users_resp = dummyjson_client.get_users(limit=1)
    sample_user = users_resp.json()["users"][0]

    login_resp = dummyjson_client.login(sample_user["username"], sample_user["password"])
    login_data = login_resp.json() if login_resp.status_code == 200 else {}
    access_token = login_data.get("accessToken")

    me_resp = None
    me_data = None
    if access_token:
        me_resp = dummyjson_client.get_auth_me(access_token=access_token)
        if me_resp.status_code == 200:
            me_data = me_resp.json()

    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    jwt_segments = len(access_token.split(".")) if isinstance(access_token, str) else 0

    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = (
        f"Login: {login_resp.status_code} | /auth/me: {me_resp.status_code if me_resp else 'N/A'}"
    )
    report_entry["response_preview"] = {
        "client_layer": "DummyJsonClient",
        "authenticated_user_id": me_data.get("id") if isinstance(me_data, dict) else None,
        "authenticated_username": me_data.get("username") if isinstance(me_data, dict) else None,
        "jwt_segment_count": jwt_segments,
        "access_token_masked": f"{access_token[:10]}...***redacted***" if isinstance(access_token, str) else None,
        "refresh_token_received": bool(login_data.get("refreshToken")),
    }

    _record_assertion(report_entry, "POST /auth/login returns HTTP 200 OK", login_resp.status_code == 200)
    _record_assertion(report_entry, "Issued accessToken has valid 3-segment JWT format (header.payload.signature)", jwt_segments == 3)
    _record_assertion(report_entry, "Response also includes a non-empty refreshToken", isinstance(login_data.get("refreshToken"), str) and len(login_data["refreshToken"]) > 20)
    _record_assertion(report_entry, "Protected GET /auth/me with Bearer token returns HTTP 200 OK", me_resp is not None and me_resp.status_code == 200)
    _record_assertion(
        report_entry,
        "Authenticated profile matches logged-in user id and username",
        isinstance(me_data, dict)
        and me_data.get("id") == sample_user["id"]
        and me_data.get("username") == sample_user["username"],
    )
    _record_assertion(report_entry, f"Full JWT auth chain ({elapsed_ms} ms) completed within {int(sla_ms)} ms SLA", elapsed_ms < sla_ms)


def test_tc16_invalid_login_credentials_400(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-16 (Negative): Verify POST /auth/login with wrong password returns 400 Bad Request and no token."""
    endpoint = f"{dummyjson_client.base_url}/auth/login"
    report_entry.update(
        {
            "test_id": "TC-16",
            "name": "Reject Invalid JWT Login Credentials (Negative 400)",
            "short_name": "Invalid JWT Login 400",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "POST",
            "endpoint": endpoint,
            "expected_status": "400 Bad Request",
            "description": (
                "Sends wrong credentials to DummyJsonClient.login() and verifies HTTP 400 Bad Request, "
                "'Invalid credentials' error message, and absence of any accessToken."
            ),
            "why_important": (
                "Ensures failed authentication attempts return clean 4xx client errors without issuing "
                "tokens or leaking internal authentication details."
            ),
            "request_payload": {"username": "emilys", "password": "***redacted***"},
        }
    )

    start = time.perf_counter()
    response = dummyjson_client.login("emilys", "wrong_qa_password_999")
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 400 Bad Request", response.status_code == 400)
    _record_assertion(report_entry, "Error message indicates 'Invalid credentials'", "invalid credentials" in str(data.get("message", "")).lower())
    _record_assertion(report_entry, "Response does NOT contain accessToken or refreshToken", "accessToken" not in data and "refreshToken" not in data)


def test_tc17_unauthenticated_auth_me_401(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-17 (Negative): Verify GET /auth/me without Bearer token is rejected with 401 Unauthorized."""
    endpoint = f"{dummyjson_client.base_url}/auth/me"
    report_entry.update(
        {
            "test_id": "TC-17",
            "name": "Reject Unauthenticated Protected Profile Request (Negative 401)",
            "short_name": "Missing Bearer 401",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "401 Unauthorized",
            "description": (
                "Calls DummyJsonClient.get_auth_me(access_token=None) without an Authorization header "
                "and verifies HTTP 401 Unauthorized with 'Access Token is required'."
            ),
            "why_important": (
                "Confirms strict authentication middleware protection on private user profile endpoints "
                "so unauthenticated callers cannot read protected account data."
            ),
        }
    )

    start = time.perf_counter()
    response = dummyjson_client.get_auth_me(access_token=None)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 401 Unauthorized", response.status_code == 401)
    _record_assertion(report_entry, "Error message requires an access token", "token" in str(data.get("message", "")).lower())
    _record_assertion(report_entry, "Protected user profile fields (email/username) are not exposed", "email" not in data and "username" not in data)


def test_tc18_products_pagination_sorting_and_sla(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-18: Validate pagination (limit=5, skip=5), ascending price sort, schema contract, and SLA."""
    sla_ms = 3000.0
    endpoint = f"{dummyjson_client.base_url}/products?limit=5&skip=5&sortBy=price&order=asc"

    report_entry.update(
        {
            "test_id": "TC-18",
            "name": "Products Pagination, Ascending Price Sort & Schema SLA",
            "short_name": "Pagination & Price Sort",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK (5 Sorted Items)",
            "description": (
                "Calls GET /products?limit=5&skip=5&sortBy=price&order=asc and validates pagination metadata "
                "(limit, skip, total), strictly non-decreasing price order, product schema fields, and latency SLA."
            ),
            "why_important": (
                "Ensures e-commerce catalog pagination and server-side sorting behave deterministically "
                "without returning misaligned pages or broken sort orders."
            ),
        }
    )

    start = time.perf_counter()
    response = dummyjson_client.get_products(limit=5, skip=5, sort_by="price", order="asc")
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    products = data.get("products", [])
    prices = [p.get("price") for p in products]
    required_fields = {"id", "title", "price", "category", "rating", "stock"}

    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["response_preview"] = {
        "total_catalog_items": data.get("total"),
        "skip": data.get("skip"),
        "limit": data.get("limit"),
        "returned_count": len(products),
        "sorted_prices_asc": prices,
        "sample_titles": [p.get("title") for p in products],
    }

    _record_assertion(report_entry, "HTTP status code is 200 OK", response.status_code == 200)
    _record_assertion(report_entry, "Pagination metadata matches limit=5, skip=5, total>5", data.get("limit") == 5 and data.get("skip") == 5 and isinstance(data.get("total"), int) and data["total"] > 5)
    _record_assertion(report_entry, "Returned exactly 5 products in page slice", len(products) == 5)
    _record_assertion(report_entry, "Prices are sorted in ascending (non-decreasing) order", prices == sorted(prices))
    _record_assertion(report_entry, "Every product contains required schema fields (id, title, price, category, rating, stock)", all(required_fields.issubset(p.keys()) for p in products))
    _record_assertion(report_entry, f"Response latency ({elapsed_ms} ms) is within {int(sla_ms)} ms SLA", elapsed_ms < sla_ms)


def test_tc19_products_search_integrity(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-19: Validate full-text product search (/products/search?q=phone) and payload integrity."""
    sla_ms = 3000.0
    query = "phone"
    endpoint = f"{dummyjson_client.base_url}/products/search?q={query}"

    report_entry.update(
        {
            "test_id": "TC-19",
            "name": "Full-Text Product Search & Payload Integrity (GET /products/search)",
            "short_name": "Product Search Query",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK (Matched Results)",
            "description": (
                "Queries GET /products/search?q=phone via DummyJsonClient.search_products() and validates "
                "non-empty search results, consistent total count, valid numeric prices, and latency SLA."
            ),
            "why_important": (
                "Verifies search indexing and query relevance so storefront search endpoints return "
                "well-structured, valid product records quickly."
            ),
        }
    )

    start = time.perf_counter()
    response = dummyjson_client.search_products(query)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    products = data.get("products", [])
    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["response_preview"] = {
        "query": query,
        "total_matches": data.get("total"),
        "returned_count": len(products),
        "sample_top_5": [{"id": p.get("id"), "title": p.get("title"), "price": p.get("price")} for p in products[:5]],
    }

    _record_assertion(report_entry, "HTTP status code is 200 OK", response.status_code == 200)
    _record_assertion(report_entry, "Search returns a non-empty list of matching products", isinstance(products, list) and len(products) > 0)
    _record_assertion(report_entry, "Reported 'total' is >= returned product count", isinstance(data.get("total"), int) and data["total"] >= len(products))
    _record_assertion(
        report_entry,
        "Every matched product has positive numeric id, non-empty title, and positive price",
        all(
            isinstance(p.get("id"), int)
            and p["id"] > 0
            and isinstance(p.get("title"), str)
            and len(p["title"].strip()) > 0
            and isinstance(p.get("price"), (int, float))
            and p["price"] > 0
            for p in products
        ),
    )
    _record_assertion(report_entry, f"Response latency ({elapsed_ms} ms) is within {int(sla_ms)} ms SLA", elapsed_ms < sla_ms)


def test_tc20_boundary_invalid_product_ids(dummyjson_client: DummyJsonClient, report_entry: dict) -> None:
    """TC-20 (Negative / Data-Driven): Boundary invalid product IDs all return 404 Not Found within SLA."""
    boundary_ids: list[int | str] = [0, -1, "abc", 99999]
    sla_ms = 3000.0
    endpoint = f"{dummyjson_client.base_url}/products/{{0, -1, abc, 99999}}"

    report_entry.update(
        {
            "test_id": "TC-20",
            "name": "Data-Driven Invalid Product ID Boundary Matrix (Negative 404)",
            "short_name": "Boundary Product IDs 404",
            "api_name": "DummyJSON",
            "base_url": dummyjson_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "404 Not Found (All 4 Cases)",
            "description": (
                "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range product IDs "
                "([0, -1, 'abc', 99999]) to verify consistent HTTP 404 Not Found error payloads and SLA."
            ),
            "why_important": (
                "Verifies product detail endpoints reject malformed or missing IDs consistently with "
                "actionable JSON error messages rather than 500 server failures."
            ),
            "request_payload": {"boundary_id_matrix": boundary_ids, "per_request_sla_ms": sla_ms},
        }
    )

    matrix_results = []
    total_start = time.perf_counter()
    for pid in boundary_ids:
        req_start = time.perf_counter()
        resp = dummyjson_client.get_product(pid)
        req_ms = round((time.perf_counter() - req_start) * 1000, 1)
        body = resp.json()
        matrix_results.append(
            {
                "product_id": pid,
                "status_code": resp.status_code,
                "message": body.get("message"),
                "latency_ms": req_ms,
                "within_sla": req_ms < sla_ms,
            }
        )
    total_ms = round((time.perf_counter() - total_start) * 1000, 1)

    report_entry["duration_ms"] = total_ms
    report_entry["actual_status"] = f"Statuses: {[r['status_code'] for r in matrix_results]}"
    report_entry["response_preview"] = {"boundary_matrix_results": matrix_results}

    for row in matrix_results:
        _record_assertion(
            report_entry,
            f"GET /products/{row['product_id']} returns HTTP 404 with 'not found' message ({row['latency_ms']} ms)",
            row["status_code"] == 404 and "not found" in str(row.get("message", "")).lower(),
        )
    _record_assertion(
        report_entry,
        f"Every boundary request completed within {int(sla_ms)} ms SLA",
        all(r["within_sla"] for r in matrix_results),
    )
