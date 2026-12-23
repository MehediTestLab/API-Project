"""Pytest configuration and hooks to collect API test telemetry and build the Graphical HTML Report."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import pytest

from report_generator import generate_html_report
from clients.restful_booker_client import RestfulBookerClient
from clients.jsonplaceholder_client import JsonPlaceholderClient
from clients.dummyjson_client import DummyJsonClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REPORT_DIR = PROJECT_ROOT / "reports" / "pytest-report"
REPORT_HTML = REPORT_DIR / "api_test_report.html"
REPORT_JSON = REPORT_DIR / "results.json"

_COLLECTED_RESULTS: list[dict[str, Any]] = []


@pytest.fixture(scope="session")
def booker_client() -> RestfulBookerClient:
    """Reusable session-scoped API client for Restful-Booker."""
    return RestfulBookerClient()


@pytest.fixture(scope="session")
def posts_client() -> JsonPlaceholderClient:
    """Reusable session-scoped API client for JSONPlaceholder."""
    return JsonPlaceholderClient()


@pytest.fixture(scope="session")
def dummyjson_client() -> DummyJsonClient:
    """Reusable session-scoped API client for DummyJSON."""
    return DummyJsonClient()


@pytest.fixture
def report_entry(request: pytest.FixtureRequest) -> dict[str, Any]:
    """Mutable dictionary attached to each test to store structured API metadata for HTML reporting."""
    entry: dict[str, Any] = {
        "test_id": "",
        "name": request.node.name,
        "short_name": request.node.name,
        "api_name": "",
        "base_url": "",
        "method": "GET",
        "endpoint": "",
        "expected_status": "",
        "actual_status": "N/A",
        "duration_ms": 0.0,
        "description": "",
        "why_important": "",
        "assertions": [],
        "request_payload": None,
        "response_preview": None,
        "status": "passed",
        "error_message": "",
    }
    request.node._api_report_entry = entry  # type: ignore[attr-defined]
    return entry


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        entry: dict[str, Any] = getattr(item, "_api_report_entry", None) or {
            "test_id": item.name,
            "name": item.name,
            "short_name": item.name,
            "api_name": "Unknown",
            "base_url": "",
            "method": "GET",
            "endpoint": "",
            "expected_status": "",
            "actual_status": "N/A",
            "duration_ms": round(rep.duration * 1000, 1),
            "description": "",
            "why_important": "",
            "assertions": [],
            "request_payload": None,
            "response_preview": None,
        }
        if not entry.get("duration_ms"):
            entry["duration_ms"] = round(rep.duration * 1000, 1)
        if rep.passed:
            entry["status"] = "passed"
            entry["error_message"] = ""
        else:
            entry["status"] = "failed"
            entry["error_message"] = str(rep.longrepr)
        _COLLECTED_RESULTS.append(entry)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if not _COLLECTED_RESULTS:
        return
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_JSON.write_text(json.dumps(_COLLECTED_RESULTS, indent=2, ensure_ascii=False), encoding="utf-8")
    generate_html_report(
        results=_COLLECTED_RESULTS,
        output_path=REPORT_HTML,
        framework="Pytest + Requests (Python)",
        title="API Testing Graphical Report — Pytest",
    )
    print(f"\n[REPORT] Graphical HTML report generated: {REPORT_HTML}")
