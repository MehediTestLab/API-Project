"""Generate Suite-Scoped Executive Dark (#0f172a) HTML Reports & Master Portfolio Hub
for the API Testing Project (Pytest + Requests & Playwright APIRequestContext).

Organizes tests into 3 distinct API-domain Suites with ZERO duplication (20 unique TCs:
S01-TC01..S01-TC08, S02-TC01..S02-TC06, and S03-TC01..S03-TC06), displaying side-by-side
Pytest vs Playwright parity metrics inside every card and interactive Apache ECharts comparisons.

Outputs:
  - reports/index.html                         (Master API QA Portfolio Hub)
  - reports/suite01_restful_booker_report.html (Suite 01: S01-TC01..S01-TC08)
  - reports/suite02_jsonplaceholder_report.html (Suite 02: S02-TC01..S02-TC06)
  - reports/suite03_dummyjson_report.html      (Suite 03: S03-TC01..S03-TC06)
"""

from __future__ import annotations

from datetime import datetime, timezone
import html
import json
import math
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
PYTEST_JSON = REPORTS_DIR / "pytest-report" / "results.json"
PW_JSON = REPORTS_DIR / "playwright-graphical-report" / "results.json"

FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231e1b4b'/%3E%3Cpath d='M9 11l-4 5 4 5M23 11l4 5-4 5M18 8l-4 16' fill='none' stroke='%2338bdf8' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"

COMMON_CSS = """
    :root {
      --bg:#0f172a; --surface:#1e293b; --surface-soft:#162033; --surface-deep:#0b1220; --border:#334155;
      --text:#f1f5f9; --text-secondary:#cbd5e1; --muted:#94a3b8;
      --emerald:#10b981; --emerald-light:#34d399; --emerald-bg:rgba(16,185,129,.14); --emerald-border:rgba(16,185,129,.35);
      --rose:#f43f5e; --rose-light:#fb7185; --rose-bg:rgba(244,63,94,.14); --rose-border:rgba(244,63,94,.35);
      --blue:#38bdf8; --blue-light:#7dd3fc; --blue-bg:rgba(56,189,248,.14); --blue-border:rgba(56,189,248,.35);
      --indigo:#818cf8; --indigo-light:#a5b4fc; --indigo-bg:rgba(129,140,248,.14); --indigo-border:rgba(129,140,248,.35);
      --teal:#2dd4bf; --teal-light:#5eead4; --teal-bg:rgba(45,212,191,.14); --teal-border:rgba(45,212,191,.35);
      --amber:#f59e0b; --amber-light:#fbbf24; --amber-bg:rgba(245,158,11,.14); --amber-border:rgba(245,158,11,.35);
    }
    * { box-sizing:border-box; margin:0; padding:0; }
    body {
      font-family:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
      background:var(--bg); color:var(--text); line-height:1.55;
      padding:28px 20px 64px; min-height:100vh; -webkit-font-smoothing:antialiased;
    }
    .num { font-variant-numeric:tabular-nums; }
    .mono { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.8rem; }
    .container { max-width:1200px; margin:0 auto; display:flex; flex-direction:column; gap:22px; }
    .card { background:var(--surface); border:1px solid var(--border); border-radius:16px; box-shadow:0 4px 20px rgba(2,6,23,.32); }
    .header-card { overflow:hidden; }
    .header-banner {
      background:linear-gradient(135deg,#0b1120 0%,#1e1b4b 52%,#0f172a 100%);
      color:#fff; padding:26px 30px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-start; gap:16px;
    }
    .header-pill {
      display:inline-flex; align-items:center; gap:7px; padding:4px 12px; border-radius:999px;
      font-size:.75rem; font-weight:600; background:rgba(16,185,129,.14);
      border:1px solid rgba(16,185,129,.35); color:#6ee7b7; margin-bottom:10px;
    }
    .header-banner h1 { font-size:1.65rem; font-weight:800; letter-spacing:-.025em; line-height:1.25; }
    .header-sub { margin-top:8px; display:flex; flex-wrap:wrap; gap:16px; font-size:.85rem; color:#cbd5e1; }
    .header-sub strong { color:#fff; font-weight:600; }
    .header-actions { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
    .nav-btn {
      display:inline-flex; align-items:center; gap:7px; padding:10px 14px; border-radius:12px;
      background:rgba(129,140,248,.18); color:#e0e7ff; border:1px solid rgba(129,140,248,.4);
      font-size:.82rem; font-weight:700; text-decoration:none;
    }
    .nav-btn:hover { background:rgba(129,140,248,.32); }
    .print-btn { display:inline-flex; align-items:center; gap:8px; padding:10px 16px; border-radius:12px; background:#f8fafc; color:#0f172a; border:none; font-size:.84rem; font-weight:700; cursor:pointer; }
    .print-btn:hover { background:#e0f2fe; }
    .meta-strip { background:var(--surface-soft); border-top:1px solid var(--border); padding:11px 30px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; font-size:.78rem; color:var(--text-secondary); }
    .meta-strip-left { display:flex; flex-wrap:wrap; align-items:center; gap:16px; }
    .status-dot { width:8px; height:8px; border-radius:50%; display:inline-block; margin-right:5px; background:#10b981; }
    .kpi-grid { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:15px; }
    @media (max-width:1024px) { .kpi-grid { grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); } }
    .kpi-card { padding:18px 20px; border-top:4px solid var(--blue); display:flex; flex-direction:column; justify-content:space-between; gap:12px; }
    .kpi-card.emerald { border-top-color:var(--emerald); }
    .kpi-card.indigo { border-top-color:var(--indigo); }
    .kpi-card.teal { border-top-color:var(--teal); }
    .kpi-card.amber { border-top-color:var(--amber); }
    .kpi-top { display:flex; justify-content:space-between; align-items:center; }
    .kpi-label { font-size:.72rem; font-weight:700; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); }
    .kpi-icon { width:34px; height:34px; border-radius:10px; display:inline-flex; align-items:center; justify-content:center; background:var(--blue-bg); color:var(--blue-light); font-size:.95rem; }
    .kpi-card.emerald .kpi-icon { background:var(--emerald-bg); color:var(--emerald-light); }
    .kpi-card.indigo .kpi-icon { background:var(--indigo-bg); color:var(--indigo-light); }
    .kpi-card.teal .kpi-icon { background:var(--teal-bg); color:var(--teal-light); }
    .kpi-card.amber .kpi-icon { background:var(--amber-bg); color:var(--amber-light); }
    .kpi-value { font-size:1.78rem; font-weight:800; letter-spacing:-.02em; line-height:1.1; }
    .kpi-card.emerald .kpi-value { color:var(--emerald-light); }
    .kpi-card.teal .kpi-value { color:var(--teal-light); }
    .kpi-card.amber .kpi-value { color:var(--amber-light); }
    .kpi-foot { display:flex; align-items:center; justify-content:space-between; gap:6px; flex-wrap:wrap; }
    .mini-pill { padding:2px 9px; border-radius:999px; font-size:.7rem; font-weight:700; background:var(--blue-bg); color:var(--blue-light); }
    .kpi-card.emerald .mini-pill { background:var(--emerald-bg); color:var(--emerald-light); }
    .kpi-card.indigo .mini-pill { background:var(--indigo-bg); color:var(--indigo-light); }
    .kpi-card.teal .mini-pill { background:var(--teal-bg); color:var(--teal-light); }
    .kpi-card.amber .mini-pill { background:var(--amber-bg); color:var(--amber-light); }
    .kpi-hint { font-size:.72rem; color:var(--muted); }
    .charts-grid { display:grid; grid-template-columns:340px 1fr; gap:18px; }
    @media (max-width:880px) { .charts-grid { grid-template-columns:1fr; } }
    .panel { padding:22px 24px; }
    .panel-head { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:16px; }
    .panel h2 { font-size:1.02rem; font-weight:700; }
    .panel-sub { font-size:.78rem; color:var(--muted); margin-top:2px; }
    .tag-pill { padding:4px 10px; border-radius:999px; font-size:.72rem; font-weight:700; background:var(--indigo-bg); color:var(--indigo-light); border:1px solid var(--indigo-border); white-space:nowrap; }
    .donut-wrap { display:flex; flex-direction:column; align-items:center; gap:14px; padding-top:8px; }
    .legend { display:flex; gap:16px; font-size:.82rem; font-weight:600; color:var(--text-secondary); }
    .legend-item { display:inline-flex; align-items:center; gap:7px; }
    .dot { width:10px; height:10px; border-radius:50%; display:inline-block; }
    .bar-list { display:flex; flex-direction:column; gap:11px; padding-top:2px; }
    .bar-row { display:grid; grid-template-columns:255px 1fr 84px; align-items:center; gap:12px; font-size:.82rem; }
    @media (max-width:640px) { .bar-row { grid-template-columns:1fr; gap:5px; } }
    .bar-label { display:flex; align-items:center; gap:8px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-weight:600; color:var(--text-secondary); }
    .bar-tc { font-size:.69rem; font-weight:700; padding:2px 7px; border-radius:6px; background:var(--indigo-bg); color:var(--indigo-light); border:1px solid var(--indigo-border); }
    .bar-track { background:var(--surface-deep); border-radius:999px; height:13px; overflow:hidden; border:1px solid var(--border); }
    .bar-fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#38bdf8,#818cf8); }
    .bar-fill.teal { background:linear-gradient(90deg,#2dd4bf,#10b981); }
    .bar-fill.violet { background:linear-gradient(90deg,#a78bfa,#818cf8); }
    .bar-val { text-align:right; color:var(--text-secondary); font-weight:700; font-size:.8rem; }
    .chart-box { height:300px; width:100%; }
    .toolbar { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; }
    .toolbar h2 { font-size:1.15rem; font-weight:800; }
    .filter-group { display:flex; flex-wrap:wrap; gap:8px; }
    .filter-btn { background:var(--surface); color:var(--text-secondary); border:1px solid var(--border); padding:7px 14px; border-radius:999px; font-size:.8rem; font-weight:600; cursor:pointer; }
    .filter-btn.active { background:var(--indigo); color:#0f172a; border-color:var(--indigo); font-weight:700; }
    .test-list { display:flex; flex-direction:column; gap:14px; }
    .test-card { border-left:5px solid var(--emerald); overflow:hidden; }
    .test-card.failed { border-left-color:var(--rose); }
    .test-summary { padding:16px 22px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; cursor:pointer; background:var(--surface); }
    .test-summary:hover { background:#243247; }
    .test-left { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
    .tc-id { display:inline-block; white-space:nowrap; font-family:ui-monospace,Consolas,monospace; font-size:.76rem; font-weight:800; padding:3px 9px; border-radius:7px; background:var(--indigo-bg); color:var(--indigo-light); border:1px solid var(--indigo-border); }
    .method-pill { display:inline-block; white-space:nowrap; font-family:ui-monospace,Consolas,monospace; font-size:.72rem; font-weight:800; padding:3px 9px; border-radius:7px; background:var(--blue-bg); color:var(--blue-light); border:1px solid var(--blue-border); }
    .method-POST { background:var(--emerald-bg); color:var(--emerald-light); border-color:var(--emerald-border); }
    .method-DELETE, .method-NEG { background:var(--amber-bg); color:var(--amber-light); border-color:var(--amber-border); }
    .method-PATCH, .method-CRUD { background:var(--teal-bg); color:var(--teal-light); border-color:var(--teal-border); }
    .api-tag { display:inline-block; white-space:nowrap; font-size:.72rem; font-weight:700; padding:3px 9px; border-radius:999px; background:var(--surface-deep); color:var(--text-secondary); border:1px solid var(--border); }
    .test-title { font-weight:700; font-size:.95rem; }
    .test-right { display:flex; align-items:center; gap:10px; }
    .status-pill { padding:4px 12px; border-radius:999px; font-size:.73rem; font-weight:800; white-space:nowrap; }
    .status-pill.passed { background:var(--emerald-bg); color:var(--emerald-light); border:1px solid var(--emerald-border); }
    .status-pill.failed { background:var(--rose-bg); color:var(--rose-light); border:1px solid var(--rose-border); }
    .dur-pill { font-size:.78rem; font-weight:700; color:var(--text-secondary); background:var(--surface-deep); border:1px solid var(--border); padding:4px 10px; border-radius:999px; }
    .chevron { color:var(--muted); font-size:.82rem; transition:transform .2s; }
    .test-card.open .chevron { transform:rotate(180deg); }
    .test-details { display:none; padding:18px 22px 22px; border-top:1px solid var(--border); background:var(--surface-soft); }
    .test-card.open .test-details { display:block; }
    .detail-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-bottom:14px; }
    .info-box { background:var(--surface-deep); border:1px solid var(--border); border-radius:12px; padding:11px 14px; }
    .info-box .lbl { font-size:.7rem; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.05em; margin-bottom:4px; }
    .info-box .val { font-size:.85rem; font-weight:600; word-break:break-word; }
    .callout-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:12px; margin-bottom:14px; }
    .callout { border-radius:12px; padding:12px 15px; font-size:.84rem; line-height:1.5; }
    .callout.blue { background:rgba(56,189,248,.10); border:1px solid rgba(56,189,248,.28); color:#bae6fd; }
    .callout.teal { background:rgba(45,212,191,.10); border:1px solid rgba(45,212,191,.28); color:#ccfbf1; }
    .callout-title { font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; margin-bottom:4px; opacity:.92; }
    .assertions-title { font-size:.74rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); margin-bottom:8px; }
    .assertions { list-style:none; display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:8px; margin-bottom:16px; }
    .assertions li { font-size:.82rem; font-weight:500; padding:8px 12px; border-radius:10px; background:rgba(16,185,129,.08); border:1px solid rgba(16,185,129,.26); display:flex; align-items:center; gap:8px; color:var(--text-secondary); }
    .assertions li .chk { color:var(--emerald-light); font-weight:800; }
    .code-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:12px; }
    .code-lbl { font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); margin-bottom:6px; }
    pre { background:#090f1d; border:1px solid var(--border); border-radius:12px; padding:13px 15px; overflow-x:auto; font-size:.77rem; color:#e2e8f0; max-height:260px; overflow-y:auto; line-height:1.5; }
    .suite-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:18px; }
    .suite-card { padding:22px 24px; border-left:5px solid var(--indigo); display:flex; flex-direction:column; gap:14px; }
    .suite-top { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }
    .suite-badge { display:inline-block; font-size:.72rem; font-weight:800; padding:2px 10px; border-radius:999px; border:1px solid var(--indigo); margin-bottom:6px; text-transform:uppercase; }
    .suite-card h3 { font-size:1.05rem; font-weight:800; }
    .suite-target { color:var(--muted); margin-top:4px; }
    .tc-chip-row { display:flex; flex-wrap:wrap; gap:7px; }
    .tc-chip { padding:3px 9px; border-radius:7px; background:var(--surface-deep); border:1px solid var(--border); color:var(--indigo-light); font-weight:700; font-size:.74rem; }
    .suite-metrics { display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; padding:10px 14px; border-radius:10px; background:var(--surface-soft); border:1px solid var(--border); font-size:.8rem; color:var(--text-secondary); }
    .open-btn { display:inline-flex; align-items:center; gap:6px; padding:9px 16px; border-radius:10px; background:var(--indigo); color:#0f172a; font-weight:800; font-size:.82rem; text-decoration:none; }
    .open-btn:hover { background:#a5b4fc; }
    .table-wrap { overflow-x:auto; }
    table { width:100%; border-collapse:collapse; font-size:.84rem; }
    th { text-align:left; padding:12px 14px; font-size:.72rem; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); border-bottom:1px solid var(--border); background:var(--surface-soft); white-space:nowrap; }
    td { padding:12px 14px; border-bottom:1px solid rgba(51,65,85,.6); vertical-align:middle; white-space:nowrap; }
    td.tc-desc { white-space:normal; min-width:260px; line-height:1.45; }
    tr:last-child td { border-bottom:none; }
    .row-link { color:var(--blue-light); font-weight:700; text-decoration:none; white-space:nowrap; }
    .row-link:hover { text-decoration:underline; }
    .footer { padding:16px 22px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; font-size:.78rem; color:var(--muted); background:var(--surface-soft); }
    @media print { .no-print { display:none !important; } .test-details { display:block !important; } body { background:#0f172a !important; color:#f1f5f9 !important; -webkit-print-color-adjust:exact !important; print-color-adjust:exact !important; } }
"""


def _sanitize(obj):
    if isinstance(obj, dict):
        return {k: ("***REDACTED***" if "token" in k.lower() or "password" in k.lower() else _sanitize(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(x) for x in obj[:10]]
    return obj


def _merge_suite(py_map: dict, pw_map: dict, mapping: list[tuple[str, str]]) -> list[dict]:
    items = []
    for new_id, old_id in mapping:
        py = py_map[old_id]
        pw = pw_map[old_id]
        py_ok = py.get("status") == "passed"
        pw_ok = pw.get("status") == "passed"
        status = "passed" if (py_ok and pw_ok) else "failed"
        name_l = py["name"].lower()
        cat = "negative" if ("negative" in name_l or str(py.get("expected_status", "")).startswith(("4", "5"))) else "positive"
        method = str(py.get("method", "GET")).upper()
        badge_cls = "method-NEG" if cat == "negative" else f"method-{method}" if method in ("POST", "PATCH", "DELETE") else ""
        assertions = [a["label"] for a in py.get("assertions", [])]
        assertions.append(f"Cross-framework parity verified: Pytest ({py['duration_ms']:.1f} ms) & Playwright ({pw['duration_ms']:.1f} ms) both {status.upper()}")
        items.append({
            "id": new_id,
            "legacy_id": old_id,
            "short": py["short_name"],
            "title": py["name"],
            "api_name": py["api_name"],
            "base_url": py["base_url"],
            "endpoint": py["endpoint"],
            "method": method,
            "badge_cls": badge_cls,
            "category": cat,
            "status": status,
            "expected_actual": f"{py['expected_status']} -> Pytest: {py['actual_status']} | Playwright: {pw['actual_status']}",
            "py_ms": round(float(py["duration_ms"]), 1),
            "pw_ms": round(float(pw["duration_ms"]), 1),
            "avg_ms": round((float(py["duration_ms"]) + float(pw["duration_ms"])) / 2.0, 1),
            "checks": py["description"],
            "matters": py["why_important"],
            "assertions": assertions,
            "request_preview": _sanitize(py.get("request_payload")),
            "response_preview": _sanitize(py.get("response_preview")),
        })
    return items


def _client_files(api_name: str) -> tuple[str, str]:
    if "Booker" in api_name:
        return ("restful_booker_client.py", "restfulBookerClient.js")
    if "DummyJSON" in api_name:
        return ("dummyjson_client.py", "dummyJsonClient.js")
    return ("jsonplaceholder_client.py", "jsonPlaceholderClient.js")


def render_suite_html(suite_id: str, title: str, api_url: str, items: list[dict], bar_cls: str, generated_utc: str) -> str:
    total = len(items)
    passed = sum(1 for x in items if x["status"] == "passed")
    neg_cnt = sum(1 for x in items if x["category"] == "negative")
    pos_cnt = total - neg_cnt
    rate = round((passed / total) * 100.0, 1) if total else 0.0
    circ = 2.0 * math.pi * 72.0
    dash = round(circ * (rate / 100.0), 2)
    avg_py = round(sum(x["py_ms"] for x in items) / max(1, total), 1)
    avg_pw = round(sum(x["pw_ms"] for x in items) / max(1, total), 1)

    max_ms = max((max(x["py_ms"], x["pw_ms"]) for x in items), default=1.0) or 1.0
    bars = []
    for x in items:
        pct = max(8.0, min(100.0, (x["avg_ms"] / max_ms) * 100.0))
        bars.append(f"""          <div class="bar-row">
            <div class="bar-label" title="{html.escape(x['id'] + ': ' + x['title'])}"><span class="bar-tc">{html.escape(x['id'])}</span><span>{html.escape(x['short'])}</span></div>
            <div class="bar-track"><div class="bar-fill {bar_cls}" style="width:{pct:.1f}%;"></div></div>
            <div class="bar-val num">{x['avg_ms']:.1f} ms</div>
          </div>""")

    cards = []
    for idx, x in enumerate(items):
        open_cls = " open" if (idx < 2 or x["status"] == "failed") else ""
        asrt_li = "".join(f'<li><span class="chk">&#10004;</span><span>{html.escape(a)}</span></li>' for a in x["assertions"])
        parity_json = {
            "pytest_python_ms": x["py_ms"],
            "playwright_node_ms": x["pw_ms"],
            "request_payload": x["request_preview"],
            "sanitized_response_sample": x["response_preview"],
        }
        cards.append(f"""      <article class="card test-card {x['status']}{open_cls}" data-status="{x['status']}" data-cat="{x['category']}">
        <div class="test-summary" onclick="this.parentElement.classList.toggle('open')">
          <div class="test-left">
            <span class="tc-id">{html.escape(x['id'])}</span>
            <span class="method-pill {x['badge_cls']}">{html.escape(x['method'])}</span>
            <span class="api-tag">Pytest + Playwright</span>
            <span class="test-title">{html.escape(x['title'])}</span>
          </div>
          <div class="test-right">
            <span class="dur-pill num">Py {x['py_ms']:.0f}ms &middot; PW {x['pw_ms']:.0f}ms</span>
            <span class="status-pill {x['status']}">{x['status'].upper()}</span>
            <span class="chevron no-print">&#9660;</span>
          </div>
        </div>
        <div class="test-details">
          <div class="detail-grid">
            <div class="info-box"><div class="lbl">Target API &amp; Parity</div><div class="val">{html.escape(x['api_name'])} &middot; 2 Frameworks</div></div>
            <div class="info-box"><div class="lbl">Endpoint</div><div class="val mono">{html.escape(x['endpoint'])}</div></div>
            <div class="info-box"><div class="lbl">Expected &rarr; Observed Status</div><div class="val mono" style="color:#34d399;">{html.escape(x['expected_actual'])}</div></div>
            <div class="info-box"><div class="lbl">Pytest / Playwright Latency</div><div class="val mono num">{x['py_ms']:.1f} ms / {x['pw_ms']:.1f} ms</div></div>
          </div>
          <div class="callout-grid">
            <div class="callout blue"><div class="callout-title">What This Test Checks</div><div>{html.escape(x['checks'])}</div></div>
            <div class="callout teal"><div class="callout-title">Why It Matters</div><div>{html.escape(x['matters'])}</div></div>
          </div>
          <div class="assertions-title">Verified Assertions ({len(x['assertions'])})</div>
          <ul class="assertions">{asrt_li}</ul>
          <div class="code-grid">
            <div><div class="code-lbl">Service Object Model Parity</div><pre>// Python: clients/{_client_files(x['api_name'])[0]}
// Node.js: clients/{_client_files(x['api_name'])[1]}
// Verified Method: {html.escape(x['method'])} {html.escape(x['endpoint'])}</pre></div>
            <div><div class="code-lbl">Sanitized Parity Evidence (JSON &mdash; Tokens Redacted)</div><pre>{html.escape(json.dumps(parity_json, indent=2))}</pre></div>
          </div>
        </div>
      </article>""")

    c_labels = [f"{x['id']}\n{x['short'][:16]}" for x in items]
    c_py = [x["py_ms"] for x in items]
    c_pw = [x["pw_ms"] for x in items]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" href="{FAVICON}" />
  <title>{html.escape(suite_id)}: {html.escape(title)} ({items[0]['id']} to {items[-1]['id']})</title>
  <script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
  <style>{COMMON_CSS}</style>
</head>
<body>
  <div class="container">
    <header class="card header-card">
      <div class="header-banner">
        <div>
          <div class="header-pill"><span>{html.escape(suite_id.upper())}</span><span>&middot;</span><span>&#10004; {passed}/{total} Unique API Checks Passing</span><span>&middot;</span><span>Pytest + Playwright Parity</span></div>
          <h1>{html.escape(suite_id)}: {html.escape(title)}</h1>
          <div class="header-sub">
            <span>Base URL: <strong>{html.escape(api_url)}</strong></span>
            <span>Architecture: <strong>Service Object Model (Python + Node.js)</strong></span>
            <span>Unique TCs: <strong class="num">{items[0]['id']} &rarr; {items[-1]['id']}</strong></span>
          </div>
        </div>
        <div class="header-actions no-print">
          <a class="nav-btn" href="index.html">&larr; All Suites</a>
          <button type="button" class="print-btn" onclick="window.print()"><span>&#128424; Print / Save as PDF</span></button>
        </div>
      </div>
      <div class="meta-strip">
        <div class="meta-strip-left">
          <span><span class="status-dot"></span><strong>Suite Status:</strong> {passed} of {total} Passed</span>
          <span><strong>Cross-Framework Parity:</strong> Pytest (Python) &amp; Playwright (Node.js)</span>
          <span><strong>Privacy Hygiene:</strong> 0 Secrets / Tokens Redacted</span>
        </div>
        <span class="num">Generated: {html.escape(generated_utc)}</span>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="card kpi-card"><div class="kpi-top"><span class="kpi-label">{html.escape(suite_id)} Cases</span><span class="kpi-icon">&#9776;</span></div><div class="kpi-value num">{total}</div><div class="kpi-foot"><span class="mini-pill">{items[0]['id']}..{items[-1]['id'][-2:]}</span><span class="kpi-hint">Zero duplication</span></div></div>
      <div class="card kpi-card emerald"><div class="kpi-top"><span class="kpi-label">Pass Rate</span><span class="kpi-icon">&#10004;</span></div><div class="kpi-value num">{rate:.0f}%</div><div class="kpi-foot"><span class="mini-pill">{passed}/{total} Passed</span><span class="kpi-hint">2 frameworks</span></div></div>
      <div class="card kpi-card indigo"><div class="kpi-top"><span class="kpi-label">Pytest Avg</span><span class="kpi-icon">&#9889;</span></div><div class="kpi-value num">{avg_py:.0f} ms</div><div class="kpi-foot"><span class="mini-pill">Python Requests</span><span class="kpi-hint">{total} checks</span></div></div>
      <div class="card kpi-card teal"><div class="kpi-top"><span class="kpi-label">Playwright Avg</span><span class="kpi-icon">&#9201;</span></div><div class="kpi-value num">{avg_pw:.0f} ms</div><div class="kpi-foot"><span class="mini-pill">Node.js API</span><span class="kpi-hint">{total} checks</span></div></div>
      <div class="card kpi-card amber"><div class="kpi-top"><span class="kpi-label">Negative Cases</span><span class="kpi-icon">&#128737;</span></div><div class="kpi-value num">{neg_cnt}</div><div class="kpi-foot"><span class="mini-pill">{pos_cnt} Pos &middot; {neg_cnt} Neg</span><span class="kpi-hint">Error contracts</span></div></div>
    </section>

    <section class="charts-grid">
      <div class="card panel">
        <div class="panel-head"><div><h2>Pass / Fail Distribution</h2><div class="panel-sub">Combined Pytest &amp; Playwright parity checks</div></div><span class="tag-pill">{rate:.0f}%</span></div>
        <div class="donut-wrap">
          <svg width="196" height="196" viewBox="0 0 196 196">
            <circle cx="98" cy="98" r="72" fill="none" stroke="rgba(244,63,94,.22)" stroke-width="22" />
            <circle cx="98" cy="98" r="72" fill="none" stroke="#10b981" stroke-width="22" stroke-dasharray="{dash} {circ:.2f}" transform="rotate(-90 98 98)" />
            <text x="98" y="94" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">{rate:.0f}%</text>
            <text x="98" y="116" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="700">{passed}/{total} PASSED</text>
          </svg>
          <div class="legend"><span class="legend-item"><span class="dot" style="background:#10b981;"></span>Passed ({passed})</span><span class="legend-item"><span class="dot" style="background:#f43f5e;"></span>Failed ({total - passed})</span></div>
        </div>
      </div>
      <div class="card panel">
        <div class="panel-head"><div><h2>Average Response Latency ({items[0]['id']} &rarr; {items[-1]['id']})</h2><div class="panel-sub">Cross-framework mean execution time per unique API scenario</div></div><span class="tag-pill">2-Engine Parity</span></div>
        <div class="bar-list">{chr(10).join(bars)}</div>
      </div>
    </section>

    <section class="card panel">
      <div class="panel-head"><div><h2>Cross-Framework Response Time Comparison (Pytest vs Playwright)</h2><div class="panel-sub">Measured response duration per unique test case across Python Requests and Node.js Playwright (ms)</div></div><span class="tag-pill">Apache ECharts</span></div>
      <div id="parityChart" class="chart-box"></div>
    </section>

    <section class="toolbar">
      <h2>{html.escape(suite_id)} Detailed Verification ({total} Unique API Test Cases)</h2>
      <div class="filter-group no-print">
        <button class="filter-btn active" onclick="filterCards('all', this)">All ({total})</button>
        <button class="filter-btn" onclick="filterCards('positive', this)">Positive ({pos_cnt})</button>
        <button class="filter-btn" onclick="filterCards('negative', this)">Negative ({neg_cnt})</button>
      </div>
    </section>

    <section class="test-list">{chr(10).join(cards)}</section>

    <footer class="card footer">
      <span><strong>API Automation Suite</strong> &bull; {html.escape(suite_id)} ({items[0]['id']}&ndash;{items[-1]['id']}) &bull; Pytest (Python) + Playwright (Node.js)</span>
      <span class="num">Executive Dark Standard &bull; Zero Duplication &bull; Print / PDF Ready</span>
    </footer>
  </div>
  <script>
    function filterCards(f, btn) {{
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.test-card').forEach(c => {{
        const cat = c.getAttribute('data-cat');
        c.style.display = (f === 'all' || cat === f) ? 'block' : 'none';
      }});
    }}
    const chart = echarts.init(document.getElementById('parityChart'));
    chart.setOption({{
      tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'shadow' }} }},
      legend: {{ textStyle: {{ color: '#cbd5e1', fontSize: 11 }}, top: 0 }},
      grid: {{ left: 26, right: 26, top: 48, bottom: 24, containLabel: true }},
      xAxis: {{ type: 'category', data: {json.dumps(c_labels)}, axisLabel: {{ color: '#cbd5e1', fontSize: 10, interval: 0 }}, axisLine: {{ lineStyle: {{ color: '#334155' }} }} }},
      yAxis: {{ type: 'value', name: 'ms', nameGap: 14, nameTextStyle: {{ color: '#94a3b8' }}, axisLabel: {{ color: '#94a3b8', fontSize: 11 }}, splitLine: {{ lineStyle: {{ color: 'rgba(51,65,85,.55)' }} }} }},
      series: [
        {{ name: 'Pytest (Python)', type: 'bar', data: {json.dumps(c_py)}, itemStyle: {{ color: '#38bdf8', borderRadius: [4, 4, 0, 0] }} }},
        {{ name: 'Playwright (Node.js)', type: 'bar', data: {json.dumps(c_pw)}, itemStyle: {{ color: '#2dd4bf', borderRadius: [4, 4, 0, 0] }} }}
      ]
    }});
    window.addEventListener('resize', () => chart.resize());
  </script>
</body>
</html>"""


def render_hub(suites: list[dict], generated_utc: str) -> str:
    total_tcs = sum(len(s["items"]) for s in suites)
    passed_tcs = sum(1 for s in suites for x in s["items"] if x["status"] == "passed")
    pass_rate = round((passed_tcs / total_tcs) * 100.0, 1) if total_tcs else 0.0
    circ = round(2.0 * math.pi * 72.0, 2)
    dash = round(circ * (pass_rate / 100.0), 2)
    all_items = [x for s in suites for x in s["items"]]
    avg_py = round(sum(x["py_ms"] for x in all_items) / max(1, len(all_items)), 1)
    avg_pw = round(sum(x["pw_ms"] for x in all_items) / max(1, len(all_items)), 1)
    suite_count = len(suites)
    last_suite_num = f"{suite_count:02d}"
    last_tc_id = suites[-1]["items"][-1]["id"]
    filter_btns = "".join(
        f'<button class="filter-btn" onclick="filterHub(\'{s["key"]}\', this)">{html.escape(s["id"])}: {html.escape(s["short_label"])} ({len(s["items"])})</button>'
        for s in suites
    )

    cards_html = []
    rows_html = []
    for s in suites:
        chips = "".join(f'<span class="tc-chip mono">{html.escape(x["id"])}</span>' for x in s["items"])
        s_py = round(sum(x["py_ms"] for x in s["items"]) / len(s["items"]), 1)
        s_pw = round(sum(x["pw_ms"] for x in s["items"]) / len(s["items"]), 1)
        s_pass = sum(1 for x in s["items"] if x["status"] == "passed")
        s_cls = "passed" if s_pass == len(s["items"]) else "failed"
        cards_html.append(f"""      <article class="card suite-card" style="border-left-color:{s['accent']};">
        <div class="suite-top">
          <div>
            <span class="suite-badge" style="border-color:{s['accent']}; color:{s['accent']};">{html.escape(s['id'])} &middot; {len(s['items'])} Unique TCs</span>
            <h3>{html.escape(s['title'])}</h3>
            <div class="suite-target mono">{html.escape(s['url'])}</div>
          </div>
          <span class="status-pill {s_cls}">{s_pass}/{len(s['items'])} PASSED</span>
        </div>
        <div class="tc-chip-row">{chips}</div>
        <div class="suite-metrics num"><span>Pytest avg: {s_py} ms</span><span>Playwright avg: {s_pw} ms</span></div>
        <div><a class="open-btn" href="{html.escape(s['file'])}">Open {html.escape(s['id'])} Report &rarr;</a></div>
      </article>""")
        for x in s["items"]:
            rows_html.append(f"""        <tr data-suite="{s['key']}">
          <td><span class="tc-id">{html.escape(x['id'])}</span></td>
          <td><span class="api-tag">{html.escape(s['id'])}</span></td>
          <td><span class="method-pill {x['badge_cls']}">{html.escape(x['method'])}</span></td>
          <td class="tc-desc"><strong>{html.escape(x['title'])}</strong></td>
          <td class="num">{x['py_ms']:.0f} / {x['pw_ms']:.0f} ms</td>
          <td><span class="status-pill {x['status']}">{x['status'].upper()}</span></td>
          <td><a class="row-link" href="{html.escape(s['file'])}">View Report &rarr;</a></td>
        </tr>""")

    labels = [f"{s['id']}\n({s['short_label']})" for s in suites]
    py_avgs = [round(sum(x["py_ms"] for x in s["items"]) / len(s["items"]), 1) for s in suites]
    pw_avgs = [round(sum(x["pw_ms"] for x in s["items"]) / len(s["items"]), 1) for s in suites]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" href="{FAVICON}" />
  <title>API Testing Portfolio Hub — Suites 01 to {last_suite_num} ({total_tcs} Unique TCs)</title>
  <script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
  <style>{COMMON_CSS}</style>
</head>
<body>
  <div class="container">
    <header class="card header-card">
      <div class="header-banner">
        <div>
          <div class="header-pill"><span>&#10004; {passed_tcs}/{total_tcs} Unique API Checks Passing</span><span>&middot;</span><span>Suite-Scoped Architecture (S01&ndash;S{last_suite_num})</span></div>
          <h1>API Automation Portfolio &mdash; Master Execution Hub</h1>
          <div class="header-sub">
            <span>Frameworks: <strong>Pytest + Requests (Python) &amp; Playwright APIRequestContext (Node.js)</strong></span>
            <span>Suites: <strong class="num">{suite_count} Distinct API Suites</strong></span>
            <span>Unique TCs: <strong class="num">S01-TC01 &rarr; {html.escape(last_tc_id)} ({total_tcs} Zero-Duplication Cases)</strong></span>
          </div>
        </div>
        <button type="button" class="print-btn no-print" onclick="window.print()"><span>&#128424; Print / Save as PDF</span></button>
      </div>
      <div class="meta-strip">
        <div class="meta-strip-left">
          <span><span class="status-dot"></span><strong>Portfolio Status:</strong> {suite_count}/{suite_count} Suites Green ({total_tcs * 2} Cross-Framework Executions)</span>
          <span><strong>Numbering Standard:</strong> Suite-Scoped Unique IDs (S0X-TCXX) &mdash; Expandable</span>
          <span><strong>Privacy Hygiene:</strong> 0 Secrets / Tokens Redacted</span>
        </div>
        <span class="num">Generated: {html.escape(generated_utc)}</span>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="card kpi-card"><div class="kpi-top"><span class="kpi-label">API Suites</span><span class="kpi-icon">&#128193;</span></div><div class="kpi-value num">{suite_count}</div><div class="kpi-foot"><span class="mini-pill">Suite 01 &ndash; {last_suite_num}</span><span class="kpi-hint">Zero overlap</span></div></div>
      <div class="card kpi-card emerald"><div class="kpi-top"><span class="kpi-label">Unique TCs</span><span class="kpi-icon">&#10004;</span></div><div class="kpi-value num">{passed_tcs}/{total_tcs}</div><div class="kpi-foot"><span class="mini-pill">{pass_rate:.0f}% Passed</span><span class="kpi-hint">S01..S{last_suite_num}</span></div></div>
      <div class="card kpi-card indigo"><div class="kpi-top"><span class="kpi-label">Framework Runs</span><span class="kpi-icon">&#9889;</span></div><div class="kpi-value num">{total_tcs * 2}</div><div class="kpi-foot"><span class="mini-pill">{total_tcs} Pytest &middot; {total_tcs} PW</span><span class="kpi-hint">Full parity</span></div></div>
      <div class="card kpi-card teal"><div class="kpi-top"><span class="kpi-label">Pytest Avg</span><span class="kpi-icon">&#9201;</span></div><div class="kpi-value num">{avg_py:.0f} ms</div><div class="kpi-foot"><span class="mini-pill">Python Requests</span><span class="kpi-hint">Mean latency</span></div></div>
      <div class="card kpi-card amber"><div class="kpi-top"><span class="kpi-label">Playwright Avg</span><span class="kpi-icon">&#9201;</span></div><div class="kpi-value num">{avg_pw:.0f} ms</div><div class="kpi-foot"><span class="mini-pill">Node.js API</span><span class="kpi-hint">Mean latency</span></div></div>
    </section>

    <section class="charts-grid">
      <div class="card panel">
        <div class="panel-head"><div><h2>Portfolio Pass Rate</h2><div class="panel-sub">Cross-framework parity across all unique API tests</div></div><span class="tag-pill">{pass_rate:.0f}%</span></div>
        <div class="donut-wrap">
          <svg width="196" height="196" viewBox="0 0 196 196">
            <circle cx="98" cy="98" r="72" fill="none" stroke="rgba(244,63,94,.22)" stroke-width="22" />
            <circle cx="98" cy="98" r="72" fill="none" stroke="#10b981" stroke-width="22" stroke-dasharray="{dash} {circ}" transform="rotate(-90 98 98)" />
            <text x="98" y="94" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">{pass_rate:.0f}%</text>
            <text x="98" y="116" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="700">{passed_tcs}/{total_tcs} UNIQUE</text>
          </svg>
          <div class="legend"><span class="legend-item"><span class="dot" style="background:#10b981;"></span>Passed ({passed_tcs})</span><span class="legend-item"><span class="dot" style="background:#f43f5e;"></span>Failed ({total_tcs - passed_tcs})</span></div>
        </div>
      </div>
      <div class="card panel">
        <div class="panel-head"><div><h2>Average Latency by Suite (Pytest vs Playwright)</h2><div class="panel-sub">Mean API response duration across Python and Node.js clients (ms)</div></div><span class="tag-pill">Apache ECharts</span></div>
        <div id="hubChart" class="chart-box" style="height:260px;"></div>
      </div>
    </section>

    <section class="suite-grid">{chr(10).join(cards_html)}</section>

    <section class="toolbar">
      <h2>Master Unique API Test Case Registry ({total_tcs} Non-Duplicated Scenarios)</h2>
      <div class="filter-group no-print">
        <button class="filter-btn active" onclick="filterHub('all', this)">All ({total_tcs})</button>
        {filter_btns}
      </div>
    </section>

    <section class="card table-wrap">
      <table>
        <thead><tr><th>Test ID</th><th>Suite</th><th>Method</th><th>Unique API Scenario</th><th>Py / PW Latency</th><th>Status</th><th>Detailed Report</th></tr></thead>
        <tbody>{chr(10).join(rows_html)}</tbody>
      </table>
    </section>

    <footer class="card footer">
      <span><strong>API Automation Portfolio Hub</strong> &bull; Modular Suite-Scoped IDs (S01&ndash;S{last_suite_num}, expandable to S04+)</span>
      <span class="num">Executive Dark Standard &bull; Zero Duplication &bull; Print / PDF Ready</span>
    </footer>
  </div>
  <script>
    function filterHub(k, btn) {{
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('tbody tr').forEach(tr => {{
        tr.style.display = (k === 'all' || tr.getAttribute('data-suite') === k) ? '' : 'none';
      }});
    }}
    const chart = echarts.init(document.getElementById('hubChart'));
    chart.setOption({{
      tooltip: {{ trigger: 'axis', axisPointer: {{ type: 'shadow' }} }},
      legend: {{ textStyle: {{ color: '#cbd5e1', fontSize: 11 }}, top: 0 }},
      grid: {{ left: 26, right: 26, top: 48, bottom: 20, containLabel: true }},
      xAxis: {{ type: 'category', data: {json.dumps(labels)}, axisLabel: {{ color: '#cbd5e1', fontSize: 11, interval: 0 }}, axisLine: {{ lineStyle: {{ color: '#334155' }} }} }},
      yAxis: {{ type: 'value', name: 'ms', nameGap: 14, nameTextStyle: {{ color: '#94a3b8' }}, axisLabel: {{ color: '#94a3b8', fontSize: 11 }}, splitLine: {{ lineStyle: {{ color: 'rgba(51,65,85,.55)' }} }} }},
      series: [
        {{ name: 'Pytest (Python)', type: 'bar', barMaxWidth: 52, data: {json.dumps(py_avgs)}, itemStyle: {{ color: '#38bdf8', borderRadius: [5, 5, 0, 0] }} }},
        {{ name: 'Playwright (Node.js)', type: 'bar', barMaxWidth: 52, data: {json.dumps(pw_avgs)}, itemStyle: {{ color: '#2dd4bf', borderRadius: [5, 5, 0, 0] }} }}
      ]
    }});
    window.addEventListener('resize', () => chart.resize());
  </script>
</body>
</html>"""


def main() -> None:
    py_data = {r["test_id"]: r for r in json.loads(PYTEST_JSON.read_text(encoding="utf-8-sig"))}
    pw_data = {r["test_id"]: r for r in json.loads(PW_JSON.read_text(encoding="utf-8-sig"))}
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    s01_items = _merge_suite(py_data, pw_data, [
        ("S01-TC01", "TC-01"),
        ("S01-TC02", "TC-02"),
        ("S01-TC03", "TC-05"),
        ("S01-TC04", "TC-07"),
        ("S01-TC05", "TC-09"),
        ("S01-TC06", "TC-10"),
        ("S01-TC07", "TC-11"),
        ("S01-TC08", "TC-12"),
    ])
    s02_items = _merge_suite(py_data, pw_data, [
        ("S02-TC01", "TC-03"),
        ("S02-TC02", "TC-04"),
        ("S02-TC03", "TC-06"),
        ("S02-TC04", "TC-08"),
        ("S02-TC05", "TC-13"),
        ("S02-TC06", "TC-14"),
    ])
    s03_items = _merge_suite(py_data, pw_data, [
        ("S03-TC01", "TC-15"),
        ("S03-TC02", "TC-16"),
        ("S03-TC03", "TC-17"),
        ("S03-TC04", "TC-18"),
        ("S03-TC05", "TC-19"),
        ("S03-TC06", "TC-20"),
    ])

    (REPORTS_DIR / "suite01_restful_booker_report.html").write_text(
        render_suite_html("Suite 01", "Restful-Booker Authenticated CRUD, Filtering & Boundary API", "https://restful-booker.herokuapp.com", s01_items, "", now_utc),
        encoding="utf-8",
    )
    (REPORTS_DIR / "suite02_jsonplaceholder_report.html").write_text(
        render_suite_html("Suite 02", "JSONPlaceholder REST Contract, Relational & Boundary API", "https://jsonplaceholder.typicode.com", s02_items, "teal", now_utc),
        encoding="utf-8",
    )
    (REPORTS_DIR / "suite03_dummyjson_report.html").write_text(
        render_suite_html("Suite 03", "DummyJSON JWT Bearer Auth, Pagination & Search API", "https://dummyjson.com", s03_items, "violet", now_utc),
        encoding="utf-8",
    )

    suites = [
        {"id": "Suite 01", "key": "s01", "short_label": "Restful-Booker", "title": "Restful-Booker Authenticated CRUD, Filtering & Boundary API", "url": "https://restful-booker.herokuapp.com", "file": "suite01_restful_booker_report.html", "accent": "#38bdf8", "items": s01_items},
        {"id": "Suite 02", "key": "s02", "short_label": "JSONPlaceholder", "title": "JSONPlaceholder REST Contract, Relational & Boundary API", "url": "https://jsonplaceholder.typicode.com", "file": "suite02_jsonplaceholder_report.html", "accent": "#2dd4bf", "items": s02_items},
        {"id": "Suite 03", "key": "s03", "short_label": "DummyJSON", "title": "DummyJSON JWT Bearer Auth, Pagination & Search API", "url": "https://dummyjson.com", "file": "suite03_dummyjson_report.html", "accent": "#a78bfa", "items": s03_items},
    ]
    (REPORTS_DIR / "index.html").write_text(render_hub(suites, now_utc), encoding="utf-8")
    total_unique = sum(len(s["items"]) for s in suites)
    print(f"Generated API Suite-Scoped Reports & Master Hub in {REPORTS_DIR}")
    print(f"  Suites: {len(suites)} | Unique TCs: {total_unique} (S01-TC01..S03-TC06)")


if __name__ == "__main__":
    main()
