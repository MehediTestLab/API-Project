"""JSONPlaceholder API Test Cases (Pytest + Requests).

Target API: https://jsonplaceholder.typicode.com/
"""

from __future__ import annotations

import time
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT_SECONDS = 20


def _record_assertion(entry: dict, label: str, condition: bool) -> None:
    entry["assertions"].append({"label": label, "passed": bool(condition)})
    assert condition, f"Assertion failed: {label}"


def test_tc03_get_single_post(report_entry: dict) -> None:
    """TC-03: Retrieve post #1 and validate its schema and values."""
    endpoint = f"{BASE_URL}/posts/1"
    report_entry.update(
        {
            "test_id": "TC-03",
            "name": "Retrieve Single Post & Validate Schema",
            "short_name": "Get Post #1",
            "api_name": "JSONPlaceholder",
            "base_url": BASE_URL,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK",
            "description": (
                "Sends GET /posts/1 and validates HTTP 200 OK, JSON content type, exact id=1 and userId=1, "
                "and non-empty string values for title and body."
            ),
            "why_important": (
                "Ensures single-resource retrieval returns the exact requested record with a consistent "
                "JSON contract expected by client applications."
            ),
        }
    )

    start = time.perf_counter()
    response = requests.get(endpoint, timeout=TIMEOUT_SECONDS)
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


def test_tc04_create_new_post(report_entry: dict) -> None:
    """TC-04: Create a new post via POST /posts and validate 201 Created response."""
    endpoint = f"{BASE_URL}/posts"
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
            "base_url": BASE_URL,
            "method": "POST",
            "endpoint": endpoint,
            "expected_status": "201 Created",
            "description": (
                "Sends a JSON payload to POST /posts and validates HTTP 201 Created, "
                "echoed title/body/userId fields, and a newly assigned numeric id (101)."
            ),
            "why_important": (
                "Confirms the API correctly processes JSON POST payloads, returns the REST-compliant "
                "201 Created status code, and echoes the created resource with an assigned identifier."
            ),
            "request_payload": payload,
        }
    )

    headers = {"Content-type": "application/json; charset=UTF-8"}
    start = time.perf_counter()
    response = requests.post(endpoint, json=payload, headers=headers, timeout=TIMEOUT_SECONDS)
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
