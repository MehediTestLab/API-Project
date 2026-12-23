"""Self-contained Executive Dark (#0f172a) Graphical HTML Report Generator for API Test Results.

Generates a professional, offline-ready, print/PDF-friendly Executive Dark HTML dashboard
matching the QA Testing workspace standard: 5 semantic KPI cards, SVG Donut & gradient
Latency Bar Charts, Per-API health cards, interactive filters (including Negative TCs),
and expandable request/response/assertion verification cards.
"""

from __future__ import annotations

import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from jinja2 import Template

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231e1b4b'/%3E%3Cpath d='M9 11l-4 5 4 5M23 11l4 5-4 5M18 8l-4 16' fill='none' stroke='%2338bdf8' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E" />
  <title>{{ title }}</title>
  <style>
    :root {
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-soft: #162033;
      --surface-deep: #0b1220;
      --code-bg: #090f1d;
      --border: #334155;
      --border-soft: #263449;
      --text: #f1f5f9;
      --text-secondary: #cbd5e1;
      --muted: #94a3b8;

      --blue: #38bdf8;
      --blue-bg: rgba(56, 189, 248, 0.12);
      --blue-border: rgba(56, 189, 248, 0.30);

      --emerald: #10b981;
      --emerald-bright: #34d399;
      --emerald-bg: rgba(16, 185, 129, 0.14);
      --emerald-border: rgba(16, 185, 129, 0.32);

      --rose: #f43f5e;
      --rose-bright: #fb7185;
      --rose-bg: rgba(244, 63, 94, 0.14);
      --rose-border: rgba(244, 63, 94, 0.34);

      --indigo: #818cf8;
      --indigo-bg: rgba(129, 140, 248, 0.14);
      --indigo-border: rgba(129, 140, 248, 0.34);

      --teal: #2dd4bf;
      --teal-bg: rgba(45, 212, 191, 0.12);
      --teal-border: rgba(45, 212, 191, 0.30);

      --amber: #f59e0b;
      --amber-bright: #fbbf24;
      --amber-bg: rgba(245, 158, 11, 0.14);
      --amber-border: rgba(245, 158, 11, 0.34);

      --violet: #a78bfa;
      --violet-bg: rgba(167, 139, 250, 0.14);
      --violet-border: rgba(167, 139, 250, 0.34);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      line-height: 1.55;
      padding: 28px 20px 64px;
      min-height: 100vh;
      -webkit-font-smoothing: antialiased;
    }
    .num { font-variant-numeric: tabular-nums; }
    .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.81rem; }
    .container { max-width: 1200px; margin: 0 auto; display: flex; flex-direction: column; gap: 22px; }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      box-shadow: 0 4px 20px rgba(2, 6, 23, 0.38), 0 1px 2px rgba(2, 6, 23, 0.25);
    }

    /* Executive Header */
    .header-card { overflow: hidden; }
    .header-banner {
      background: linear-gradient(135deg, #0b1120 0%, #1e1b4b 52%, #0f172a 100%);
      color: #ffffff;
      padding: 26px 30px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
    }
    .header-pill {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 5px 13px;
      border-radius: 999px;
      font-size: 0.75rem;
      font-weight: 700;
      background: rgba(16, 185, 129, 0.14);
      border: 1px solid rgba(52, 211, 153, 0.34);
      color: #6ee7b7;
      margin-bottom: 10px;
    }
    .header-pill.warn {
      background: rgba(244, 63, 94, 0.16);
      border-color: rgba(251, 113, 133, 0.38);
      color: #fda4af;
    }
    .header-banner h1 { font-size: 1.72rem; font-weight: 800; letter-spacing: -0.025em; line-height: 1.25; color: #f8fafc; }
    .header-sub {
      margin-top: 8px;
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      font-size: 0.85rem;
      color: #cbd5e1;
    }
    .header-sub strong { color: #ffffff; font-weight: 700; }
    .print-btn {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.10);
      color: #f8fafc;
      border: 1px solid rgba(255, 255, 255, 0.22);
      font-size: 0.84rem;
      font-weight: 700;
      cursor: pointer;
      backdrop-filter: blur(6px);
      transition: background 0.15s ease, transform 0.12s ease, border-color 0.15s ease;
    }
    .print-btn:hover { background: rgba(56, 189, 248, 0.22); border-color: rgba(56, 189, 248, 0.55); transform: translateY(-1px); }
    .meta-strip {
      background: var(--surface-soft);
      border-top: 1px solid var(--border);
      padding: 11px 30px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 0.78rem;
      color: var(--text-secondary);
    }
    .meta-strip strong { color: var(--text); }
    .meta-strip-left { display: flex; flex-wrap: wrap; align-items: center; gap: 18px; }
    .status-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 6px; }

    /* 5 KPI Cards */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 15px;
    }
    @media (max-width: 1024px) { .kpi-grid { grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); } }
    .kpi-card {
      padding: 18px 20px;
      border-top: 4px solid var(--blue);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
    }
    .kpi-card.emerald { border-top-color: var(--emerald); }
    .kpi-card.rose { border-top-color: var(--rose); }
    .kpi-card.indigo { border-top-color: var(--indigo); }
    .kpi-card.teal { border-top-color: var(--teal); }
    .kpi-top { display: flex; justify-content: space-between; align-items: center; }
    .kpi-label { font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); }
    .kpi-icon {
      width: 34px; height: 34px; border-radius: 10px;
      display: inline-flex; align-items: center; justify-content: center;
      background: var(--blue-bg); color: var(--blue); border: 1px solid var(--blue-border);
      font-size: 0.95rem;
    }
    .kpi-card.emerald .kpi-icon { background: var(--emerald-bg); color: var(--emerald-bright); border-color: var(--emerald-border); }
    .kpi-card.rose .kpi-icon { background: var(--rose-bg); color: var(--rose-bright); border-color: var(--rose-border); }
    .kpi-card.indigo .kpi-icon { background: var(--indigo-bg); color: var(--indigo); border-color: var(--indigo-border); }
    .kpi-card.teal .kpi-icon { background: var(--teal-bg); color: var(--teal); border-color: var(--teal-border); }
    .kpi-value { font-size: 1.95rem; font-weight: 800; letter-spacing: -0.02em; color: var(--text); line-height: 1.1; }
    .kpi-card.emerald .kpi-value { color: var(--emerald-bright); }
    .kpi-card.rose .kpi-value { color: var(--rose-bright); }
    .kpi-foot { display: flex; align-items: center; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
    .mini-pill {
      padding: 2px 9px; border-radius: 999px; font-size: 0.7rem; font-weight: 700;
      background: var(--blue-bg); color: var(--blue); border: 1px solid var(--blue-border);
    }
    .kpi-card.emerald .mini-pill { background: var(--emerald-bg); color: var(--emerald-bright); border-color: var(--emerald-border); }
    .kpi-card.rose .mini-pill { background: var(--rose-bg); color: var(--rose-bright); border-color: var(--rose-border); }
    .kpi-card.indigo .mini-pill { background: var(--indigo-bg); color: var(--indigo); border-color: var(--indigo-border); }
    .kpi-card.teal .mini-pill { background: var(--teal-bg); color: var(--teal); border-color: var(--teal-border); }
    .kpi-hint { font-size: 0.72rem; color: var(--muted); }

    /* Charts Grid */
    .charts-grid {
      display: grid;
      grid-template-columns: 340px 1fr;
      gap: 18px;
    }
    @media (max-width: 880px) { .charts-grid { grid-template-columns: 1fr; } }
    .panel { padding: 22px 24px; }
    .panel-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 16px; }
    .panel h2 { font-size: 1.02rem; font-weight: 700; color: var(--text); }
    .panel-sub { font-size: 0.78rem; color: var(--muted); margin-top: 2px; }
    .tag-pill {
      padding: 4px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 700;
      background: var(--indigo-bg); color: var(--indigo); border: 1px solid var(--indigo-border);
      white-space: nowrap;
    }
    .donut-wrap { display: flex; flex-direction: column; align-items: center; gap: 14px; padding-top: 4px; }
    .legend { display: flex; gap: 16px; font-size: 0.82rem; font-weight: 600; color: var(--text-secondary); }
    .legend-item { display: inline-flex; align-items: center; gap: 7px; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

    /* Gradient Latency Bar Chart */
    .bar-list { display: flex; flex-direction: column; gap: 13px; padding-top: 4px; }
    .bar-row { display: grid; grid-template-columns: 245px 1fr 82px; align-items: center; gap: 12px; font-size: 0.84rem; }
    @media (max-width: 620px) { .bar-row { grid-template-columns: 1fr; gap: 5px; } }
    .bar-label {
      display: flex; align-items: center; gap: 8px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      color: var(--text); font-weight: 600;
    }
    .bar-tc {
      font-size: 0.7rem; font-weight: 800; padding: 2px 7px; border-radius: 6px;
      background: var(--surface-deep); color: var(--indigo); border: 1px solid var(--border);
      flex-shrink: 0;
    }
    .bar-track {
      background: var(--surface-deep); border-radius: 999px; height: 14px; overflow: hidden;
      border: 1px solid var(--border-soft);
    }
    .bar-fill { height: 100%; border-radius: 999px; }
    .bar-fill.pass-0 { background: linear-gradient(90deg, #38bdf8, #818cf8); }
    .bar-fill.pass-1 { background: linear-gradient(90deg, #2dd4bf, #10b981); }
    .bar-fill.pass-2 { background: linear-gradient(90deg, #818cf8, #a78bfa); }
    .bar-fill.pass-3 { background: linear-gradient(90deg, #0ea5e9, #2dd4bf); }
    .bar-fill.fail { background: linear-gradient(90deg, #f59e0b, #f43f5e); }
    .bar-val { text-align: right; color: var(--text-secondary); font-weight: 700; font-size: 0.82rem; }

    /* Per-API Health Cards */
    .api-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 16px;
    }
    .api-card {
      padding: 20px 22px;
      border-left: 4px solid var(--indigo);
    }
    .api-card.alt { border-left-color: var(--teal); }
    .api-card-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 6px; }
    .api-name { font-weight: 800; font-size: 1.02rem; color: var(--text); }
    .api-url { font-size: 0.78rem; color: var(--muted); word-break: break-all; margin-bottom: 12px; }
    .progress-track { height: 9px; background: var(--surface-deep); border-radius: 999px; overflow: hidden; margin-bottom: 10px; border: 1px solid var(--border-soft); }
    .progress-fill { height: 100%; background: linear-gradient(90deg, #10b981, #2dd4bf); border-radius: 999px; }
    .api-stats { display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--text-secondary); font-weight: 600; }

    /* Toolbar & Filters */
    .toolbar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px;
    }
    .toolbar h2 { font-size: 1.15rem; font-weight: 800; color: var(--text); }
    .filter-group { display: flex; flex-wrap: wrap; gap: 8px; }
    .filter-btn {
      background: var(--surface); color: var(--text-secondary); border: 1px solid var(--border);
      padding: 7px 14px; border-radius: 999px; font-size: 0.8rem; font-weight: 600;
      cursor: pointer; transition: all 0.15s ease;
    }
    .filter-btn:hover { border-color: var(--indigo); color: var(--text); background: var(--indigo-bg); }
    .filter-btn.active { background: #6366f1; color: #ffffff; border-color: #818cf8; }

    /* Test Case Cards */
    .test-list { display: flex; flex-direction: column; gap: 14px; }
    .test-card {
      border-left: 5px solid var(--emerald);
      overflow: hidden;
    }
    .test-card.failed { border-left-color: var(--rose); }
    .test-summary {
      padding: 16px 22px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 12px; cursor: pointer; user-select: none; background: var(--surface);
      transition: background 0.15s ease;
    }
    .test-summary:hover { background: #243247; }
    .test-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
    .tc-id {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.76rem; font-weight: 800; padding: 3px 9px; border-radius: 7px;
      background: var(--indigo-bg); color: var(--indigo); border: 1px solid var(--indigo-border);
    }
    .method-pill {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.72rem; font-weight: 800; padding: 3px 9px; border-radius: 7px;
    }
    .method-GET { background: var(--blue-bg); color: var(--blue); border: 1px solid var(--blue-border); }
    .method-POST { background: var(--violet-bg); color: var(--violet); border: 1px solid var(--violet-border); }
    .method-PUT, .method-PATCH { background: var(--amber-bg); color: var(--amber-bright); border: 1px solid var(--amber-border); }
    .method-DELETE { background: var(--rose-bg); color: var(--rose-bright); border: 1px solid var(--rose-border); }
    .cat-pill {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.72rem; font-weight: 800; padding: 3px 9px; border-radius: 7px;
      background: var(--amber-bg); color: var(--amber-bright); border: 1px solid var(--amber-border);
    }
    .api-tag {
      font-size: 0.72rem; font-weight: 700; padding: 3px 9px; border-radius: 999px;
      background: var(--teal-bg); color: var(--teal); border: 1px solid var(--teal-border);
    }
    .test-title { font-weight: 700; font-size: 0.98rem; color: var(--text); }
    .test-right { display: flex; align-items: center; gap: 10px; }
    .status-pill {
      padding: 4px 12px; border-radius: 999px; font-size: 0.74rem; font-weight: 800; letter-spacing: 0.04em;
    }
    .status-pill.passed { background: var(--emerald-bg); color: var(--emerald-bright); border: 1px solid var(--emerald-border); }
    .status-pill.failed { background: var(--rose-bg); color: var(--rose-bright); border: 1px solid var(--rose-border); }
    .dur-pill {
      font-size: 0.78rem; font-weight: 700; color: var(--text-secondary);
      background: var(--surface-soft); border: 1px solid var(--border-soft);
      padding: 4px 10px; border-radius: 999px;
    }
    .chevron { color: var(--muted); font-size: 0.82rem; transition: transform 0.2s; }
    .test-card.open .chevron { transform: rotate(180deg); }

    .test-details {
      display: none;
      padding: 18px 22px 22px;
      border-top: 1px solid var(--border);
      background: var(--surface-soft);
    }
    .test-card.open .test-details { display: block; }
    .detail-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 12px; margin-bottom: 14px;
    }
    .info-box {
      background: var(--surface-deep); border: 1px solid var(--border-soft);
      border-radius: 12px; padding: 11px 14px;
    }
    .info-box .lbl { font-size: 0.7rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .info-box .val { font-size: 0.86rem; color: var(--text); font-weight: 600; word-break: break-word; }

    .callout-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 12px; margin-bottom: 14px;
    }
    .callout {
      border-radius: 12px; padding: 12px 15px; font-size: 0.84rem; line-height: 1.5;
    }
    .callout.blue { background: var(--blue-bg); border: 1px solid var(--blue-border); color: #e0f2fe; }
    .callout.blue .callout-title { color: var(--blue); }
    .callout.teal { background: var(--teal-bg); border: 1px solid var(--teal-border); color: #ccfbf1; }
    .callout.teal .callout-title { color: var(--teal); }
    .callout-title { font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }

    .assertions-title { font-size: 0.74rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); margin-bottom: 8px; }
    .assertions { list-style: none; display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 8px; margin-bottom: 16px; }
    .assertions li {
      font-size: 0.82rem; font-weight: 500; padding: 8px 12px; border-radius: 10px;
      background: var(--surface-deep); border: 1px solid var(--border-soft);
      display: flex; align-items: center; gap: 8px; color: var(--text-secondary);
    }
    .assertions li.ok { background: rgba(16, 185, 129, 0.08); border-color: var(--emerald-border); color: #d1fae5; }
    .assertions li.bad { background: var(--rose-bg); border-color: var(--rose-border); color: #fecdd3; }

    .code-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; }
    .code-lbl { font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); margin-bottom: 6px; }
    pre {
      background: var(--code-bg); border: 1px solid var(--border-soft); border-radius: 12px;
      padding: 13px 15px; overflow-x: auto; font-size: 0.77rem; color: #e2e8f0;
      max-height: 270px; overflow-y: auto; line-height: 1.5;
    }
    .error-box {
      background: var(--rose-bg); border: 1px solid var(--rose-border);
      color: #fecdd3; border-radius: 12px; padding: 13px 15px; margin-top: 14px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.8rem;
      white-space: pre-wrap;
    }

    .footer {
      padding: 16px 22px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
      font-size: 0.78rem; color: var(--muted); background: var(--surface-soft);
    }
    .footer strong { color: var(--text-secondary); }

    @media print {
      @page { size: A4 portrait; margin: 10mm; }
      body {
        background: #0f172a !important;
        color: #f1f5f9 !important;
        padding: 0 !important;
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
      }
      .no-print { display: none !important; }
      .card { box-shadow: none !important; break-inside: avoid; page-break-inside: avoid; }
      .test-details { display: block !important; }
      .kpi-grid { grid-template-columns: repeat(5, minmax(0, 1fr)) !important; gap: 8px !important; }
    }
  </style>
</head>
<body>
  <div class="container">
    <!-- Executive Header -->
    <header class="card header-card">
      <div class="header-banner">
        <div>
          <div class="header-pill {% if failed > 0 %}warn{% endif %}">
            <span>{% if failed == 0 %}&#10004; All API Checks Passing{% else %}&#9888; Attention Needed ({{ failed }} Failed){% endif %}</span>
            <span>&middot;</span>
            <span>{{ framework }}</span>
          </div>
          <h1>{{ title }}</h1>
          <div class="header-sub">
            <span>Target APIs: <strong>Restful-Booker</strong> &amp; <strong>JSONPlaceholder</strong></span>
            <span>Total Suite Time: <strong class="num">{{ total_duration_ms }} ms</strong></span>
            <span>Pass Rate: <strong class="num">{{ pass_rate }}%</strong></span>
          </div>
        </div>
        <button type="button" class="print-btn no-print" onclick="window.print()">
          <span>&#128424; Print / Save as PDF</span>
        </button>
      </div>
      <div class="meta-strip">
        <div class="meta-strip-left">
          <span>
            <span class="status-dot" style="background:{% if failed == 0 %}#10b981{% else %}#f43f5e{% endif %};"></span>
            <strong>Execution Status:</strong> {{ passed }} of {{ total }} Passed
          </span>
          <span><strong>Privacy Hygiene:</strong> Sanitized Public Sandbox Evidence Only</span>
          <span><strong>Execution Mode:</strong> Manual On-Demand Run</span>
        </div>
        <span class="num">Generated: {{ generated_at }}</span>
      </div>
    </header>

    <!-- Top 5 Color-Accented KPI Cards -->
    <section class="kpi-grid">
      <div class="card kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">Total Tests</span>
          <span class="kpi-icon" aria-hidden="true">&#9776;</span>
        </div>
        <div class="kpi-value num">{{ total }}</div>
        <div class="kpi-foot">
          <span class="mini-pill">{{ apis | length }} REST APIs</span>
          <span class="kpi-hint">{{ total // (apis | length) if apis else 0 }} per website</span>
        </div>
      </div>

      <div class="card kpi-card emerald">
        <div class="kpi-top">
          <span class="kpi-label">Passed</span>
          <span class="kpi-icon" aria-hidden="true">&#10004;</span>
        </div>
        <div class="kpi-value num">{{ passed }}</div>
        <div class="kpi-foot">
          <span class="mini-pill">Verified</span>
          <span class="kpi-hint">All checks green</span>
        </div>
      </div>

      <div class="card kpi-card rose">
        <div class="kpi-top">
          <span class="kpi-label">Failed</span>
          <span class="kpi-icon" aria-hidden="true">&#10008;</span>
        </div>
        <div class="kpi-value num">{{ failed }}</div>
        <div class="kpi-foot">
          <span class="mini-pill">{% if failed == 0 %}Zero Defects{% else %}Action Needed{% endif %}</span>
          <span class="kpi-hint">Error count</span>
        </div>
      </div>

      <div class="card kpi-card indigo">
        <div class="kpi-top">
          <span class="kpi-label">Pass Rate</span>
          <span class="kpi-icon" aria-hidden="true">&#9733;</span>
        </div>
        <div class="kpi-value num">{{ pass_rate }}%</div>
        <div class="kpi-foot">
          <span class="mini-pill">{{ passed }}/{{ total }} Suite</span>
          <span class="kpi-hint">{% if negative_count > 0 %}{{ negative_count }} Negative TCs{% else %}Reliability{% endif %}</span>
        </div>
      </div>

      <div class="card kpi-card teal">
        <div class="kpi-top">
          <span class="kpi-label">Avg Latency</span>
          <span class="kpi-icon" aria-hidden="true">&#9201;</span>
        </div>
        <div class="kpi-value num">{{ avg_duration_ms }}<span style="font-size:0.95rem;font-weight:700;color:#94a3b8;"> ms</span></div>
        <div class="kpi-foot">
          <span class="mini-pill">Total {{ total_duration_ms }} ms</span>
        </div>
      </div>
    </section>

    <!-- Visual Charts Section -->
    <section class="charts-grid">
      <div class="card panel">
        <div class="panel-head">
          <div>
            <h2>Pass / Fail Distribution</h2>
            <div class="panel-sub">Overall API verification health across all test cases</div>
          </div>
          <span class="tag-pill">{{ pass_rate }}%</span>
        </div>
        <div class="donut-wrap">
          <svg width="196" height="196" viewBox="0 0 196 196" aria-label="Pass/Fail Donut Chart">
            <circle cx="98" cy="98" r="72" fill="none" stroke="#0b1220" stroke-width="22" />
            {% if failed > 0 %}
            <circle cx="98" cy="98" r="72" fill="none" stroke="#f43f5e" stroke-width="22" />
            {% endif %}
            <circle cx="98" cy="98" r="72" fill="none" stroke="#10b981" stroke-width="22"
              stroke-dasharray="{{ pass_arc }} {{ circumference }}"
              transform="rotate(-90 98 98)"
              stroke-linecap="butt" />
            <text x="98" y="94" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">{{ pass_rate }}%</text>
            <text x="98" y="116" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="700">{{ passed }}/{{ total }} PASSED</text>
          </svg>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:#10b981;"></span>Passed ({{ passed }})</span>
            <span class="legend-item"><span class="dot" style="background:#f43f5e;"></span>Failed ({{ failed }})</span>
          </div>
        </div>
      </div>

      <div class="card panel">
        <div class="panel-head">
          <div>
            <h2>API Response Time by Test Case</h2>
            <div class="panel-sub">End-to-end HTTP request latency measured per test case</div>
          </div>
          <span class="tag-pill">Lower is faster</span>
        </div>
        <div class="bar-list">
          {% for tc in results %}
          <div class="bar-row">
            <div class="bar-label" title="{{ tc.test_id }}: {{ tc.name }}">
              <span class="bar-tc">{{ tc.test_id }}</span>
              <span>{{ tc.short_name }}</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill {% if tc.status == 'passed' %}pass-{{ loop.index0 % 4 }}{% else %}fail{% endif %}" style="width: {{ tc.bar_pct }}%;"></div>
            </div>
            <div class="bar-val num">{{ tc.duration_ms }} ms</div>
          </div>
          {% endfor %}
        </div>
      </div>
    </section>

    <!-- Per-API Breakdown Cards -->
    <section class="api-grid">
      {% for api in apis %}
      <div class="card api-card {% if loop.index0 % 2 == 1 %}alt{% endif %}">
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
        <div class="api-stats num">
          <span>Pass rate: {{ api.pass_rate }}%</span>
          <span>Avg response: {{ api.avg_ms }} ms</span>
        </div>
      </div>
      {% endfor %}
    </section>

    <!-- Filter Toolbar -->
    <section class="toolbar">
      <h2>Detailed API Test Case Verification</h2>
      <div class="filter-group no-print">
        <button class="filter-btn active" onclick="filterTests('all', this)">All ({{ total }})</button>
        <button class="filter-btn" onclick="filterTests('passed', this)">Passed ({{ passed }})</button>
        <button class="filter-btn" onclick="filterTests('failed', this)">Failed ({{ failed }})</button>
        {% if negative_count > 0 %}
        <button class="filter-btn" onclick="filterTests('cat:NEGATIVE', this)">Negative ({{ negative_count }})</button>
        {% endif %}
        {% for api in apis %}
        <button class="filter-btn" onclick="filterTests('api:{{ api.name }}', this)">{{ api.name }} ({{ api.total }})</button>
        {% endfor %}
      </div>
    </section>

    <!-- Expandable Test Case Cards -->
    <section class="test-list" id="test-list">
      {% for tc in results %}
      <article class="card test-card {{ tc.status }}{% if loop.index0 < 2 or tc.status == 'failed' %} open{% endif %}" data-status="{{ tc.status }}" data-api="{{ tc.api_name }}" data-category="{{ tc.category }}">
        <div class="test-summary" onclick="this.parentElement.classList.toggle('open')">
          <div class="test-left">
            <span class="tc-id">{{ tc.test_id }}</span>
            <span class="method-pill method-{{ tc.method }}">{{ tc.method }}</span>
            {% if tc.category == 'NEGATIVE' %}
            <span class="cat-pill">NEGATIVE</span>
            {% endif %}
            <span class="api-tag">{{ tc.api_name }}</span>
            <span class="test-title">{{ tc.name }}</span>
          </div>
          <div class="test-right">
            <span class="dur-pill num">{{ tc.duration_ms }} ms</span>
            <span class="status-pill {{ tc.status }}">{{ tc.status | upper }}</span>
            <span class="chevron no-print">&#9660;</span>
          </div>
        </div>

        <div class="test-details">
          <div class="detail-grid">
            <div class="info-box">
              <div class="lbl">Target API</div>
              <div class="val">{{ tc.api_name }}</div>
            </div>
            <div class="info-box">
              <div class="lbl">Endpoint URL</div>
              <div class="val mono">{{ tc.endpoint }}</div>
            </div>
            <div class="info-box">
              <div class="lbl">HTTP Status (Expected &rarr; Actual)</div>
              <div class="val mono">{{ tc.expected_status }} &rarr; <span style="color:{% if tc.status == 'passed' %}#34d399{% else %}#fb7185{% endif %};">{{ tc.actual_status }}</span></div>
            </div>
            <div class="info-box">
              <div class="lbl">Response Latency</div>
              <div class="val mono num">{{ tc.duration_ms }} ms</div>
            </div>
          </div>

          <div class="callout-grid">
            <div class="callout blue">
              <div class="callout-title">What This Test Checks</div>
              <div>{{ tc.description }}</div>
            </div>
            <div class="callout teal">
              <div class="callout-title">Why It Matters</div>
              <div>{{ tc.why_important }}</div>
            </div>
          </div>

          {% if tc.assertions %}
          <div class="assertions-title">Verified Assertions ({{ tc.assertions | length }})</div>
          <ul class="assertions">
            {% for a in tc.assertions %}
            <li class="{% if a.passed %}ok{% else %}bad{% endif %}">
              <span style="color: {% if a.passed %}#34d399{% else %}#fb7185{% endif %}; font-weight:800;">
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
              <div class="code-lbl">Request Payload (JSON)</div>
              <pre>{{ tc.request_payload_json }}</pre>
            </div>
            {% endif %}
            {% if tc.response_preview_json %}
            <div>
              <div class="code-lbl">Actual Response Preview (JSON)</div>
              <pre>{{ tc.response_preview_json }}</pre>
            </div>
            {% endif %}
          </div>

          {% if tc.error_message %}
          <div class="error-box"><strong>Error Details:</strong>&#10;{{ tc.error_message }}</div>
          {% endif %}
        </div>
      </article>
      {% endfor %}
    </section>

    <footer class="card footer">
      <span>Generated locally with <strong>{{ framework }}</strong> &bull; Free &amp; Open-Source REST API Testing Suite (Restful-Booker &amp; JSONPlaceholder)</span>
      <span class="num">Executive Dark Dashboard &bull; Print / PDF Ready</span>
    </footer>
  </div>

  <script>
    function filterTests(filter, btn) {
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.test-card').forEach(card => {
        const st = card.getAttribute('data-status');
        const api = card.getAttribute('data-api');
        const cat = card.getAttribute('data-category');
        let show = true;
        if (filter === 'passed' || filter === 'failed') show = (st === filter);
        else if (filter.startsWith('api:')) show = (api === filter.slice(4));
        else if (filter.startsWith('cat:')) show = (cat === filter.slice(4));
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


def _natural_key(item: dict[str, Any]) -> list[Any]:
    text = str(item.get("test_id") or item.get("name") or "")
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", text)]


def _detect_category(item: dict[str, Any]) -> str:
    if item.get("category"):
        return str(item["category"]).upper()
    name_l = str(item.get("name", "")).lower()
    exp_l = str(item.get("expected_status", "")).lower()
    if "negative" in name_l or exp_l.startswith(("4", "5")):
        return "NEGATIVE"
    return "POSITIVE"


def generate_html_report(
    results: list[dict[str, Any]],
    output_path: Path,
    framework: str = "Pytest + Requests (Python)",
    title: str = "API Testing Graphical Report — Pytest",
) -> Path:
    results = sorted(results, key=_natural_key)
    total = len(results)
    passed = sum(1 for r in results if r["status"] == "passed")
    failed = total - passed
    pass_rate = round((passed / total) * 100, 1) if total else 0.0
    total_duration_ms = round(sum(r.get("duration_ms", 0) for r in results), 1)
    avg_duration_ms = round(total_duration_ms / total, 1) if total else 0.0
    max_dur = max((r.get("duration_ms", 0) for r in results), default=1) or 1

    circumference = round(2 * math.pi * 72, 2)
    pass_arc = round(circumference * (passed / total), 2) if total else 0.0

    enriched = []
    api_groups: dict[str, list[dict[str, Any]]] = {}
    for r in results:
        item = dict(r)
        dur = round(float(item.get("duration_ms", 0)), 1)
        item["duration_ms"] = dur
        item["bar_pct"] = max(8, round((dur / max_dur) * 100, 1))
        item["category"] = _detect_category(item)
        item["request_payload_json"] = _pretty_json(item.get("request_payload"))
        item["response_preview_json"] = _pretty_json(item.get("response_preview"))
        enriched.append(item)
        api_groups.setdefault(item["api_name"], []).append(item)

    negative_count = sum(1 for x in enriched if x["category"] == "NEGATIVE")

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
        negative_count=negative_count,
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
