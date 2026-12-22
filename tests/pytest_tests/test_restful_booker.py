"""Restful-Booker API Test Cases (Pytest + Requests).

Target API: https://restful-booker.herokuapp.com/
"""

from __future__ import annotations

import time
import requests

BASE_URL = "https://restful-booker.herokuapp.com"
TIMEOUT_SECONDS = 20


def _record_assertion(entry: dict, label: str, condition: bool) -> None:
    entry["assertions"].append({"label": label, "passed": bool(condition)})
    assert condition, f"Assertion failed: {label}"


def test_tc01_get_all_booking_ids(report_entry: dict) -> None:
    """TC-01: Retrieve all booking IDs from Restful-Booker."""
    endpoint = f"{BASE_URL}/booking"
    report_entry.update(
        {
            "test_id": "TC-01",
            "name": "Retrieve All Booking IDs",
            "short_name": "Get Booking IDs",
            "api_name": "Restful-Booker",
            "base_url": BASE_URL,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK",
            "description": (
                "Sends a GET request to /booking and validates HTTP 200 status, JSON content type, "
                "non-empty array response, and valid positive integer bookingid fields."
            ),
            "why_important": (
                "Confirms the Restful-Booker service is reachable and its core listing endpoint "
                "returns a structurally valid list of booking identifiers."
            ),
        }
    )

    start = time.perf_counter()
    response = requests.get(endpoint, headers={"Accept": "application/json"}, timeout=TIMEOUT_SECONDS)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms

    data = response.json()
    report_entry["response_preview"] = {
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


def test_tc02_create_and_verify_booking(report_entry: dict) -> None:
    """TC-02: Create a new booking via POST /booking and verify it via GET /booking/:id."""
    endpoint = f"{BASE_URL}/booking"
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
            "base_url": BASE_URL,
            "method": "POST",
            "endpoint": f"{endpoint} -> GET /booking/:id",
            "expected_status": "200 OK (POST & GET)",
            "description": (
                "Creates a new booking with POST /booking, validates the generated bookingid and echoed payload, "
                "then calls GET /booking/{bookingid} to confirm the booking was persisted accurately."
            ),
            "why_important": (
                "Verifies end-to-end write and read data integrity (CRUD persistence) across both "
                "creation and retrieval endpoints."
            ),
            "request_payload": payload,
        }
    )

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    start = time.perf_counter()
    create_resp = requests.post(endpoint, json=payload, headers=headers, timeout=TIMEOUT_SECONDS)
    create_data = create_resp.json()

    booking_id = create_data.get("bookingid")
    verify_resp = None
    verify_data = None
    if create_resp.status_code == 200 and isinstance(booking_id, int):
        verify_resp = requests.get(f"{endpoint}/{booking_id}", headers={"Accept": "application/json"}, timeout=TIMEOUT_SECONDS)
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


def test_tc05_unauthorized_delete_booking(report_entry: dict) -> None:
    """TC-05 (Negative): Verify DELETE /booking/1 without authentication is rejected with 403 Forbidden."""
    endpoint = f"{BASE_URL}/booking/1"
    report_entry.update(
        {
            "test_id": "TC-05",
            "name": "Reject Unauthorized Booking Deletion (Negative)",
            "short_name": "Unauthorized Delete",
            "api_name": "Restful-Booker",
            "base_url": BASE_URL,
            "method": "DELETE",
            "endpoint": endpoint,
            "expected_status": "403 Forbidden",
            "description": (
                "Sends DELETE /booking/1 without an authentication Cookie token or Basic Authorization header "
                "and verifies the API blocks the destructive request with HTTP 403 Forbidden."
            ),
            "why_important": (
                "Confirms access-control enforcement on destructive endpoints so unauthenticated callers "
                "cannot delete existing customer bookings."
            ),
        }
    )

    start = time.perf_counter()
    response = requests.delete(endpoint, headers={"Content-Type": "application/json"}, timeout=TIMEOUT_SECONDS)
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
