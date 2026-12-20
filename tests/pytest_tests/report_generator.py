"""Self-contained Graphical HTML Report Generator for API Test Results.

Generates a professional, offline-ready HTML dashboard with SVG charts
(Pass/Fail Donut Chart, Response Time Bar Chart, Per-API Breakdown),
interactive filters, and expandable request/response/error details.
"""

from __future__ import annotations

import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any
from jinja2 import Template

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ title }}</title>
  <style>
    :root {
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-2: #273449;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --pass: #22c55e;
      --pass-bg: rgba(34, 197, 94, 0.14);
      --fail: #ef4444;
      --fail-bg: rgba(239, 68, 68, 0.15);
      --accent: #38bdf8;
      --accent-2: #818cf8;
      --warn: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: linear-gradient(180deg, #0b1220 0%, #0f172a 100%);
      color: var(--text);
      line-height: 1.55;
      padding: 28px 20px 60px;
      min-height: 100vh;
    }
    .container { max-width: 1180px; margin: 0 auto; }

    /* Header */
    .header {
      background: linear-gradient(135deg, #1e293b 0%, #172554 100%);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 26px 30px;
      margin-bottom: 24px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
    }
    .header h1 { font-size: 1.65rem; font-weight: 700; letter-spacing: -0.02em; }
    .header .subtitle { color: var(--muted); font-size: 0.92rem; margin-top: 4px; }
    .meta-badges { display: flex; flex-wrap: wrap; gap: 10px; }
    .badge {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 6px 12px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
      background: rgba(56, 189, 248, 0.14); color: var(--accent);
      border: 1px solid rgba(56, 189, 248, 0.3);
    }
    .badge.neutral { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border-color: rgba(148, 163, 184, 0.25); }

    /* KPI Grid */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .kpi-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px 22px;
      position: relative;
      overflow: hidden;
    }
    .kpi-card::before {
      content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px;
      background: var(--accent);
    }
    .kpi-card.pass::before { background: var(--pass); }
    .kpi-card.fail::before { background: var(--fail); }
    .kpi-card.rate::before { background: var(--accent-2); }
    .kpi-label { font-size: 0.82rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600; }
    .kpi-value { font-size: 2.1rem; font-weight: 800; margin-top: 6px; }
    .kpi-sub { font-size: 0.8rem; color: var(--muted); margin-top: 2px; }
    .kpi-card.pass .kpi-value { color: var(--pass); }
    .kpi-card.fail .kpi-value { color: var(--fail); }

    /* Charts Grid */
    .charts-grid {
      display: grid;
      grid-template-columns: 320px 1fr;
      gap: 18px;
      margin-bottom: 24px;
    }
    @media (max-width: 860px) { .charts-grid { grid-template-columns: 1fr; } }
    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 22px;
    }
    .panel h2 {
      font-size: 1rem; font-weight: 700; margin-bottom: 16px;
      display: flex; align-items: center; justify-content: space-between;
    }
    .donut-wrap { display: flex; flex-direction: column; align-items: center; gap: 14px; }
    .legend { display: flex; gap: 18px; font-size: 0.85rem; }
    .legend-item { display: inline-flex; align-items: center; gap: 6px; color: #cbd5e1; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

    /* Bar chart */
    .bar-list { display: flex; flex-direction: column; gap: 14px; }
    .bar-row { display: grid; grid-template-columns: 205px 1fr 78px; align-items: center; gap: 12px; font-size: 0.86rem; }
    @media (max-width: 600px) { .bar-row { grid-template-columns: 1fr; gap: 4px; } }
    .bar-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: #e2e8f0; font-weight: 500; }
    .bar-track { background: #0f172a; border-radius: 999px; height: 14px; overflow: hidden; border: 1px solid var(--border); }
    .bar-fill { height: 100%; border-radius: 999px; transition: width 0.5s ease; }
    .bar-fill.pass { background: linear-gradient(90deg, #38bdf8, #22c55e); }
    .bar-fill.fail { background: linear-gradient(90deg, #f97316, #ef4444); }
    .bar-val { text-align: right; font-variant-numeric: tabular-nums; color: var(--muted); font-weight: 600; }

    /* Per-API Breakdown */
    .api-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .api-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px 20px;
    }
    .api-card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
    .api-name { font-weight: 700; font-size: 1rem; }
    .api-url { font-size: 0.78rem; color: var(--muted); word-break: break-all; margin-bottom: 10px; }
    .progress-track { height: 8px; background: #0f172a; border-radius: 999px; overflow: hidden; margin: 10px 0 8px; }
    .progress-fill { height: 100%; background: var(--pass); border-radius: 999px; }
    .api-stats { display: flex; justify-content: space-between; font-size: 0.82rem; color: var(--muted); }

    /* Filters */
    .toolbar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; margin-bottom: 14px;
    }
    .toolbar h2 { font-size: 1.15rem; font-weight: 700; }
    .filter-group { display: flex; flex-wrap: wrap; gap: 8px; }
    .filter-btn {
      background: var(--surface); color: #cbd5e1; border: 1px solid var(--border);
      padding: 6px 14px; border-radius: 8px; font-size: 0.82rem; font-weight: 600;
      cursor: pointer; transition: all 0.15s ease;
    }
    .filter-btn:hover { border-color: var(--accent); color: #fff; }
    .filter-btn.active { background: var(--accent); color: #0f172a; border-color: var(--accent); }

    /* Test Case Cards */
    .test-list { display: flex; flex-direction: column; gap: 14px; }
    .test-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--pass);
      border-radius: 12px;
      overflow: hidden;
    }
    .test-card.failed { border-left-color: var(--fail); }
    .test-summary {
      padding: 16px 20px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; cursor: pointer; user-select: none;
    }
    .test-summary:hover { background: rgba(255, 255, 255, 0.02); }
    .test-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .tc-id {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.78rem; font-weight: 700; padding: 3px 8px; border-radius: 6px;
      background: #0f172a; color: var(--accent); border: 1px solid var(--border);
    }
    .method-pill {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.74rem; font-weight: 800; padding: 3px 8px; border-radius: 6px;
    }
    .method-GET { background: rgba(56, 189, 248, 0.16); color: #38bdf8; }
    .method-POST { background: rgba(168, 85, 247, 0.18); color: #c084fc; }
    .method-PUT { background: rgba(245, 158, 11, 0.18); color: #fbbf24; }
    .method-DELETE { background: rgba(239, 68, 68, 0.18); color: #f87171; }
    .test-title { font-weight: 650; font-size: 0.98rem; }
    .test-right { display: flex; align-items: center; gap: 10px; }
    .status-pill {
      padding: 4px 11px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; letter-spacing: 0.04em;
    }
    .status-pill.passed { background: var(--pass-bg); color: var(--pass); border: 1px solid rgba(34, 197, 94, 0.35); }
    .status-pill.failed { background: var(--fail-bg); color: var(--fail); border: 1px solid rgba(239, 68, 68, 0.4); }
    .dur-pill { font-size: 0.8rem; color: var(--muted); font-variant-numeric: tabular-nums; }
    .chevron { color: var(--muted); font-size: 0.85rem; transition: transform 0.2s; }
    .test-card.open .chevron { transform: rotate(180deg); }

    .test-details {
      display: none;
      padding: 0 20px 20px;
      border-top: 1px solid var(--border);
      background: #172033;
    }
    .test-card.open .test-details { display: block; }
    .detail-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 12px; margin: 16px 0;
    }
    .info-box {
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 10px; padding: 12px 14px;
    }
    .info-box .lbl { font-size: 0.74rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .info-box .val { font-size: 0.88rem; word-break: break-word; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.82rem; }
    .why-box {
      background: rgba(56, 189, 248, 0.07); border: 1px solid rgba(56, 189, 248, 0.22);
      border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; font-size: 0.88rem;
    }
    .assertions { list-style: none; display: flex; flex-direction: column; gap: 6px; margin-bottom: 14px; }
    .assertions li {
      font-size: 0.85rem; padding: 7px 10px; border-radius: 8px;
      background: var(--surface); border: 1px solid var(--border);
      display: flex; align-items: center; gap: 8px;
    }
    .code-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }
    pre {
      background: #0b1220; border: 1px solid var(--border); border-radius: 10px;
      padding: 12px 14px; overflow-x: auto; font-size: 0.78rem; color: #e2e8f0;
      max-height: 280px; overflow-y: auto;
    }
    .error-box {
      background: var(--fail-bg); border: 1px solid rgba(239, 68, 68, 0.45);
      color: #fecaca; border-radius: 10px; padding: 12px 14px; margin-top: 14px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.8rem;
      white-space: pre-wrap;
    }
    .footer {
      text-align: center; color: var(--muted); font-size: 0.8rem; margin-top: 34px;
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1>{{ title }}</h1>
        <div class="subtitle">Automated REST API Verification &bull; Restful-Booker &amp; JSONPlaceholder</div>
      </div>
      <div class="meta-badges">
        <span class="badge">{{ framework }}</span>
        <span class="badge neutral">Run: {{ generated_at }}</span>
        <span class="badge neutral">Duration: {{ total_duration_ms }} ms</span>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Total Test Cases</div>
        <div class="kpi-value">{{ total }}</div>
        <div class="kpi-sub">Across {{ apis | length }} REST APIs</div>
      </div>
      <div class="kpi-card pass">
        <div class="kpi-label">Passed</div>
        <div class="kpi-value">{{ passed }}</div>
        <div class="kpi-sub">All assertions satisfied</div>
      </div>
      <div class="kpi-card fail">
        <div class="kpi-label">Failed</div>
        <div class="kpi-value">{{ failed }}</div>
        <div class="kpi-sub">{% if failed == 0 %}Zero defects detected{% else %}Needs investigation{% endif %}</div>
      </div>
      <div class="kpi-card rate">
        <div class="kpi-label">Pass Rate</div>
        <div class="kpi-value">{{ pass_rate }}%</div>
        <div class="kpi-sub">Avg response: {{ avg_duration_ms }} ms</div>
      </div>
    </div>

    <div class="charts-grid">
      <div class="panel">
        <h2>Pass / Fail Distribution</h2>
        <div class="donut-wrap">
          <svg width="190" height="190" viewBox="0 0 190 190" aria-label="Pass/Fail Donut Chart">
            <circle cx="95" cy="95" r="70" fill="none" stroke="#ef4444" stroke-width="22" />
            <circle cx="95" cy="95" r="70" fill="none" stroke="#22c55e" stroke-width="22"
              stroke-dasharray="{{ pass_arc }} {{ circumference }}"
              transform="rotate(-90 95 95)"
              stroke-linecap="butt" />
            <text x="95" y="92" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">{{ pass_rate }}%</text>
            <text x="95" y="114" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="600">{{ passed }}/{{ total }} PASSED</text>
          </svg>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:#22c55e;"></span>Passed ({{ passed }})</span>
            <span class="legend-item"><span class="dot" style="background:#ef4444;"></span>Failed ({{ failed }})</span>
          </div>
        </div>
      </div>

      <div class="panel">
        <h2>Response Time by Test Case <span style="font-size:0.78rem;color:var(--muted);font-weight:500;">Lower is faster</span></h2>
        <div class="bar-list">
          {% for tc in results %}
          <div class="bar-row">
            <div class="bar-label" title="{{ tc.test_id }}: {{ tc.name }}">{{ tc.test_id }} &bull; {{ tc.short_name }}</div>
            <div class="bar-track">
              <div class="bar-fill {{ tc.status }}" style="width: {{ tc.bar_pct }}%;"></div>
            </div>
            <div class="bar-val">{{ tc.duration_ms }} ms</div>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>

    <div class="api-grid">
      {% for api in apis %}
      <div class="api-card">
        <div class="api-card-head">
          <span class="api-name">{{ api.name }}</span>
          <span class="status-pill {% if api.failed == 0 %}passed{% else %}failed{% endif %}">
            {{ api.passed }}/{{ api.total }} Passed
          </span>
        </div>
        <div class="api-url mono">{{ api.base_url }}</div>
        <div class="progress-track">
          <div class="progress-fill" style="width: {{ api.pass_rate }}%;"></div>
        </div>
        <div class="api-stats">
          <span>Pass rate: {{ api.pass_rate }}%</span>
          <span>Avg time: {{ api.avg_ms }} ms</span>
        </div>
      </div>
      {% endfor %}
    </div>

    <div class="toolbar">
      <h2>Detailed Test Case Results</h2>
      <div class="filter-group">
        <button class="filter-btn active" onclick="filterTests('all', this)">All ({{ total }})</button>
        <button class="filter-btn" onclick="filterTests('passed', this)">Passed ({{ passed }})</button>
        <button class="filter-btn" onclick="filterTests('failed', this)">Failed ({{ failed }})</button>
        {% for api in apis %}
        <button class="filter-btn" onclick="filterTests('api:{{ api.name }}', this)">{{ api.name }}</button>
        {% endfor %}
      </div>
    </div>

    <div class="test-list" id="test-list">
      {% for tc in results %}
      <div class="test-card {{ tc.status }} open" data-status="{{ tc.status }}" data-api="{{ tc.api_name }}">
        <div class="test-summary" onclick="this.parentElement.classList.toggle('open')">
          <div class="test-left">
            <span class="tc-id">{{ tc.test_id }}</span>
            <span class="method-pill method-{{ tc.method }}">{{ tc.method }}</span>
            <span class="test-title">{{ tc.name }}</span>
          </div>
          <div class="test-right">
            <span class="dur-pill">{{ tc.duration_ms }} ms</span>
            <span class="status-pill {{ tc.status }}">{{ tc.status | upper }}</span>
            <span class="chevron">&#9660;</span>
          </div>
        </div>

        <div class="test-details">
          <div class="detail-grid">
            <div class="info-box">
              <div class="lbl">Target API</div>
              <div class="val">{{ tc.api_name }}</div>
            </div>
            <div class="info-box">
              <div class="lbl">Endpoint</div>
              <div class="val mono">{{ tc.endpoint }}</div>
            </div>
            <div class="info-box">
              <div class="lbl">HTTP Status (Expected &rarr; Actual)</div>
              <div class="val mono">{{ tc.expected_status }} &rarr; <strong>{{ tc.actual_status }}</strong></div>
            </div>
            <div class="info-box">
              <div class="lbl">Response Time</div>
              <div class="val mono">{{ tc.duration_ms }} ms</div>
            </div>
          </div>

          <div class="why-box">
            <strong>What it checks:</strong> {{ tc.description }}<br />
            <strong>Why it matters:</strong> {{ tc.why_important }}
          </div>

          {% if tc.assertions %}
          <ul class="assertions">
            {% for a in tc.assertions %}
            <li>
              <span style="color: {% if a.passed %}#22c55e{% else %}#ef4444{% endif %}; font-weight:700;">
                {% if a.passed %}&#10004;{% else %}&#10008;{% endif %}
              </span>
              <span>{{ a.label }}</span>
            </li>
            {% endfor %}
          </ul>
          {% endif %}

          <div class="code-grid">
            {% if tc.request_payload_json %}
            <div>
              <div class="kpi-label" style="margin-bottom:6px;">Request Payload</div>
              <pre>{{ tc.request_payload_json }}</pre>
            </div>
            {% endif %}
            {% if tc.response_preview_json %}
            <div>
              <div class="kpi-label" style="margin-bottom:6px;">Actual Response Preview</div>
              <pre>{{ tc.response_preview_json }}</pre>
            </div>
            {% endif %}
          </div>

          {% if tc.error_message %}
          <div class="error-box"><strong>Error Details:</strong>&#10;{{ tc.error_message }}</div>
          {% endif %}
        </div>
      </div>
      {% endfor %}
    </div>

    <div class="footer">
      Generated locally with {{ framework }} &bull; Open-Source Free-Tier API Testing Suite
    </div>
  </div>

  <script>
    function filterTests(filter, btn) {
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.test-card').forEach(card => {
        const st = card.getAttribute('data-status');
        const api = card.getAttribute('data-api');
        let show = true;
        if (filter === 'passed' || filter === 'failed') show = (st === filter);
        else if (filter.startsWith('api:')) show = (api === filter.slice(4));
        card.style.display = show ? 'block' : 'none';
      });
    }
  </script>
</body>
</html>
"""


def _pretty_json(obj: Any) -> str:
    if obj is None:
        return ""
    try:
        return json.dumps(obj, indent=2, ensure_ascii=False)
    except Exception:
        return str(obj)


def generate_html_report(
    results: list[dict[str, Any]],
    output_path: Path,
    framework: str = "Pytest + Requests",
    title: str = "API Testing Graphical Report",
) -> Path:
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "passed")
    failed = total - passed
    pass_rate = round((passed / total) * 100, 1) if total else 0.0
    total_duration_ms = round(sum(r.get("duration_ms", 0) for r in results), 1)
    avg_duration_ms = round(total_duration_ms / total, 1) if total else 0.0
    max_dur = max((r.get("duration_ms", 0) for r in results), default=1) or 1

    circumference = round(2 * math.pi * 70, 2)
    pass_arc = round(circumference * (passed / total), 2) if total else 0.0

    # Enrich results for template
    enriched = []
    api_groups: dict[str, list[dict[str, Any]]] = {}
    for r in results:
        item = dict(r)
        dur = round(float(item.get("duration_ms", 0)), 1)
        item["duration_ms"] = dur
        item["bar_pct"] = max(6, round((dur / max_dur) * 100, 1))
        item["request_payload_json"] = _pretty_json(item.get("request_payload"))
        item["response_preview_json"] = _pretty_json(item.get("response_preview"))
        enriched.append(item)
        api_groups.setdefault(item["api_name"], []).append(item)

    apis_summary = []
    for api_name, items in api_groups.items():
        a_total = len(items)
        a_pass = sum(1 for x in items if x["status"] == "passed")
        a_fail = a_total - a_pass
        a_avg = round(sum(x["duration_ms"] for x in items) / a_total, 1) if a_total else 0.0
        apis_summary.append(
            {
                "name": api_name,
                "base_url": items[0].get("base_url", ""),
                "total": a_total,
                "passed": a_pass,
                "failed": a_fail,
                "pass_rate": round((a_pass / a_total) * 100, 1) if a_total else 0.0,
                "avg_ms": a_avg,
            }
        )

    rendered = Template(HTML_TEMPLATE).render(
        title=title,
        framework=framework,
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total=total,
        passed=passed,
        failed=failed,
        pass_rate=pass_rate,
        total_duration_ms=total_duration_ms,
        avg_duration_ms=avg_duration_ms,
        circumference=circumference,
        pass_arc=pass_arc,
        results=enriched,
        apis=apis_summary,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")
    return output_path
