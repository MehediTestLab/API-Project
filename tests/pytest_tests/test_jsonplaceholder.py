"""JSONPlaceholder API Test Cases (Pytest + API Client Layer).

Target API: https://jsonplaceholder.typicode.com/
"""

from __future__ import annotations

import time
from clients.jsonplaceholder_client import JsonPlaceholderClient


def _record_assertion(entry: dict, label: str, condition: bool) -> None:
    entry["assertions"].append({"label": label, "passed": bool(condition)})
    assert condition, f"Assertion failed: {label}"


def test_tc03_get_single_post(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-03: Retrieve post #1 via JsonPlaceholderClient and validate its schema and values."""
    endpoint = f"{posts_client.base_url}/posts/1"
    report_entry.update(
        {
            "test_id": "TC-03",
            "name": "Retrieve Single Post & Validate Schema",
            "short_name": "Get Post #1",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK",
            "description": (
                "Calls JsonPlaceholderClient.get_post(1) and validates HTTP 200 OK, JSON content type, "
                "exact id=1 and userId=1, and non-empty string values for title and body."
            ),
            "why_important": (
                "Ensures single-resource retrieval returns the exact requested record with a consistent "
                "JSON contract expected by client applications."
            ),
        }
    )

    start = time.perf_counter()
    response = posts_client.get_post(1)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 200", response.status_code == 200)
    _record_assertion(
        report_entry,
        "Content-Type header includes application/json",
        "application/json" in response.headers.get("Content-Type", "").lower(),
    )
    _record_assertion(report_entry, "Returned post 'id' equals 1", data.get("id") == 1)
    _record_assertion(report_entry, "Returned post 'userId' equals 1", data.get("userId") == 1)
    _record_assertion(
        report_entry,
        "Post 'title' and 'body' are non-empty strings",
        isinstance(data.get("title"), str)
        and len(data["title"].strip()) > 0
        and isinstance(data.get("body"), str)
        and len(data["body"].strip()) > 0,
    )


def test_tc04_create_new_post(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-04: Create a new post via JsonPlaceholderClient and validate 201 Created response."""
    endpoint = f"{posts_client.base_url}/posts"
    payload = {
        "title": "API Automation Verification Post",
        "body": "Validating POST /posts contract using automated API tests.",
        "userId": 1,
    }

    report_entry.update(
        {
            "test_id": "TC-04",
            "name": "Create New Post & Validate 201 Response",
            "short_name": "Create New Post",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "POST",
            "endpoint": endpoint,
            "expected_status": "201 Created",
            "description": (
                "Sends a JSON payload via JsonPlaceholderClient.create_post() and validates HTTP 201 Created, "
                "echoed title/body/userId fields, and a newly assigned numeric id (101)."
            ),
            "why_important": (
                "Confirms the API correctly processes JSON POST payloads, returns the REST-compliant "
                "201 Created status code, and echoes the created resource with an assigned identifier."
            ),
            "request_payload": payload,
        }
    )

    start = time.perf_counter()
    response = posts_client.create_post(payload)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 201 Created", response.status_code == 201)
    _record_assertion(report_entry, "Echoed 'title' matches submitted payload", data.get("title") == payload["title"])
    _record_assertion(report_entry, "Echoed 'body' matches submitted payload", data.get("body") == payload["body"])
    _record_assertion(report_entry, "Echoed 'userId' matches submitted payload", data.get("userId") == payload["userId"])
    _record_assertion(
        report_entry,
        "Response includes generated numeric 'id' (> 100)",
        isinstance(data.get("id"), int) and data["id"] > 100,
    )


def test_tc06_get_nonexistent_post_returns_404(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-06 (Negative): Verify GET /posts/99999 returns 404 Not Found with an empty JSON object."""
    endpoint = f"{posts_client.base_url}/posts/99999"
    report_entry.update(
        {
            "test_id": "TC-06",
            "name": "Handle Non-Existent Post ID (Negative)",
            "short_name": "Non-Existent Post 404",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "404 Not Found",
            "description": (
                "Requests a non-existent resource via JsonPlaceholderClient.get_post(99999) and validates "
                "HTTP 404 Not Found, JSON content type, and an empty JSON object ({}) payload."
            ),
            "why_important": (
                "Verifies proper REST error handling for missing resources so clients receive a clean "
                "404 signal instead of misleading 200 responses or unhandled 500 server errors."
            ),
        }
    )

    start = time.perf_counter()
    response = posts_client.get_post(99999)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = data

    _record_assertion(report_entry, "HTTP status code is 404 Not Found", response.status_code == 404)
    _record_assertion(
        report_entry,
        "Content-Type header includes application/json",
        "application/json" in response.headers.get("Content-Type", "").lower(),
    )
    _record_assertion(report_entry, "Response body is an empty JSON object ({})", data == {})


def test_tc08_patch_post_and_validate_contract(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-08: Verify PATCH /posts/1 updates only target fields while preserving schema contract."""
    endpoint = f"{posts_client.base_url}/posts/1"
    patch_payload = {"title": "QA Contract Verification — Partial Update"}

    report_entry.update(
        {
            "test_id": "TC-08",
            "name": "Partial Update & Strict Schema Contract (PATCH /posts/1)",
            "short_name": "PATCH & Schema Contract",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "PATCH",
            "endpoint": endpoint,
            "expected_status": "200 OK",
            "description": (
                "Sends a partial JSON update via JsonPlaceholderClient.patch_post(1, payload), then validates "
                "HTTP 200 OK, exact field preservation (id, userId, non-empty body), and strict data types."
            ),
            "why_important": (
                "Ensures partial updates modify only intended attributes without corrupting untouched "
                "fields or breaking downstream JSON schema contracts."
            ),
            "request_payload": patch_payload,
        }
    )

    start = time.perf_counter()
    response = posts_client.patch_post(1, patch_payload)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    data = response.json()
    report_entry["actual_status"] = f"{response.status_code} {response.reason}"
    report_entry["duration_ms"] = elapsed_ms
    report_entry["response_preview"] = data

    expected_keys = {"id", "userId", "title", "body"}
    _record_assertion(report_entry, "HTTP status code is 200 OK", response.status_code == 200)
    _record_assertion(report_entry, "Response contains exact expected schema keys (id, userId, title, body)", set(data.keys()) == expected_keys)
    _record_assertion(report_entry, "Updated 'title' equals submitted PATCH value", data.get("title") == patch_payload["title"])
    _record_assertion(report_entry, "Untouched 'id' (1) and 'userId' (1) remain integers", isinstance(data.get("id"), int) and data["id"] == 1 and isinstance(data.get("userId"), int) and data["userId"] == 1)
    _record_assertion(report_entry, "Untouched 'body' remains a preserved non-empty string", isinstance(data.get("body"), str) and len(data["body"].strip()) > 0)
