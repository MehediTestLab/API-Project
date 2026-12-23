"""JSONPlaceholder API Test Cases (Pytest + API Client Layer).

Target API: https://jsonplaceholder.typicode.com/
"""

from __future__ import annotations

import re
import time
from clients.jsonplaceholder_client import JsonPlaceholderClient

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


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


def test_tc13_nested_comments_and_query_filter_parity(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-13: Validate nested route /posts/1/comments equals /comments?postId=1 with strict schema & email format."""
    sla_ms = 3000.0
    endpoint = f"{posts_client.base_url}/posts/1/comments & /comments?postId=1"

    report_entry.update(
        {
            "test_id": "TC-13",
            "name": "Nested Comments & Query Filter Parity + Email Schema",
            "short_name": "Nested Comments Parity",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "200 OK (Identical 5 Records)",
            "description": (
                "Fetches comments for Post #1 via both the nested route (/posts/1/comments) and query filter "
                "(/comments?postId=1), verifying identical datasets, exact 5-key schema, relational postId=1 "
                "integrity, valid email formats, and response-time SLA."
            ),
            "why_important": (
                "Confirms relational consistency across equivalent API access patterns so frontend clients "
                "receive identical records regardless of whether they use nested or query-filtered routes."
            ),
        }
    )

    start = time.perf_counter()
    nested_resp = posts_client.get_post_comments(1)
    query_resp = posts_client.get_comments_by_post_id(1)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

    nested_data = nested_resp.json()
    query_data = query_resp.json()
    expected_keys = {"postId", "id", "name", "email", "body"}

    report_entry["duration_ms"] = elapsed_ms
    report_entry["actual_status"] = f"Nested: {nested_resp.status_code} | Query: {query_resp.status_code}"
    report_entry["response_preview"] = {
        "nested_count": len(nested_data) if isinstance(nested_data, list) else 0,
        "query_count": len(query_data) if isinstance(query_data, list) else 0,
        "exact_route_parity": nested_data == query_data,
        "sample_first_comment": nested_data[0] if isinstance(nested_data, list) and nested_data else None,
    }

    _record_assertion(report_entry, "Both nested and query routes return HTTP 200 OK", nested_resp.status_code == 200 and query_resp.status_code == 200)
    _record_assertion(report_entry, "Nested /posts/1/comments and /comments?postId=1 return identical datasets", nested_data == query_data and len(nested_data) == 5)
    _record_assertion(report_entry, "Every comment matches exact 5-key schema (postId, id, name, email, body)", all(set(c.keys()) == expected_keys for c in nested_data))
    _record_assertion(report_entry, "Every comment belongs to postId == 1 (relational integrity)", all(c.get("postId") == 1 for c in nested_data))
    _record_assertion(report_entry, "Every comment contains a structurally valid email address", all(isinstance(c.get("email"), str) and bool(EMAIL_PATTERN.match(c["email"])) for c in nested_data))
    _record_assertion(report_entry, f"Combined latency ({elapsed_ms} ms) is within {int(sla_ms)} ms SLA", elapsed_ms < sla_ms)


def test_tc14_boundary_invalid_post_ids(posts_client: JsonPlaceholderClient, report_entry: dict) -> None:
    """TC-14 (Negative / Data-Driven): Boundary invalid post IDs all return 404 Not Found with empty {}."""
    boundary_ids: list[int | str] = [0, -1, "abc", 9999999]
    sla_ms = 3000.0
    endpoint = f"{posts_client.base_url}/posts/{{0, -1, abc, 9999999}}"

    report_entry.update(
        {
            "test_id": "TC-14",
            "name": "Data-Driven Invalid Post ID Boundary Matrix (Negative 404)",
            "short_name": "Boundary Post IDs 404",
            "api_name": "JSONPlaceholder",
            "base_url": posts_client.base_url,
            "method": "GET",
            "endpoint": endpoint,
            "expected_status": "404 Not Found & {} (All 4 Cases)",
            "description": (
                "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range post IDs "
                "([0, -1, 'abc', 9999999]) to verify consistent HTTP 404 Not Found responses with empty JSON objects."
            ),
            "why_important": (
                "Confirms invalid path parameters are handled gracefully across all edge-case inputs without "
                "returning partial payloads or 500 server errors."
            ),
            "request_payload": {"boundary_id_matrix": boundary_ids, "per_request_sla_ms": sla_ms},
        }
    )

    matrix_results = []
    total_start = time.perf_counter()
    for pid in boundary_ids:
        req_start = time.perf_counter()
        resp = posts_client.get_post(pid)
        req_ms = round((time.perf_counter() - req_start) * 1000, 1)
        matrix_results.append(
            {
                "post_id": pid,
                "status_code": resp.status_code,
                "body": resp.json(),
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
            f"GET /posts/{row['post_id']} returns HTTP 404 with empty {{}} ({row['latency_ms']} ms)",
            row["status_code"] == 404 and row["body"] == {},
        )
    _record_assertion(
        report_entry,
        f"Every boundary request completed within {int(sla_ms)} ms SLA",
        all(r["within_sla"] for r in matrix_results),
    )
