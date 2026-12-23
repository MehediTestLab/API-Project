"""Restful-Booker API Test Cases (Pytest + API Client Layer).

Target API: https://restful-booker.herokuapp.com/
"""

from __future__ import annotations

import time
from clients.restful_booker_client import RestfulBookerClient


def _record_assertion(entry: dict, label: str, condition: bool) -> None:
    entry["assertions"].append({"label": label, "passed": bool(condition)})
    assert condition, f"Assertion failed: {label}"


def test_tc01_get_all_booking_ids(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-01: Retrieve all booking IDs from Restful-Booker via RestfulBookerClient."""
    endpoint = f"{booker_client.base_url}/booking"
    report_entry.update(
        {
            "test_id": "TC-01",
            "name": "Retrieve All Booking IDs",
            "short_name": "Get Booking IDs",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK",
            "description": (
                "Calls RestfulBookerClient.get_booking_ids() and validates HTTP 200 status, JSON content type, "
                "non-empty array response, and valid positive integer bookingid fields."
            ),
            "why_important": (
                "Confirms the Restful-Booker service is reachable and its core listing endpoint "
                "returns a structurally valid list of booking identifiers."
            ),
        }
    )

    start = time.perf_counter()
    response = booker_client.get_booking_ids()
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms

    data = response.json()
    report_entry["response_preview"] = {
        "client_layer": "RestfulBookerClient.get_booking_ids()",
        "total_booking_ids_returned": len(data) if isinstance(data, list) else 0,
        "sample_first_5_items": data[:5] if isinstance(data, list) else data,
    }

    _record_assertion(report_entry, "HTTP status code is 200", response.status_code == 200)
    _record_assertion(
        report_entry,
        "Content-Type header includes application/json",
        "application/json" in response.headers.get("Content-Type", "").lower(),
    )
    _record_assertion(report_entry, "Response body is a non-empty list", isinstance(data, list) and len(data) > 0)
    _record_assertion(
        report_entry,
        "Every item contains a positive integer 'bookingid'",
        all(isinstance(item, dict) and isinstance(item.get("bookingid"), int) and item["bookingid"] > 0 for item in data),
    )


def test_tc02_create_and_verify_booking(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-02: Create a new booking via POST /booking and verify it via GET /booking/:id."""
    payload = {
        "firstname": "Alex",
        "lastname": "QA-Tester",
        "totalprice": 245,
        "depositpaid": True,
        "bookingdates": {
            "checkin": "2026-12-20",
            "checkout": "2026-12-25",
        },
        "additionalneeds": "Breakfast",
    }

    report_entry.update(
        {
            "test_id": "TC-02",
            "name": "Create New Booking & Verify Persistence",
            "short_name": "Create & Verify Booking",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "POST",
            "endpoint": f"{booker_client.base_url}/booking -> GET /booking/:id",
            "expected_status": "200 OK (POST & GET)",
            "description": (
                "Creates a new booking through RestfulBookerClient.create_booking(), validates the generated "
                "bookingid and echoed payload, then calls get_booking() to confirm persistence."
            ),
            "why_important": (
                "Verifies end-to-end write and read data integrity (CRUD persistence) across both "
                "creation and retrieval endpoints."
            ),
            "request_payload": payload,
        }
    )

    start = time.perf_counter()
    create_resp = booker_client.create_booking(payload)
    create_data = create_resp.json()

    booking_id = create_data.get("bookingid")
    verify_resp = None
    verify_data = None
    if create_resp.status_code == 200 and isinstance(booking_id, int):
        verify_resp = booker_client.get_booking(booking_id)
        if verify_resp.status_code == 200:
            verify_data = verify_resp.json()

    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    report_entry["duration_ms"] = elapsed_ms
    verify_status = f"{verify_resp.status_code} {verify_resp.reason}" if verify_resp is not None else "Not Executed"
    report_entry["actual_status"] = f"POST: {create_resp.status_code} {create_resp.reason} | GET: {verify_status}"
    report_entry["response_preview"] = {
        "post_response": create_data,
        "get_verification_response": verify_data,
    }

    _record_assertion(report_entry, "POST /booking returns HTTP 200", create_resp.status_code == 200)
    _record_assertion(
        report_entry,
        "Response returns a valid positive integer 'bookingid'",
        isinstance(booking_id, int) and booking_id > 0,
    )
    _record_assertion(
        report_entry,
        "POST response echoes exact booking fields",
        create_data.get("booking") == payload,
    )
    _record_assertion(
        report_entry,
        f"GET /booking/{booking_id} returns HTTP 200",
        verify_resp is not None and verify_resp.status_code == 200,
    )
    _record_assertion(
        report_entry,
        "Persisted booking data matches submitted payload",
        verify_data == payload,
    )


def test_tc05_unauthorized_delete_booking(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-05 (Negative): Verify DELETE /booking/1 without authentication is rejected with 403 Forbidden."""
    endpoint = f"{booker_client.base_url}/booking/1"
    report_entry.update(
        {
            "test_id": "TC-05",
            "name": "Reject Unauthorized Booking Deletion (Negative)",
            "short_name": "Unauthorized Delete",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "DELETE",
            "endpoint": endpoint,
            "expected_status": "403 Forbidden",
            "description": (
                "Calls RestfulBookerClient.delete_booking(1, token=None) without an authentication header "
                "and verifies the API blocks the destructive request with HTTP 403 Forbidden."
            ),
            "why_important": (
                "Confirms access-control enforcement on destructive endpoints so unauthenticated callers "
                "cannot delete existing customer bookings."
            ),
        }
    )

    start = time.perf_counter()
    response = booker_client.delete_booking(1, token=None)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    body_text = response.text.strip()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = {
        "status_code": response.status_code,
        "reason": response.reason,
        "body_text": body_text,
    }

    _record_assertion(report_entry, "HTTP status code is 403 Forbidden", response.status_code == 403)
    _record_assertion(
        report_entry,
        "Response body explicitly indicates 'Forbidden'",
        "forbidden" in body_text.lower(),
    )
    _record_assertion(
        report_entry,
        "Destructive request does not return a 2xx success status",
        not (200 <= response.status_code < 300),
    )


def test_tc07_authenticated_full_crud_lifecycle(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-07: Authenticated token flow -> POST -> PUT -> DELETE -> GET 404 lifecycle via RestfulBookerClient."""
    initial_payload = {
        "firstname": "Jordan",
        "lastname": "Lifecycle",
        "totalprice": 310,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-22", "checkout": "2026-12-26"},
        "additionalneeds": "Late Checkout",
    }
    updated_payload = {
        "firstname": "Jordan",
        "lastname": "Lifecycle-Updated",
        "totalprice": 420,
        "depositpaid": False,
        "bookingdates": {"checkin": "2026-12-23", "checkout": "2026-12-28"},
        "additionalneeds": "Airport Shuttle",
    }

    report_entry.update(
        {
            "test_id": "TC-07",
            "name": "Authenticated Full CRUD Lifecycle (Auth -> POST -> PUT -> DELETE -> 404)",
            "short_name": "Auth Full CRUD Chain",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "PUT",
            "endpoint": f"{booker_client.base_url}/auth -> /booking -> PUT/DELETE/GET /booking/:id",
            "expected_status": "Auth 200 | POST 200 | PUT 200 | DEL 201 | GET 404",
            "description": (
                "Executes the complete authenticated REST lifecycle through RestfulBookerClient: "
                "authenticate() -> create_booking() -> update_booking() -> delete_booking() -> get_booking() 404."
            ),
            "why_important": (
                "Validates end-to-end stateful request chaining, token-based authorization, update integrity, "
                "and permanent deletion cleanup across a clean API Client Layer."
            ),
            "request_payload": {
                "step_1_auth": "RestfulBookerClient.authenticate() (public sandbox credentials)",
                "step_2_create": initial_payload,
                "step_3_update_put": updated_payload,
            },
        }
    )

    start = time.perf_counter()
    auth_resp = booker_client.authenticate()
    token = auth_resp.json().get("token") if auth_resp.status_code == 200 else None

    create_resp = booker_client.create_booking(initial_payload)
    create_data = create_resp.json() if create_resp.status_code == 200 else {}
    booking_id = create_data.get("bookingid")

    put_resp = None
    put_data = None
    del_resp = None
    verify_del_resp = None

    if isinstance(booking_id, int) and token:
        put_resp = booker_client.update_booking(booking_id, updated_payload, token=token)
        if put_resp.status_code == 200:
            put_data = put_resp.json()

        del_resp = booker_client.delete_booking(booking_id, token=token)
        verify_del_resp = booker_client.get_booking(booking_id)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = (
        f"Auth {auth_resp.status_code} | POST {create_resp.status_code} | "
        f"PUT {put_resp.status_code if put_resp else 'N/A'} | "
        f"DEL {del_resp.status_code if del_resp else 'N/A'} | "
        f"GET {verify_del_resp.status_code if verify_del_resp else 'N/A'}"
    )
    report_entry["response_preview"] = {
        "client_layer": "RestfulBookerClient",
        "auth_token_received": bool(token),
        "auth_token_masked": f"{str(token)[:3]}***masked***" if token else None,
        "created_booking_id": booking_id,
        "put_updated_booking": put_data,
        "delete_status": f"{del_resp.status_code} {del_resp.reason}" if del_resp else None,
        "post_delete_get_status": f"{verify_del_resp.status_code} {verify_del_resp.reason}" if verify_del_resp else None,
    }

    _record_assertion(report_entry, "POST /auth returns HTTP 200 with non-empty token", auth_resp.status_code == 200 and bool(token))
    _record_assertion(report_entry, "POST /booking returns HTTP 200 with positive bookingid", create_resp.status_code == 200 and isinstance(booking_id, int) and booking_id > 0)
    _record_assertion(report_entry, f"Authenticated PUT /booking/{booking_id} returns HTTP 200", put_resp is not None and put_resp.status_code == 200)
    _record_assertion(report_entry, "PUT response reflects all updated booking fields", put_data == updated_payload)
    _record_assertion(report_entry, f"Authenticated DELETE /booking/{booking_id} returns HTTP 201", del_resp is not None and del_resp.status_code == 201)
    _record_assertion(report_entry, f"Subsequent GET /booking/{booking_id} confirms HTTP 404 Not Found", verify_del_resp is not None and verify_del_resp.status_code == 404)


def test_tc09_health_check_and_sla(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-09: Verify GET /ping health check returns 201 Created within response time SLA."""
    sla_ms = 3000.0
    endpoint = f"{booker_client.base_url}/ping"
    report_entry.update(
        {
            "test_id": "TC-09",
            "name": "Service Health Check & Latency SLA (GET /ping)",
            "short_name": "Health Check & SLA",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "201 Created (< 3000 ms)",
            "description": (
                "Calls RestfulBookerClient.ping() to confirm the API liveness probe responds with HTTP 201 Created, "
                "exact body text 'Created', and stays under the 3000 ms response-time SLA."
            ),
            "why_important": (
                "Health endpoints serve as the first gate for CI pipelines, uptime monitors, and load balancers "
                "to detect service outages or severe latency degradation immediately."
            ),
        }
    )

    start = time.perf_counter()
    response = booker_client.ping()
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    body_text = response.text.strip()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = {
        "status_code": response.status_code,
        "body_text": body_text,
        "measured_latency_ms": elapsed_ms,
        "sla_threshold_ms": sla_ms,
    }

    _record_assertion(report_entry, "HTTP status code is 201 Created", response.status_code == 201)
    _record_assertion(report_entry, "Response body equals 'Created'", body_text == "Created")
    _record_assertion(report_entry, f"Response latency ({elapsed_ms} ms) is within {int(sla_ms)} ms SLA", elapsed_ms < sla_ms)


def test_tc10_invalid_auth_credentials(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-10 (Negative): Verify POST /auth with invalid credentials rejects login and issues no token."""
    endpoint = f"{booker_client.base_url}/auth"
    report_entry.update(
        {
            "test_id": "TC-10",
            "name": "Reject Invalid Auth Credentials (Negative POST /auth)",
            "short_name": "Invalid Auth Negative",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "POST",
            "endpoint": endpoint,
            "expected_status": "200 OK (Bad credentials, No Token)",
            "description": (
                "Submits invalid credentials to RestfulBookerClient.authenticate() and verifies the API refuses "
                "token issuance and explicitly returns {'reason': 'Bad credentials'}."
            ),
            "why_important": (
                "Prevents authentication bypasses and confirms failed login attempts never leak session tokens."
            ),
            "request_payload": {"username": "invalid_qa_user", "password": "***redacted***"},
        }
    )

    start = time.perf_counter()
    response = booker_client.authenticate(username="invalid_qa_user", password="wrong_password_123")
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 200 OK (sandbox error contract)", response.status_code == 200)
    _record_assertion(report_entry, "Response does NOT issue a 'token' key", "token" not in data)
    _record_assertion(report_entry, "Response reason equals 'Bad credentials'", data.get("reason") == "Bad credentials")


def test_tc11_query_filter_and_partial_patch(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-11: Create booking -> filter via query params -> authenticated PATCH partial update -> cleanup DELETE."""
    initial_payload = {
        "firstname": "FilterPyQA",
        "lastname": "PatchSuite",
        "totalprice": 180,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-12-21", "checkout": "2026-12-24"},
        "additionalneeds": "WiFi",
    }
    patch_payload = {"firstname": "PatchedPyQA", "totalprice": 225}

    report_entry.update(
        {
            "test_id": "TC-11",
            "name": "Query Filtering & Authenticated Partial Update (GET ?filter -> PATCH)",
            "short_name": "Query Filter & PATCH",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "PATCH",
            "endpoint": f"{booker_client.base_url}/booking?firstname&lastname -> PATCH /booking/:id",
            "expected_status": "POST 200 | Filter 200 | PATCH 200 | DEL 201",
            "description": (
                "Creates a fresh booking, locates it using GET /booking?firstname&lastname query filtering, "
                "applies a cookie-authenticated PATCH updating only firstname and totalprice while verifying "
                "untouched fields remain intact, then cleans up via DELETE."
            ),
            "why_important": (
                "Validates search/filter query indexing and ensures partial PATCH updates modify only targeted "
                "attributes without overwriting unrelated booking data."
            ),
            "request_payload": {"create_payload": initial_payload, "patch_payload": patch_payload},
        }
    )

    start = time.perf_counter()
    auth_resp = booker_client.authenticate()
    token = auth_resp.json().get("token") if auth_resp.status_code == 200 else None

    create_resp = booker_client.create_booking(initial_payload)
    booking_id = create_resp.json().get("bookingid") if create_resp.status_code == 200 else None

    filter_resp = None
    filter_ids: list[int] = []
    patch_resp = None
    patch_data = None
    del_resp = None

    if isinstance(booking_id, int):
        filter_resp = booker_client.get_booking_ids(
            params={"firstname": initial_payload["firstname"], "lastname": initial_payload["lastname"]}
        )
        if filter_resp.status_code == 200:
            filter_ids = [item.get("bookingid") for item in filter_resp.json() if isinstance(item, dict)]

        if token:
            patch_resp = booker_client.partial_update_booking(booking_id, patch_payload, token=token)
            if patch_resp.status_code == 200:
                patch_data = patch_resp.json()
            del_resp = booker_client.delete_booking(booking_id, token=token)

    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = (
        f"POST {create_resp.status_code} | Filter {filter_resp.status_code if filter_resp else 'N/A'} | "
        f"PATCH {patch_resp.status_code if patch_resp else 'N/A'} | DEL {del_resp.status_code if del_resp else 'N/A'}"
    )
    report_entry["response_preview"] = {
        "created_booking_id": booking_id,
        "filtered_matching_ids": filter_ids[:10],
        "patched_booking": patch_data,
        "cleanup_delete_status": del_resp.status_code if del_resp else None,
    }

    _record_assertion(report_entry, "POST /booking created record with positive bookingid", create_resp.status_code == 200 and isinstance(booking_id, int))
    _record_assertion(report_entry, "GET /booking?firstname&lastname returns HTTP 200", filter_resp is not None and filter_resp.status_code == 200)
    _record_assertion(report_entry, f"Query filter locates created bookingid ({booking_id})", booking_id in filter_ids)
    _record_assertion(report_entry, "Authenticated PATCH /booking/:id returns HTTP 200", patch_resp is not None and patch_resp.status_code == 200)
    _record_assertion(
        report_entry,
        "PATCH updated 'firstname' and 'totalprice' accurately",
        isinstance(patch_data, dict)
        and patch_data.get("firstname") == patch_payload["firstname"]
        and patch_data.get("totalprice") == patch_payload["totalprice"],
    )
    _record_assertion(
        report_entry,
        "Untouched fields (lastname, depositpaid, bookingdates, additionalneeds) remained intact",
        isinstance(patch_data, dict)
        and patch_data.get("lastname") == initial_payload["lastname"]
        and patch_data.get("depositpaid") == initial_payload["depositpaid"]
        and patch_data.get("bookingdates") == initial_payload["bookingdates"]
        and patch_data.get("additionalneeds") == initial_payload["additionalneeds"],
    )
    _record_assertion(report_entry, "Cleanup DELETE /booking/:id succeeded (HTTP 201)", del_resp is not None and del_resp.status_code == 201)


def test_tc12_boundary_invalid_booking_ids(booker_client: RestfulBookerClient, report_entry: dict) -> None:
    """TC-12 (Negative / Data-Driven): Boundary invalid booking IDs all return 404 Not Found within SLA."""
    boundary_ids: list[int | str] = [0, -1, "abc", 9999999]
    sla_ms = 3000.0
    endpoint = f"{booker_client.base_url}/booking/{{0, -1, abc, 9999999}}"

    report_entry.update(
        {
            "test_id": "TC-12",
            "name": "Data-Driven Invalid Booking ID Boundary Matrix (Negative 404)",
            "short_name": "Boundary IDs 404 Matrix",
            "api_name": "Restful-Booker",
            "base_url": booker_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "404 Not Found (All 4 Cases)",
            "description": (
                "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range booking IDs "
                "([0, -1, 'abc', 9999999]) to verify consistent HTTP 404 Not Found handling without 5xx crashes."
            ),
            "why_important": (
                "Ensures path-parameter parsing safely handles malformed and boundary IDs instead of leaking "
                "stack traces or returning 500 Internal Server Error."
            ),
            "request_payload": {"boundary_id_matrix": boundary_ids, "per_request_sla_ms": sla_ms},
        }
    )

    matrix_results = []
    total_start = time.perf_counter()
    for bid in boundary_ids:
        req_start = time.perf_counter()
        resp = booker_client.get_booking(bid)
        req_ms = round((time.perf_counter() - req_start) * 1000, 1)
        matrix_results.append(
            {
                "booking_id": bid,
                "status_code": resp.status_code,
                "body_text": resp.text.strip(),
                "latency_ms": req_ms,
                "within_sla": req_ms < sla_ms,
            }
        )
    total_ms = round((time.perf_counter() - total_start) * 1000, 1)

    statuses = [r["status_code"] for r in matrix_results]
    report_entry["duration_ms"] = total_ms
    report_entry["actual_status"] = f"Statuses: {statuses}"
    report_entry["response_preview"] = {"boundary_matrix_results": matrix_results}

    for row in matrix_results:
        _record_assertion(
            report_entry,
            f"GET /booking/{row['booking_id']} returns HTTP 404 Not Found ({row['latency_ms']} ms)",
            row["status_code"] == 404,
        )
    _record_assertion(
        report_entry,
        f"Every boundary request completed within {int(sla_ms)} ms SLA",
        all(r["within_sla"] for r in matrix_results),
    )
