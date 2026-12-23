const fs = require('fs');
const path = require('path');

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function prettyJson(obj) {
  if (obj === null || obj === undefined) return '';
  try {
    return JSON.stringify(obj, null, 2);
  } catch {
    return String(obj);
  }
}

function detectCategory(tc) {
  if (tc.category) return String(tc.category).toUpperCase();
  const nameL = String(tc.name || '').toLowerCase();
  const expL = String(tc.expected_status || '').toLowerCase();
  if (nameL.includes('negative') || expL.startsWith('4') || expL.startsWith('5')) {
    return 'NEGATIVE';
  }
  return 'POSITIVE';
}

function buildHtml(rawResults, options = {}) {
  const results = [...rawResults]
    .sort((a, b) =>
      String(a.test_id || '').localeCompare(String(b.test_id || ''), undefined, { numeric: true, sensitivity: 'base' })
    )
    .map((r) => ({ ...r, category: detectCategory(r) }));

  const framework = options.framework || 'Playwright Test Runner (Node.js)';
  const title = options.title || 'API Testing Graphical Report — Playwright';

  const total = results.length;
  const passed = results.filter((r) => r.status === 'passed').length;
  const failed = total - passed;
  const negativeCount = results.filter((r) => r.category === 'NEGATIVE').length;
  const passRate = total ? Number(((passed / total) * 100).toFixed(1)) : 0;
  const totalDuration = Number(results.reduce((s, r) => s + Number(r.duration_ms || 0), 0).toFixed(1));
  const avgDuration = total ? Number((totalDuration / total).toFixed(1)) : 0;
  const maxDur = Math.max(...results.map((r) => Number(r.duration_ms || 0)), 1);

  const circumference = Number((2 * Math.PI * 72).toFixed(2));
  const passArc = total ? Number((circumference * (passed / total)).toFixed(2)) : 0;
  const generatedAt = new Date().toLocaleString('sv-SE').replace('T', ' ');

  const apiMap = new Map();
  for (const r of results) {
    if (!apiMap.has(r.api_name)) apiMap.set(r.api_name, []);
    apiMap.get(r.api_name).push(r);
  }

  const apisSummary = [...apiMap.entries()].map(([name, items]) => {
    const aTotal = items.length;
    const aPass = items.filter((x) => x.status === 'passed').length;
    const aFail = aTotal - aPass;
    const aAvg = Number((items.reduce((s, x) => s + Number(x.duration_ms || 0), 0) / aTotal).toFixed(1));
    return {
      name,
      base_url: items[0].base_url || '',
      total: aTotal,
      passed: aPass,
      failed: aFail,
      pass_rate: Number(((aPass / aTotal) * 100).toFixed(1)),
      avg_ms: aAvg,
    };
  });

  const barsHtml = results
    .map((tc, idx) => {
      const dur = Number(tc.duration_ms || 0);
      const pct = Math.max(8, Number(((dur / maxDur) * 100).toFixed(1)));
      const fillClass = tc.status === 'passed' ? `pass-${idx % 4}` : 'fail';
      return `
          <div class="bar-row">
            <div class="bar-label" title="${escapeHtml(tc.test_id)}: ${escapeHtml(tc.name)}">
              <span class="bar-tc">${escapeHtml(tc.test_id)}</span>
              <span>${escapeHtml(tc.short_name)}</span>
            </div>
            <div class="bar-track"><div class="bar-fill ${fillClass}" style="width:${pct}%;"></div></div>
            <div class="bar-val num">${dur} ms</div>
          </div>`;
    })
    .join('');

  const apiCardsHtml = apisSummary
    .map(
      (api, idx) => `
      <div class="card api-card ${idx % 2 === 1 ? 'alt' : ''}">
        <div class="api-card-head">
          <span class="api-name">${escapeHtml(api.name)}</span>
          <span class="status-pill ${api.failed === 0 ? 'passed' : 'failed'}">${api.passed}/${api.total} Passed</span>
        </div>
        <div class="api-url mono">${escapeHtml(api.base_url)}</div>
        <div class="progress-track"><div class="progress-fill" style="width:${api.pass_rate}%;"></div></div>
        <div class="api-stats num"><span>Pass rate: ${api.pass_rate}%</span><span>Avg response: ${api.avg_ms} ms</span></div>
      </div>`
    )
    .join('');

  const negFilterBtn =
    negativeCount > 0
      ? `<button class="filter-btn" onclick="filterTests('cat:NEGATIVE', this)">Negative (${negativeCount})</button>`
      : '';

  const apiFilterButtons = apisSummary
    .map(
      (api) =>
        `<button class="filter-btn" onclick="filterTests('api:${escapeHtml(api.name)}', this)">${escapeHtml(api.name)} (${api.total})</button>`
    )
    .join('');

  const cardsHtml = results
    .map((tc, idx) => {
      const assertionsHtml =
        tc.assertions && tc.assertions.length
          ? `<div class="assertions-title">Verified Assertions (${tc.assertions.length})</div>
           <ul class="assertions">${tc.assertions
             .map(
               (a) =>
                 `<li class="${a.passed ? 'ok' : 'bad'}"><span style="color:${a.passed ? '#34d399' : '#fb7185'};font-weight:800;">${
                   a.passed ? '&#10004;' : '&#10008;'
                 }</span><span>${escapeHtml(a.label)}</span></li>`
             )
             .join('')}</ul>`
          : '';

      const reqHtml = tc.request_payload
        ? `<div><div class="code-lbl">Request Payload (JSON)</div><pre>${escapeHtml(
            prettyJson(tc.request_payload)
          )}</pre></div>`
        : '';

      const respHtml =
        tc.response_preview !== null && tc.response_preview !== undefined
          ? `<div><div class="code-lbl">Actual Response Preview (JSON)</div><pre>${escapeHtml(
              prettyJson(tc.response_preview)
            )}</pre></div>`
          : '';

      const errHtml = tc.error_message
        ? `<div class="error-box"><strong>Error Details:</strong>\n${escapeHtml(tc.error_message)}</div>`
        : '';

      const negBadge = tc.category === 'NEGATIVE' ? '<span class="cat-pill">NEGATIVE</span>' : '';
      const openClass = idx < 2 || tc.status === 'failed' ? ' open' : '';

      return `
      <article class="card test-card ${tc.status}${openClass}" data-status="${escapeHtml(tc.status)}" data-api="${escapeHtml(tc.api_name)}" data-category="${escapeHtml(tc.category)}">
        <div class="test-summary" onclick="this.parentElement.classList.toggle('open')">
          <div class="test-left">
            <span class="tc-id">${escapeHtml(tc.test_id)}</span>
            <span class="method-pill method-${escapeHtml(tc.method)}">${escapeHtml(tc.method)}</span>
            ${negBadge}
            <span class="api-tag">${escapeHtml(tc.api_name)}</span>
            <span class="test-title">${escapeHtml(tc.name)}</span>
          </div>
          <div class="test-right">
            <span class="dur-pill num">${tc.duration_ms} ms</span>
            <span class="status-pill ${tc.status}">${escapeHtml(tc.status.toUpperCase())}</span>
            <span class="chevron no-print">&#9660;</span>
          </div>
        </div>
        <div class="test-details">
          <div class="detail-grid">
            <div class="info-box"><div class="lbl">Target API</div><div class="val">${escapeHtml(tc.api_name)}</div></div>
            <div class="info-box"><div class="lbl">Endpoint URL</div><div class="val mono">${escapeHtml(tc.endpoint)}</div></div>
            <div class="info-box"><div class="lbl">HTTP Status (Expected &rarr; Actual)</div><div class="val mono">${escapeHtml(tc.expected_status)} &rarr; <span style="color:${tc.status === 'passed' ? '#34d399' : '#fb7185'};">${escapeHtml(tc.actual_status)}</span></div></div>
            <div class="info-box"><div class="lbl">Response Latency</div><div class="val mono num">${tc.duration_ms} ms</div></div>
          </div>
          <div class="callout-grid">
            <div class="callout blue"><div class="callout-title">What This Test Checks</div><div>${escapeHtml(tc.description)}</div></div>
            <div class="callout teal"><div class="callout-title">Why It Matters</div><div>${escapeHtml(tc.why_important)}</div></div>
          </div>
          ${assertionsHtml}
          <div class="code-grid">${reqHtml}${respHtml}</div>
          ${errHtml}
        </div>
      </article>`;
    })
    .join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231e1b4b'/%3E%3Cpath d='M9 11l-4 5 4 5M23 11l4 5-4 5M18 8l-4 16' fill='none' stroke='%2338bdf8' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E" />
  <title>${escapeHtml(title)}</title>
  <style>
    :root {
      --bg:#0f172a; --surface:#1e293b; --surface-soft:#162033; --surface-deep:#0b1220; --code-bg:#090f1d;
      --border:#334155; --border-soft:#263449; --text:#f1f5f9; --text-secondary:#cbd5e1; --muted:#94a3b8;
      --blue:#38bdf8; --blue-bg:rgba(56,189,248,0.12); --blue-border:rgba(56,189,248,0.30);
      --emerald:#10b981; --emerald-bright:#34d399; --emerald-bg:rgba(16,185,129,0.14); --emerald-border:rgba(16,185,129,0.32);
      --rose:#f43f5e; --rose-bright:#fb7185; --rose-bg:rgba(244,63,94,0.14); --rose-border:rgba(244,63,94,0.34);
      --indigo:#818cf8; --indigo-bg:rgba(129,140,248,0.14); --indigo-border:rgba(129,140,248,0.34);
      --teal:#2dd4bf; --teal-bg:rgba(45,212,191,0.12); --teal-border:rgba(45,212,191,0.30);
      --amber:#f59e0b; --amber-bright:#fbbf24; --amber-bg:rgba(245,158,11,0.14); --amber-border:rgba(245,158,11,0.34);
      --violet:#a78bfa; --violet-bg:rgba(167,139,250,0.14); --violet-border:rgba(167,139,250,0.34);
    }
    * { box-sizing:border-box; margin:0; padding:0; }
    body { font-family:"Inter",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.55; padding:28px 20px 64px; min-height:100vh; -webkit-font-smoothing:antialiased; }
    .num { font-variant-numeric:tabular-nums; }
    .mono { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.81rem; }
    .container { max-width:1200px; margin:0 auto; display:flex; flex-direction:column; gap:22px; }
    .card { background:var(--surface); border:1px solid var(--border); border-radius:16px; box-shadow:0 4px 20px rgba(2,6,23,.38),0 1px 2px rgba(2,6,23,.25); }
    .header-card { overflow:hidden; }
    .header-banner { background:linear-gradient(135deg,#0b1120 0%,#1e1b4b 52%,#0f172a 100%); color:#fff; padding:26px 30px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:flex-start; gap:16px; }
    .header-pill { display:inline-flex; align-items:center; gap:7px; padding:5px 13px; border-radius:999px; font-size:.75rem; font-weight:700; background:rgba(16,185,129,.14); border:1px solid rgba(52,211,153,.34); color:#6ee7b7; margin-bottom:10px; }
    .header-pill.warn { background:rgba(244,63,94,.16); border-color:rgba(251,113,133,.38); color:#fda4af; }
    .header-banner h1 { font-size:1.72rem; font-weight:800; letter-spacing:-.025em; line-height:1.25; color:#f8fafc; }
    .header-sub { margin-top:8px; display:flex; flex-wrap:wrap; gap:16px; font-size:.85rem; color:#cbd5e1; }
    .header-sub strong { color:#fff; font-weight:700; }
    .print-btn { display:inline-flex; align-items:center; gap:8px; padding:10px 16px; border-radius:12px; background:rgba(255,255,255,.10); color:#f8fafc; border:1px solid rgba(255,255,255,.22); font-size:.84rem; font-weight:700; cursor:pointer; backdrop-filter:blur(6px); transition:background .15s ease,transform .12s ease,border-color .15s ease; }
    .print-btn:hover { background:rgba(56,189,248,.22); border-color:rgba(56,189,248,.55); transform:translateY(-1px); }
    .meta-strip { background:var(--surface-soft); border-top:1px solid var(--border); padding:11px 30px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; font-size:.78rem; color:var(--text-secondary); }
    .meta-strip strong { color:var(--text); }
    .meta-strip-left { display:flex; flex-wrap:wrap; align-items:center; gap:18px; }
    .status-dot { width:8px; height:8px; border-radius:50%; display:inline-block; margin-right:6px; }
    .kpi-grid { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:15px; }
    @media (max-width:1024px) { .kpi-grid { grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); } }
    .kpi-card { padding:18px 20px; border-top:4px solid var(--blue); display:flex; flex-direction:column; justify-content:space-between; gap:12px; }
    .kpi-card.emerald { border-top-color:var(--emerald); }
    .kpi-card.rose { border-top-color:var(--rose); }
    .kpi-card.indigo { border-top-color:var(--indigo); }
    .kpi-card.teal { border-top-color:var(--teal); }
    .kpi-top { display:flex; justify-content:space-between; align-items:center; }
    .kpi-label { font-size:.72rem; font-weight:700; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); }
    .kpi-icon { width:34px; height:34px; border-radius:10px; display:inline-flex; align-items:center; justify-content:center; background:var(--blue-bg); color:var(--blue); border:1px solid var(--blue-border); font-size:.95rem; }
    .kpi-card.emerald .kpi-icon { background:var(--emerald-bg); color:var(--emerald-bright); border-color:var(--emerald-border); }
    .kpi-card.rose .kpi-icon { background:var(--rose-bg); color:var(--rose-bright); border-color:var(--rose-border); }
    .kpi-card.indigo .kpi-icon { background:var(--indigo-bg); color:var(--indigo); border-color:var(--indigo-border); }
    .kpi-card.teal .kpi-icon { background:var(--teal-bg); color:var(--teal); border-color:var(--teal-border); }
    .kpi-value { font-size:1.95rem; font-weight:800; letter-spacing:-.02em; line-height:1.1; color:var(--text); }
    .kpi-card.emerald .kpi-value { color:var(--emerald-bright); }
    .kpi-card.rose .kpi-value { color:var(--rose-bright); }
    .kpi-foot { display:flex; align-items:center; justify-content:space-between; gap:6px; flex-wrap:wrap; }
    .mini-pill { padding:2px 9px; border-radius:999px; font-size:.7rem; font-weight:700; background:var(--blue-bg); color:var(--blue); border:1px solid var(--blue-border); }
    .kpi-card.emerald .mini-pill { background:var(--emerald-bg); color:var(--emerald-bright); border-color:var(--emerald-border); }
    .kpi-card.rose .mini-pill { background:var(--rose-bg); color:var(--rose-bright); border-color:var(--rose-border); }
    .kpi-card.indigo .mini-pill { background:var(--indigo-bg); color:var(--indigo); border-color:var(--indigo-border); }
    .kpi-card.teal .mini-pill { background:var(--teal-bg); color:var(--teal); border-color:var(--teal-border); }
    .kpi-hint { font-size:.72rem; color:var(--muted); }
    .charts-grid { display:grid; grid-template-columns:340px 1fr; gap:18px; }
    @media (max-width:880px) { .charts-grid { grid-template-columns:1fr; } }
    .panel { padding:22px 24px; }
    .panel-head { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:16px; }
    .panel h2 { font-size:1.02rem; font-weight:700; color:var(--text); }
    .panel-sub { font-size:.78rem; color:var(--muted); margin-top:2px; }
    .tag-pill { padding:4px 10px; border-radius:999px; font-size:.72rem; font-weight:700; background:var(--indigo-bg); color:var(--indigo); border:1px solid var(--indigo-border); white-space:nowrap; }
    .donut-wrap { display:flex; flex-direction:column; align-items:center; gap:14px; padding-top:4px; }
    .legend { display:flex; gap:16px; font-size:.82rem; font-weight:600; color:var(--text-secondary); }
    .legend-item { display:inline-flex; align-items:center; gap:7px; }
    .dot { width:10px; height:10px; border-radius:50%; display:inline-block; }
    .bar-list { display:flex; flex-direction:column; gap:13px; padding-top:4px; }
    .bar-row { display:grid; grid-template-columns:245px 1fr 82px; align-items:center; gap:12px; font-size:.84rem; }
    @media (max-width:620px) { .bar-row { grid-template-columns:1fr; gap:5px; } }
    .bar-label { display:flex; align-items:center; gap:8px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-weight:600; color:var(--text); }
    .bar-tc { font-size:.7rem; font-weight:800; padding:2px 7px; border-radius:6px; background:var(--surface-deep); color:var(--indigo); border:1px solid var(--border); flex-shrink:0; }
    .bar-track { background:var(--surface-deep); border-radius:999px; height:14px; overflow:hidden; border:1px solid var(--border-soft); }
    .bar-fill { height:100%; border-radius:999px; }
    .bar-fill.pass-0 { background:linear-gradient(90deg,#38bdf8,#818cf8); }
    .bar-fill.pass-1 { background:linear-gradient(90deg,#2dd4bf,#10b981); }
    .bar-fill.pass-2 { background:linear-gradient(90deg,#818cf8,#a78bfa); }
    .bar-fill.pass-3 { background:linear-gradient(90deg,#0ea5e9,#2dd4bf); }
    .bar-fill.fail { background:linear-gradient(90deg,#f59e0b,#f43f5e); }
    .bar-val { text-align:right; color:var(--text-secondary); font-weight:700; font-size:.82rem; }
    .api-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; }
    .api-card { padding:20px 22px; border-left:4px solid var(--indigo); }
    .api-card.alt { border-left-color:var(--teal); }
    .api-card-head { display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:6px; }
    .api-name { font-weight:800; font-size:1.02rem; color:var(--text); }
    .api-url { font-size:.78rem; color:var(--muted); word-break:break-all; margin-bottom:12px; }
    .progress-track { height:9px; background:var(--surface-deep); border-radius:999px; overflow:hidden; margin-bottom:10px; border:1px solid var(--border-soft); }
    .progress-fill { height:100%; background:linear-gradient(90deg,#10b981,#2dd4bf); border-radius:999px; }
    .api-stats { display:flex; justify-content:space-between; font-size:.8rem; color:var(--text-secondary); font-weight:600; }
    .toolbar { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; }
    .toolbar h2 { font-size:1.15rem; font-weight:800; color:var(--text); }
    .filter-group { display:flex; flex-wrap:wrap; gap:8px; }
    .filter-btn { background:var(--surface); color:var(--text-secondary); border:1px solid var(--border); padding:7px 14px; border-radius:999px; font-size:.8rem; font-weight:600; cursor:pointer; transition:all .15s ease; }
    .filter-btn:hover { border-color:var(--indigo); color:var(--text); background:var(--indigo-bg); }
    .filter-btn.active { background:#6366f1; color:#fff; border-color:#818cf8; }
    .test-list { display:flex; flex-direction:column; gap:14px; }
    .test-card { border-left:5px solid var(--emerald); overflow:hidden; }
    .test-card.failed { border-left-color:var(--rose); }
    .test-summary { padding:16px 22px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; cursor:pointer; user-select:none; background:var(--surface); transition:background .15s ease; }
    .test-summary:hover { background:#243247; }
    .test-left { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
    .tc-id { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.76rem; font-weight:800; padding:3px 9px; border-radius:7px; background:var(--indigo-bg); color:var(--indigo); border:1px solid var(--indigo-border); }
    .method-pill { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.72rem; font-weight:800; padding:3px 9px; border-radius:7px; }
    .method-GET { background:var(--blue-bg); color:var(--blue); border:1px solid var(--blue-border); }
    .method-POST { background:var(--violet-bg); color:var(--violet); border:1px solid var(--violet-border); }
    .method-PUT, .method-PATCH { background:var(--amber-bg); color:var(--amber-bright); border:1px solid var(--amber-border); }
    .method-DELETE { background:var(--rose-bg); color:var(--rose-bright); border:1px solid var(--rose-border); }
    .cat-pill { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; font-size:.72rem; font-weight:800; padding:3px 9px; border-radius:7px; background:var(--amber-bg); color:var(--amber-bright); border:1px solid var(--amber-border); }
    .api-tag { font-size:.72rem; font-weight:700; padding:3px 9px; border-radius:999px; background:var(--teal-bg); color:var(--teal); border:1px solid var(--teal-border); }
    .test-title { font-weight:700; font-size:.98rem; color:var(--text); }
    .test-right { display:flex; align-items:center; gap:10px; }
    .status-pill { padding:4px 12px; border-radius:999px; font-size:.74rem; font-weight:800; letter-spacing:.04em; }
    .status-pill.passed { background:var(--emerald-bg); color:var(--emerald-bright); border:1px solid var(--emerald-border); }
    .status-pill.failed { background:var(--rose-bg); color:var(--rose-bright); border:1px solid var(--rose-border); }
    .dur-pill { font-size:.78rem; font-weight:700; color:var(--text-secondary); background:var(--surface-soft); border:1px solid var(--border-soft); padding:4px 10px; border-radius:999px; }
    .chevron { color:var(--muted); font-size:.82rem; transition:transform .2s; }
    .test-card.open .chevron { transform:rotate(180deg); }
    .test-details { display:none; padding:18px 22px 22px; border-top:1px solid var(--border); background:var(--surface-soft); }
    .test-card.open .test-details { display:block; }
    .detail-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; margin-bottom:14px; }
    .info-box { background:var(--surface-deep); border:1px solid var(--border-soft); border-radius:12px; padding:11px 14px; }
    .info-box .lbl { font-size:.7rem; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.05em; margin-bottom:4px; }
    .info-box .val { font-size:.86rem; font-weight:600; color:var(--text); word-break:break-word; }
    .callout-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:12px; margin-bottom:14px; }
    .callout { border-radius:12px; padding:12px 15px; font-size:.84rem; line-height:1.5; }
    .callout.blue { background:var(--blue-bg); border:1px solid var(--blue-border); color:#e0f2fe; }
    .callout.blue .callout-title { color:var(--blue); }
    .callout.teal { background:var(--teal-bg); border:1px solid var(--teal-border); color:#ccfbf1; }
    .callout.teal .callout-title { color:var(--teal); }
    .callout-title { font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; margin-bottom:4px; }
    .assertions-title { font-size:.74rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); margin-bottom:8px; }
    .assertions { list-style:none; display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:8px; margin-bottom:16px; }
    .assertions li { font-size:.82rem; font-weight:500; padding:8px 12px; border-radius:10px; background:var(--surface-deep); border:1px solid var(--border-soft); display:flex; align-items:center; gap:8px; color:var(--text-secondary); }
    .assertions li.ok { background:rgba(16,185,129,.08); border-color:var(--emerald-border); color:#d1fae5; }
    .assertions li.bad { background:var(--rose-bg); border-color:var(--rose-border); color:#fecdd3; }
    .code-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:12px; }
    .code-lbl { font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); margin-bottom:6px; }
    pre { background:var(--code-bg); border:1px solid var(--border-soft); border-radius:12px; padding:13px 15px; overflow-x:auto; font-size:.77rem; color:#e2e8f0; max-height:270px; overflow-y:auto; line-height:1.5; }
    .error-box { background:var(--rose-bg); border:1px solid var(--rose-border); color:#fecdd3; border-radius:12px; padding:13px 15px; margin-top:14px; font-family:ui-monospace,Consolas,monospace; font-size:.8rem; white-space:pre-wrap; }
    .footer { padding:16px 22px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:10px; font-size:.78rem; color:var(--muted); background:var(--surface-soft); }
    .footer strong { color:var(--text-secondary); }
    @media print {
      @page { size:A4 portrait; margin:10mm; }
      body { background:#0f172a !important; color:#f1f5f9 !important; padding:0 !important; -webkit-print-color-adjust:exact !important; print-color-adjust:exact !important; }
      .no-print { display:none !important; }
      .card { box-shadow:none !important; break-inside:avoid; page-break-inside:avoid; }
      .test-details { display:block !important; }
      .kpi-grid { grid-template-columns:repeat(5,minmax(0,1fr)) !important; gap:8px !important; }
    }
  </style>
</head>
<body>
  <div class="container">
    <header class="card header-card">
      <div class="header-banner">
        <div>
          <div class="header-pill ${failed > 0 ? 'warn' : ''}">
            <span>${failed === 0 ? '&#10004; All API Checks Passing' : `&#9888; Attention Needed (${failed} Failed)`}</span>
            <span>&middot;</span>
            <span>${escapeHtml(framework)}</span>
          </div>
          <h1>${escapeHtml(title)}</h1>
          <div class="header-sub">
            <span>Target APIs: <strong>Restful-Booker</strong> &amp; <strong>JSONPlaceholder</strong></span>
            <span>Total Suite Time: <strong class="num">${totalDuration} ms</strong></span>
            <span>Pass Rate: <strong class="num">${passRate}%</strong></span>
          </div>
        </div>
        <button type="button" class="print-btn no-print" onclick="window.print()"><span>&#128424; Print / Save as PDF</span></button>
      </div>
      <div class="meta-strip">
        <div class="meta-strip-left">
          <span><span class="status-dot" style="background:${failed === 0 ? '#10b981' : '#f43f5e'};"></span><strong>Execution Status:</strong> ${passed} of ${total} Passed</span>
          <span><strong>Privacy Hygiene:</strong> Sanitized Public Sandbox Evidence Only</span>
          <span><strong>Execution Mode:</strong> Manual On-Demand Run</span>
        </div>
        <span class="num">Generated: ${escapeHtml(generatedAt)}</span>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="card kpi-card"><div class="kpi-top"><span class="kpi-label">Total Tests</span><span class="kpi-icon">&#9776;</span></div><div class="kpi-value num">${total}</div><div class="kpi-foot"><span class="mini-pill">${apisSummary.length} REST APIs</span><span class="kpi-hint">${apisSummary.length ? Math.floor(total / apisSummary.length) : 0} per website</span></div></div>
      <div class="card kpi-card emerald"><div class="kpi-top"><span class="kpi-label">Passed</span><span class="kpi-icon">&#10004;</span></div><div class="kpi-value num">${passed}</div><div class="kpi-foot"><span class="mini-pill">Verified</span><span class="kpi-hint">All checks green</span></div></div>
      <div class="card kpi-card rose"><div class="kpi-top"><span class="kpi-label">Failed</span><span class="kpi-icon">&#10008;</span></div><div class="kpi-value num">${failed}</div><div class="kpi-foot"><span class="mini-pill">${failed === 0 ? 'Zero Defects' : 'Action Needed'}</span><span class="kpi-hint">Error count</span></div></div>
      <div class="card kpi-card indigo"><div class="kpi-top"><span class="kpi-label">Pass Rate</span><span class="kpi-icon">&#9733;</span></div><div class="kpi-value num">${passRate}%</div><div class="kpi-foot"><span class="mini-pill">${passed}/${total} Suite</span><span class="kpi-hint">${negativeCount > 0 ? `${negativeCount} Negative TCs` : 'Reliability'}</span></div></div>
      <div class="card kpi-card teal"><div class="kpi-top"><span class="kpi-label">Avg Latency</span><span class="kpi-icon">&#9201;</span></div><div class="kpi-value num">${avgDuration}<span style="font-size:.95rem;font-weight:700;color:#94a3b8;"> ms</span></div><div class="kpi-foot"><span class="mini-pill">Total ${totalDuration} ms</span></div></div>
    </section>

    <section class="charts-grid">
      <div class="card panel">
        <div class="panel-head">
          <div><h2>Pass / Fail Distribution</h2><div class="panel-sub">Overall API verification health across all test cases</div></div>
          <span class="tag-pill">${passRate}%</span>
        </div>
        <div class="donut-wrap">
          <svg width="196" height="196" viewBox="0 0 196 196">
            <circle cx="98" cy="98" r="72" fill="none" stroke="#0b1220" stroke-width="22" />
            ${failed > 0 ? '<circle cx="98" cy="98" r="72" fill="none" stroke="#f43f5e" stroke-width="22" />' : ''}
            <circle cx="98" cy="98" r="72" fill="none" stroke="#10b981" stroke-width="22" stroke-dasharray="${passArc} ${circumference}" transform="rotate(-90 98 98)" stroke-linecap="butt" />
            <text x="98" y="94" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">${passRate}%</text>
            <text x="98" y="116" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="700">${passed}/${total} PASSED</text>
          </svg>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:#10b981;"></span>Passed (${passed})</span>
            <span class="legend-item"><span class="dot" style="background:#f43f5e;"></span>Failed (${failed})</span>
          </div>
        </div>
      </div>

      <div class="card panel">
        <div class="panel-head">
          <div><h2>API Response Time by Test Case</h2><div class="panel-sub">End-to-end HTTP request latency measured per test case</div></div>
          <span class="tag-pill">Lower is faster</span>
        </div>
        <div class="bar-list">${barsHtml}</div>
      </div>
    </section>

    <section class="api-grid">${apiCardsHtml}</section>

    <section class="toolbar">
      <h2>Detailed API Test Case Verification</h2>
      <div class="filter-group no-print">
        <button class="filter-btn active" onclick="filterTests('all', this)">All (${total})</button>
        <button class="filter-btn" onclick="filterTests('passed', this)">Passed (${passed})</button>
        <button class="filter-btn" onclick="filterTests('failed', this)">Failed (${failed})</button>
        ${negFilterBtn}
        ${apiFilterButtons}
      </div>
    </section>

    <section class="test-list">${cardsHtml}</section>

    <footer class="card footer">
      <span>Generated locally with <strong>${escapeHtml(framework)}</strong> &bull; Free &amp; Open-Source REST API Testing Suite (Restful-Booker &amp; JSONPlaceholder)</span>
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
</html>`;
}

class GraphicalReporter {
  constructor(options = {}) {
    this.outputDir = options.outputDir || path.join(process.cwd(), 'reports', 'playwright-graphical-report');
    this.results = [];
  }

  onTestEnd(test, result) {
    const ann = (test.annotations || []).find((a) => a.type === 'api-meta');
    let meta = {};
    if (ann && ann.description) {
      try {
        meta = JSON.parse(ann.description);
      } catch {
        meta = {};
      }
    }

    const passed = result.status === 'passed';
    const errText = (result.errors || [])
      .map((e) => (e.stack || e.message || String(e)).replace(/\u001b\[[0-9;]*m/g, ''))
      .join('\n\n');

    this.results.push({
      test_id: meta.test_id || test.title,
      name: meta.name || test.title,
      short_name: meta.short_name || test.title,
      api_name: meta.api_name || 'Unknown',
      base_url: meta.base_url || '',
      method: meta.method || 'GET',
      endpoint: meta.endpoint || '',
      expected_status: meta.expected_status || '',
      actual_status: meta.actual_status || 'N/A',
      duration_ms: meta.duration_ms || result.duration || 0,
      description: meta.description || '',
      why_important: meta.why_important || '',
      assertions: meta.assertions || [],
      request_payload: meta.request_payload ?? null,
      response_preview: meta.response_preview ?? null,
      status: passed ? 'passed' : 'failed',
      error_message: passed ? '' : errText,
    });
  }

  onEnd() {
    if (!this.results.length) return;
    fs.mkdirSync(this.outputDir, { recursive: true });
    const jsonPath = path.join(this.outputDir, 'results.json');
    const htmlPath = path.join(this.outputDir, 'api_test_report.html');
    fs.writeFileSync(jsonPath, JSON.stringify(this.results, null, 2), 'utf-8');
    fs.writeFileSync(
      htmlPath,
      buildHtml(this.results, {
        framework: 'Playwright Test Runner (Node.js)',
        title: 'API Testing Graphical Report — Playwright',
      }),
      'utf-8'
    );
    console.log(`\n[REPORT] Playwright Graphical HTML report generated: ${htmlPath}`);
  }
}

module.exports = GraphicalReporter;
