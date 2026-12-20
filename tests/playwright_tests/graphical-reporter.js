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

class GraphicalHtmlReporter {
  constructor() {
    this.results = [];
  }

  onTestEnd(test, result) {
    const metaAnn = test.annotations.find((a) => a.type === 'api-meta');
    let meta = {};
    if (metaAnn && metaAnn.description) {
      try {
        meta = JSON.parse(metaAnn.description);
      } catch {
        meta = {};
      }
    }

    const passed = result.status === 'passed';
    const errorMsg = result.errors && result.errors.length
      ? result.errors.map((e) => e.stack || e.message || String(e)).join('\n\n')
      : '';

    this.results.push({
      test_id: meta.test_id || test.title,
      name: meta.name || test.title,
      short_name: meta.short_name || test.title,
      api_name: meta.api_name || 'API',
      base_url: meta.base_url || '',
      method: meta.method || 'GET',
      endpoint: meta.endpoint || '',
      expected_status: meta.expected_status || '',
      actual_status: meta.actual_status || 'N/A',
      duration_ms: Number((meta.duration_ms ?? result.duration ?? 0).toFixed(1)),
      description: meta.description || '',
      why_important: meta.why_important || '',
      assertions: Array.isArray(meta.assertions) ? meta.assertions : [],
      request_payload: meta.request_payload ?? null,
      response_preview: meta.response_preview ?? null,
      status: passed ? 'passed' : 'failed',
      error_message: errorMsg,
    });
  }

  onEnd() {
    if (!this.results.length) return;

    const outDir = path.resolve(process.cwd(), 'reports', 'playwright-graphical-report');
    fs.mkdirSync(outDir, { recursive: true });
    fs.writeFileSync(path.join(outDir, 'results.json'), JSON.stringify(this.results, null, 2), 'utf-8');

    const total = this.results.length;
    const passed = this.results.filter((r) => r.status === 'passed').length;
    const failed = total - passed;
    const passRate = total ? Number(((passed / total) * 100).toFixed(1)) : 0;
    const totalDuration = Number(this.results.reduce((s, r) => s + r.duration_ms, 0).toFixed(1));
    const avgDuration = total ? Number((totalDuration / total).toFixed(1)) : 0;
    const maxDur = Math.max(...this.results.map((r) => r.duration_ms), 1);

    const circumference = Number((2 * Math.PI * 70).toFixed(2));
    const passArc = total ? Number((circumference * (passed / total)).toFixed(2)) : 0;
    const generatedAt = new Date().toLocaleString('sv-SE').replace('T', ' ');

    const apiMap = new Map();
    for (const r of this.results) {
      if (!apiMap.has(r.api_name)) apiMap.set(r.api_name, []);
      apiMap.get(r.api_name).push(r);
    }

    const apisSummary = [...apiMap.entries()].map(([name, items]) => {
      const aTotal = items.length;
      const aPass = items.filter((x) => x.status === 'passed').length;
      const aFail = aTotal - aPass;
      const aAvg = Number((items.reduce((s, x) => s + x.duration_ms, 0) / aTotal).toFixed(1));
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

    const barsHtml = this.results
      .map((tc) => {
        const pct = Math.max(6, Number(((tc.duration_ms / maxDur) * 100).toFixed(1)));
        return `
          <div class="bar-row">
            <div class="bar-label" title="${escapeHtml(tc.test_id)}: ${escapeHtml(tc.name)}">${escapeHtml(tc.test_id)} &bull; ${escapeHtml(tc.short_name)}</div>
            <div class="bar-track"><div class="bar-fill ${tc.status}" style="width:${pct}%;"></div></div>
            <div class="bar-val">${tc.duration_ms} ms</div>
          </div>`;
      })
      .join('');

    const apiCardsHtml = apisSummary
      .map(
        (api) => `
      <div class="api-card">
        <div class="api-card-head">
          <span class="api-name">${escapeHtml(api.name)}</span>
          <span class="status-pill ${api.failed === 0 ? 'passed' : 'failed'}">${api.passed}/${api.total} Passed</span>
        </div>
        <div class="api-url mono">${escapeHtml(api.base_url)}</div>
        <div class="progress-track"><div class="progress-fill" style="width:${api.pass_rate}%;"></div></div>
        <div class="api-stats"><span>Pass rate: ${api.pass_rate}%</span><span>Avg time: ${api.avg_ms} ms</span></div>
      </div>`
      )
      .join('');

    const apiFilterButtons = apisSummary
      .map(
        (api) =>
          `<button class="filter-btn" onclick="filterTests('api:${escapeHtml(api.name)}', this)">${escapeHtml(api.name)}</button>`
      )
      .join('');

    const cardsHtml = this.results
      .map((tc) => {
        const assertionsHtml = tc.assertions.length
          ? `<ul class="assertions">${tc.assertions
              .map(
                (a) =>
                  `<li><span style="color:${a.passed ? '#22c55e' : '#ef4444'};font-weight:700;">${
                    a.passed ? '&#10004;' : '&#10008;'
                  }</span><span>${escapeHtml(a.label)}</span></li>`
              )
              .join('')}</ul>`
          : '';

        const reqHtml = tc.request_payload
          ? `<div><div class="kpi-label" style="margin-bottom:6px;">Request Payload</div><pre>${escapeHtml(
              prettyJson(tc.request_payload)
            )}</pre></div>`
          : '';

        const resHtml = tc.response_preview
          ? `<div><div class="kpi-label" style="margin-bottom:6px;">Actual Response Preview</div><pre>${escapeHtml(
              prettyJson(tc.response_preview)
            )}</pre></div>`
          : '';

        const errHtml = tc.error_message
          ? `<div class="error-box"><strong>Error Details:</strong>\n${escapeHtml(tc.error_message)}</div>`
          : '';

        return `
      <div class="test-card ${tc.status} open" data-status="${tc.status}" data-api="${escapeHtml(tc.api_name)}">
        <div class="test-summary" onclick="this.parentElement.classList.toggle('open')">
          <div class="test-left">
            <span class="tc-id">${escapeHtml(tc.test_id)}</span>
            <span class="method-pill method-${escapeHtml(tc.method)}">${escapeHtml(tc.method)}</span>
            <span class="test-title">${escapeHtml(tc.name)}</span>
          </div>
          <div class="test-right">
            <span class="dur-pill">${tc.duration_ms} ms</span>
            <span class="status-pill ${tc.status}">${tc.status.toUpperCase()}</span>
            <span class="chevron">&#9660;</span>
          </div>
        </div>
        <div class="test-details">
          <div class="detail-grid">
            <div class="info-box"><div class="lbl">Target API</div><div class="val">${escapeHtml(tc.api_name)}</div></div>
            <div class="info-box"><div class="lbl">Endpoint</div><div class="val mono">${escapeHtml(tc.endpoint)}</div></div>
            <div class="info-box"><div class="lbl">HTTP Status (Expected &rarr; Actual)</div><div class="val mono">${escapeHtml(
              tc.expected_status
            )} &rarr; <strong>${escapeHtml(tc.actual_status)}</strong></div></div>
            <div class="info-box"><div class="lbl">Response Time</div><div class="val mono">${tc.duration_ms} ms</div></div>
          </div>
          <div class="why-box">
            <strong>What it checks:</strong> ${escapeHtml(tc.description)}<br />
            <strong>Why it matters:</strong> ${escapeHtml(tc.why_important)}
          </div>
          ${assertionsHtml}
          <div class="code-grid">${reqHtml}${resHtml}</div>
          ${errHtml}
        </div>
      </div>`;
      })
      .join('');

    const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>API Testing Graphical Report — Playwright</title>
  <style>
    :root { --bg:#0f172a; --surface:#1e293b; --border:#334155; --text:#f1f5f9; --muted:#94a3b8; --pass:#22c55e; --pass-bg:rgba(34,197,94,.14); --fail:#ef4444; --fail-bg:rgba(239,68,68,.15); --accent:#38bdf8; --accent-2:#818cf8; }
    * { box-sizing:border-box; margin:0; padding:0; }
    body { font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Inter,sans-serif; background:linear-gradient(180deg,#0b1220 0%,#0f172a 100%); color:var(--text); line-height:1.55; padding:28px 20px 60px; min-height:100vh; }
    .container { max-width:1180px; margin:0 auto; }
    .header { background:linear-gradient(135deg,#1e293b 0%,#1e1b4b 100%); border:1px solid var(--border); border-radius:16px; padding:26px 30px; margin-bottom:24px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:16px; box-shadow:0 10px 30px rgba(0,0,0,.25); }
    .header h1 { font-size:1.65rem; font-weight:700; }
    .header .subtitle { color:var(--muted); font-size:.92rem; margin-top:4px; }
    .meta-badges { display:flex; flex-wrap:wrap; gap:10px; }
    .badge { display:inline-flex; align-items:center; padding:6px 12px; border-radius:999px; font-size:.8rem; font-weight:600; background:rgba(129,140,248,.16); color:#a5b4fc; border:1px solid rgba(129,140,248,.35); }
    .badge.neutral { background:rgba(148,163,184,.14); color:#cbd5e1; border-color:rgba(148,163,184,.25); }
    .kpi-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:16px; margin-bottom:24px; }
    .kpi-card { background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:20px 22px; position:relative; overflow:hidden; }
    .kpi-card::before { content:""; position:absolute; top:0; left:0; right:0; height:3px; background:var(--accent); }
    .kpi-card.pass::before { background:var(--pass); } .kpi-card.fail::before { background:var(--fail); } .kpi-card.rate::before { background:var(--accent-2); }
    .kpi-label { font-size:.82rem; color:var(--muted); text-transform:uppercase; letter-spacing:.06em; font-weight:600; }
    .kpi-value { font-size:2.1rem; font-weight:800; margin-top:6px; }
    .kpi-sub { font-size:.8rem; color:var(--muted); margin-top:2px; }
    .kpi-card.pass .kpi-value { color:var(--pass); } .kpi-card.fail .kpi-value { color:var(--fail); }
    .charts-grid { display:grid; grid-template-columns:320px 1fr; gap:18px; margin-bottom:24px; }
    @media (max-width:860px) { .charts-grid { grid-template-columns:1fr; } }
    .panel { background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:22px; }
    .panel h2 { font-size:1rem; font-weight:700; margin-bottom:16px; display:flex; align-items:center; justify-content:space-between; }
    .donut-wrap { display:flex; flex-direction:column; align-items:center; gap:14px; }
    .legend { display:flex; gap:18px; font-size:.85rem; }
    .legend-item { display:inline-flex; align-items:center; gap:6px; color:#cbd5e1; }
    .dot { width:10px; height:10px; border-radius:50%; display:inline-block; }
    .bar-list { display:flex; flex-direction:column; gap:14px; }
    .bar-row { display:grid; grid-template-columns:205px 1fr 78px; align-items:center; gap:12px; font-size:.86rem; }
    .bar-label { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; color:#e2e8f0; font-weight:500; }
    .bar-track { background:#0f172a; border-radius:999px; height:14px; overflow:hidden; border:1px solid var(--border); }
    .bar-fill { height:100%; border-radius:999px; }
    .bar-fill.pass { background:linear-gradient(90deg,#818cf8,#22c55e); } .bar-fill.fail { background:linear-gradient(90deg,#f97316,#ef4444); }
    .bar-val { text-align:right; color:var(--muted); font-weight:600; }
    .api-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; margin-bottom:24px; }
    .api-card { background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:18px 20px; }
    .api-card-head { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; }
    .api-name { font-weight:700; font-size:1rem; }
    .api-url { font-size:.78rem; color:var(--muted); word-break:break-all; margin-bottom:10px; }
    .progress-track { height:8px; background:#0f172a; border-radius:999px; overflow:hidden; margin:10px 0 8px; }
    .progress-fill { height:100%; background:var(--pass); border-radius:999px; }
    .api-stats { display:flex; justify-content:space-between; font-size:.82rem; color:var(--muted); }
    .toolbar { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; margin-bottom:14px; }
    .toolbar h2 { font-size:1.15rem; font-weight:700; }
    .filter-group { display:flex; flex-wrap:wrap; gap:8px; }
    .filter-btn { background:var(--surface); color:#cbd5e1; border:1px solid var(--border); padding:6px 14px; border-radius:8px; font-size:.82rem; font-weight:600; cursor:pointer; }
    .filter-btn.active { background:var(--accent); color:#0f172a; border-color:var(--accent); }
    .test-list { display:flex; flex-direction:column; gap:14px; }
    .test-card { background:var(--surface); border:1px solid var(--border); border-left:4px solid var(--pass); border-radius:12px; overflow:hidden; }
    .test-card.failed { border-left-color:var(--fail); }
    .test-summary { padding:16px 20px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; cursor:pointer; }
    .test-left { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
    .tc-id { font-family:ui-monospace,Consolas,monospace; font-size:.78rem; font-weight:700; padding:3px 8px; border-radius:6px; background:#0f172a; color:var(--accent); border:1px solid var(--border); }
    .method-pill { font-family:ui-monospace,Consolas,monospace; font-size:.74rem; font-weight:800; padding:3px 8px; border-radius:6px; }
    .method-GET { background:rgba(56,189,248,.16); color:#38bdf8; } .method-POST { background:rgba(168,85,247,.18); color:#c084fc; }
    .test-title { font-weight:650; font-size:.98rem; }
    .test-right { display:flex; align-items:center; gap:10px; }
    .status-pill { padding:4px 11px; border-radius:999px; font-size:.76rem; font-weight:700; }
    .status-pill.passed { background:var(--pass-bg); color:var(--pass); border:1px solid rgba(34,197,94,.35); }
    .status-pill.failed { background:var(--fail-bg); color:var(--fail); border:1px solid rgba(239,68,68,.4); }
    .dur-pill { font-size:.8rem; color:var(--muted); }
    .chevron { color:var(--muted); font-size:.85rem; transition:transform .2s; }
    .test-card.open .chevron { transform:rotate(180deg); }
    .test-details { display:none; padding:0 20px 20px; border-top:1px solid var(--border); background:#172033; }
    .test-card.open .test-details { display:block; }
    .detail-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:12px; margin:16px 0; }
    .info-box { background:var(--surface); border:1px solid var(--border); border-radius:10px; padding:12px 14px; }
    .info-box .lbl { font-size:.74rem; color:var(--muted); text-transform:uppercase; margin-bottom:4px; }
    .info-box .val { font-size:.88rem; word-break:break-word; }
    .mono { font-family:ui-monospace,Consolas,monospace; font-size:.82rem; }
    .why-box { background:rgba(129,140,248,.09); border:1px solid rgba(129,140,248,.25); border-radius:10px; padding:12px 14px; margin-bottom:14px; font-size:.88rem; }
    .assertions { list-style:none; display:flex; flex-direction:column; gap:6px; margin-bottom:14px; }
    .assertions li { font-size:.85rem; padding:7px 10px; border-radius:8px; background:var(--surface); border:1px solid var(--border); display:flex; align-items:center; gap:8px; }
    .code-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:12px; }
    pre { background:#0b1220; border:1px solid var(--border); border-radius:10px; padding:12px 14px; overflow-x:auto; font-size:.78rem; color:#e2e8f0; max-height:280px; overflow-y:auto; }
    .error-box { background:var(--fail-bg); border:1px solid rgba(239,68,68,.45); color:#fecaca; border-radius:10px; padding:12px 14px; margin-top:14px; font-family:ui-monospace,Consolas,monospace; font-size:.8rem; white-space:pre-wrap; }
    .footer { text-align:center; color:var(--muted); font-size:.8rem; margin-top:34px; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div>
        <h1>API Testing Graphical Report &mdash; Playwright</h1>
        <div class="subtitle">Automated REST API Verification &bull; Restful-Booker &amp; JSONPlaceholder</div>
      </div>
      <div class="meta-badges">
        <span class="badge">Playwright Test Runner (Node.js)</span>
        <span class="badge neutral">Run: ${escapeHtml(generatedAt)}</span>
        <span class="badge neutral">Duration: ${totalDuration} ms</span>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card"><div class="kpi-label">Total Test Cases</div><div class="kpi-value">${total}</div><div class="kpi-sub">Across ${apisSummary.length} REST APIs</div></div>
      <div class="kpi-card pass"><div class="kpi-label">Passed</div><div class="kpi-value">${passed}</div><div class="kpi-sub">All assertions satisfied</div></div>
      <div class="kpi-card fail"><div class="kpi-label">Failed</div><div class="kpi-value">${failed}</div><div class="kpi-sub">${failed === 0 ? 'Zero defects detected' : 'Needs investigation'}</div></div>
      <div class="kpi-card rate"><div class="kpi-label">Pass Rate</div><div class="kpi-value">${passRate}%</div><div class="kpi-sub">Avg response: ${avgDuration} ms</div></div>
    </div>

    <div class="charts-grid">
      <div class="panel">
        <h2>Pass / Fail Distribution</h2>
        <div class="donut-wrap">
          <svg width="190" height="190" viewBox="0 0 190 190">
            <circle cx="95" cy="95" r="70" fill="none" stroke="#ef4444" stroke-width="22" />
            <circle cx="95" cy="95" r="70" fill="none" stroke="#22c55e" stroke-width="22" stroke-dasharray="${passArc} ${circumference}" transform="rotate(-90 95 95)" />
            <text x="95" y="92" text-anchor="middle" fill="#f1f5f9" font-size="28" font-weight="800">${passRate}%</text>
            <text x="95" y="114" text-anchor="middle" fill="#94a3b8" font-size="12" font-weight="600">${passed}/${total} PASSED</text>
          </svg>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:#22c55e;"></span>Passed (${passed})</span>
            <span class="legend-item"><span class="dot" style="background:#ef4444;"></span>Failed (${failed})</span>
          </div>
        </div>
      </div>
      <div class="panel">
        <h2>Response Time by Test Case <span style="font-size:.78rem;color:var(--muted);font-weight:500;">Lower is faster</span></h2>
        <div class="bar-list">${barsHtml}</div>
      </div>
    </div>

    <div class="api-grid">${apiCardsHtml}</div>

    <div class="toolbar">
      <h2>Detailed Test Case Results</h2>
      <div class="filter-group">
        <button class="filter-btn active" onclick="filterTests('all', this)">All (${total})</button>
        <button class="filter-btn" onclick="filterTests('passed', this)">Passed (${passed})</button>
        <button class="filter-btn" onclick="filterTests('failed', this)">Failed (${failed})</button>
        ${apiFilterButtons}
      </div>
    </div>

    <div class="test-list">${cardsHtml}</div>

    <div class="footer">
      Generated locally with Playwright Test Runner &bull; Official interactive report also in reports/playwright-report/index.html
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
</html>`;

    const reportPath = path.join(outDir, 'api_test_report.html');
    fs.writeFileSync(reportPath, html, 'utf-8');
    console.log(`\n[REPORT] Playwright Graphical HTML report generated: ${reportPath}`);
  }
}

module.exports = GraphicalHtmlReporter;
