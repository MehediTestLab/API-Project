// @ts-check
const { test, expect } = require('@playwright/test');
const { JsonPlaceholderClient } = require('../../clients/jsonPlaceholderClient');

function recordMeta(testInfo, meta) {
  testInfo.annotations.push({
    type: 'api-meta',
    description: JSON.stringify(meta),
  });
}

test.describe('JSONPlaceholder API Tests (Playwright + API Client Layer)', () => {
  test('TC-03: Retrieve Single Post & Validate Schema (GET /posts/1)', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const endpoint = `${client.baseUrl}/posts/1`;
    const meta = {
      test_id: 'TC-03',
      name: 'Retrieve Single Post & Validate Schema',
      short_name: 'Get Post #1',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '200 OK',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Calls JsonPlaceholderClient.getPost(1) and validates HTTP 200 OK, JSON content type, exact id=1 and userId=1, and non-empty string values for title and body.',
      why_important:
        'Ensures single-resource retrieval returns the exact requested record with a consistent JSON contract expected by client applications.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.getPost(1);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const contentType = (response.headers()['content-type'] || '').toLowerCase();
      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 200', response.status() === 200);
      check('Content-Type header includes application/json', contentType.includes('application/json'));
      check("Returned post 'id' equals 1", data.id === 1);
      check("Returned post 'userId' equals 1", data.userId === 1);
      check(
        "Post 'title' and 'body' are non-empty strings",
        typeof data.title === 'string' &&
          data.title.trim().length > 0 &&
          typeof data.body === 'string' &&
          data.body.trim().length > 0
      );
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-04: Create New Post & Validate 201 Response (POST /posts)', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const endpoint = `${client.baseUrl}/posts`;
    const payload = {
      title: 'API Automation Verification Post (Playwright)',
      body: 'Validating POST /posts contract using Playwright APIRequestContext.',
      userId: 1,
    };

    const meta = {
      test_id: 'TC-04',
      name: 'Create New Post & Validate 201 Response',
      short_name: 'Create New Post',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'POST',
      endpoint,
      expected_status: '201 Created',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Sends a JSON payload via JsonPlaceholderClient.createPost() and validates HTTP 201 Created, echoed title/body/userId fields, and a newly assigned numeric id (101).',
      why_important:
        'Confirms the API correctly processes JSON POST payloads, returns the REST-compliant 201 Created status code, and echoes the created resource with an assigned identifier.',
      assertions: [],
      request_payload: payload,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.createPost(payload);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 201 Created', response.status() === 201);
      check("Echoed 'title' matches submitted payload", data.title === payload.title);
      check("Echoed 'body' matches submitted payload", data.body === payload.body);
      check("Echoed 'userId' matches submitted payload", data.userId === payload.userId);
      check("Response includes generated numeric 'id' (> 100)", Number.isInteger(data.id) && data.id > 100);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-06: Handle Non-Existent Post ID (Negative GET /posts/99999)', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const endpoint = `${client.baseUrl}/posts/99999`;
    const meta = {
      test_id: 'TC-06',
      name: 'Handle Non-Existent Post ID (Negative)',
      short_name: 'Non-Existent Post 404',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '404 Not Found',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Requests a non-existent resource via JsonPlaceholderClient.getPost(99999) and validates HTTP 404 Not Found, JSON content type, and an empty JSON object ({}) payload.',
      why_important:
        'Verifies proper REST error handling for missing resources so clients receive a clean 404 signal instead of misleading 200 responses or unhandled 500 server errors.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.getPost(99999);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const contentType = (response.headers()['content-type'] || '').toLowerCase();
      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 404 Not Found', response.status() === 404);
      check('Content-Type header includes application/json', contentType.includes('application/json'));
      check('Response body is an empty JSON object ({})', JSON.stringify(data) === '{}');
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-08: Partial Update & Strict Schema Contract (PATCH /posts/1)', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const endpoint = `${client.baseUrl}/posts/1`;
    const patchPayload = { title: 'QA Contract Verification — Partial Update (Playwright)' };

    const meta = {
      test_id: 'TC-08',
      name: 'Partial Update & Strict Schema Contract (PATCH /posts/1)',
      short_name: 'PATCH & Schema Contract',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'PATCH',
      endpoint,
      expected_status: '200 OK',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Sends a partial JSON update via JsonPlaceholderClient.patchPost(1, payload), then validates HTTP 200 OK, exact field preservation (id, userId, non-empty body), and strict data types.',
      why_important:
        'Ensures partial updates modify only intended attributes without corrupting untouched fields or breaking downstream JSON schema contracts.',
      assertions: [],
      request_payload: patchPayload,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.patchPost(1, patchPayload);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      const keys = Object.keys(data).sort();
      check('HTTP status code is 200 OK', response.status() === 200);
      check('Response contains exact expected schema keys (id, userId, title, body)', JSON.stringify(keys) === JSON.stringify(['body', 'id', 'title', 'userId']));
      check("Updated 'title' equals submitted PATCH value", data.title === patchPayload.title);
      check("Untouched 'id' (1) and 'userId' (1) remain integers", Number.isInteger(data.id) && data.id === 1 && Number.isInteger(data.userId) && data.userId === 1);
      check("Untouched 'body' remains a preserved non-empty string", typeof data.body === 'string' && data.body.trim().length > 0);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-13: Nested Comments & Query Filter Parity + Email Schema', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const slaMs = 3000;
    const emailPattern = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
    const endpoint = `${client.baseUrl}/posts/1/comments & /comments?postId=1`;

    const meta = {
      test_id: 'TC-13',
      name: 'Nested Comments & Query Filter Parity + Email Schema',
      short_name: 'Nested Comments Parity',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '200 OK (Identical 5 Records)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Fetches comments for Post #1 via both the nested route (/posts/1/comments) and query filter (/comments?postId=1), verifying identical datasets, exact 5-key schema, relational postId=1 integrity, valid email formats, and response-time SLA.',
      why_important:
        'Confirms relational consistency across equivalent API access patterns so frontend clients receive identical records regardless of whether they use nested or query-filtered routes.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const nestedResp = await client.getPostComments(1);
      const queryResp = await client.getCommentsByPostId(1);
      const elapsedMs = Number((performance.now() - start).toFixed(1));

      const nestedData = await nestedResp.json();
      const queryData = await queryResp.json();
      const expectedKeys = ['body', 'email', 'id', 'name', 'postId'];

      meta.duration_ms = elapsedMs;
      meta.actual_status = `Nested: ${nestedResp.status()} | Query: ${queryResp.status()}`;
      meta.response_preview = {
        nested_count: Array.isArray(nestedData) ? nestedData.length : 0,
        query_count: Array.isArray(queryData) ? queryData.length : 0,
        exact_route_parity: JSON.stringify(nestedData) === JSON.stringify(queryData),
        sample_first_comment: Array.isArray(nestedData) && nestedData.length ? nestedData[0] : null,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('Both nested and query routes return HTTP 200 OK', nestedResp.status() === 200 && queryResp.status() === 200);
      check(
        'Nested /posts/1/comments and /comments?postId=1 return identical datasets',
        JSON.stringify(nestedData) === JSON.stringify(queryData) && nestedData.length === 5
      );
      check(
        'Every comment matches exact 5-key schema (postId, id, name, email, body)',
        nestedData.every((c) => JSON.stringify(Object.keys(c).sort()) === JSON.stringify(expectedKeys))
      );
      check('Every comment belongs to postId == 1 (relational integrity)', nestedData.every((c) => c.postId === 1));
      check(
        'Every comment contains a structurally valid email address',
        nestedData.every((c) => typeof c.email === 'string' && emailPattern.test(c.email))
      );
      check(`Combined latency (${elapsedMs} ms) is within ${slaMs} ms SLA`, elapsedMs < slaMs);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-14: Data-Driven Invalid Post ID Boundary Matrix (Negative 404)', async ({ request }, testInfo) => {
    const client = new JsonPlaceholderClient(request);
    const boundaryIds = [0, -1, 'abc', 9999999];
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/posts/{0, -1, abc, 9999999}`;

    const meta = {
      test_id: 'TC-14',
      name: 'Data-Driven Invalid Post ID Boundary Matrix (Negative 404)',
      short_name: 'Boundary Post IDs 404',
      api_name: 'JSONPlaceholder',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '404 Not Found & {} (All 4 Cases)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range post IDs ([0, -1, 'abc', 9999999]) to verify consistent HTTP 404 Not Found responses with empty JSON objects.",
      why_important:
        'Confirms invalid path parameters are handled gracefully across all edge-case inputs without returning partial payloads or 500 server errors.',
      assertions: [],
      request_payload: { boundary_id_matrix: boundaryIds, per_request_sla_ms: slaMs },
      response_preview: null,
    };

    try {
      const matrixResults = [];
      const totalStart = performance.now();
      for (const pid of boundaryIds) {
        const reqStart = performance.now();
        const resp = await client.getPost(pid);
        const reqMs = Number((performance.now() - reqStart).toFixed(1));
        matrixResults.push({
          post_id: pid,
          status_code: resp.status(),
          body: await resp.json(),
          latency_ms: reqMs,
          within_sla: reqMs < slaMs,
        });
      }
      meta.duration_ms = Number((performance.now() - totalStart).toFixed(1));
      meta.actual_status = `Statuses: [${matrixResults.map((r) => r.status_code).join(', ')}]`;
      meta.response_preview = { boundary_matrix_results: matrixResults };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      for (const row of matrixResults) {
        check(
          `GET /posts/${row.post_id} returns HTTP 404 with empty {} (${row.latency_ms} ms)`,
          row.status_code === 404 && JSON.stringify(row.body) === '{}'
        );
      }
      check(`Every boundary request completed within ${slaMs} ms SLA`, matrixResults.every((r) => r.within_sla));
    } finally {
      recordMeta(testInfo, meta);
    }
  });
});
