// @ts-check
const { test, expect } = require('@playwright/test');
const { DummyJsonClient } = require('../../clients/dummyJsonClient');

function recordMeta(testInfo, meta) {
  testInfo.annotations.push({
    type: 'api-meta',
    description: JSON.stringify(meta),
  });
}

test.describe('DummyJSON API Tests (Playwright + API Client Layer)', () => {
  test('TC-15: JWT Bearer Token Authentication & Protected Profile (POST /auth/login -> GET /auth/me)', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/auth/login -> GET /auth/me`;
    const meta = {
      test_id: 'TC-15',
      name: 'JWT Bearer Token Authentication & Protected Profile (POST /auth/login -> GET /auth/me)',
      short_name: 'JWT Bearer Auth Flow',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'POST',
      endpoint,
      expected_status: 'Login 200 (JWT) | /auth/me 200',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Fetches a public sandbox user dynamically, authenticates via POST /auth/login, validates the 3-segment JWT accessToken structure, and sends Authorization: Bearer <token> to GET /auth/me to confirm identity resolution.',
      why_important:
        'Validates modern stateless JWT Bearer authentication end-to-end, confirming token issuance and protected route authorization without storing hardcoded secrets.',
      assertions: [],
      request_payload: {
        auth_flow: 'Dynamic sandbox user -> POST /auth/login -> GET /auth/me (Bearer JWT)',
        credentials: '***fetched dynamically from public sandbox***',
      },
      response_preview: null,
    };

    try {
      const start = performance.now();
      const usersResp = await client.getUsers(1);
      const sampleUser = (await usersResp.json()).users[0];

      const loginResp = await client.login(sampleUser.username, sampleUser.password);
      const loginData = loginResp.status() === 200 ? await loginResp.json() : {};
      const accessToken = loginData?.accessToken || null;

      let meResp = null;
      let meData = null;
      if (accessToken) {
        meResp = await client.getAuthMe(accessToken);
        if (meResp.status() === 200) {
          meData = await meResp.json();
        }
      }

      const elapsedMs = Number((performance.now() - start).toFixed(1));
      const jwtSegments = typeof accessToken === 'string' ? accessToken.split('.').length : 0;

      meta.duration_ms = elapsedMs;
      meta.actual_status = `Login: ${loginResp.status()} | /auth/me: ${meResp ? meResp.status() : 'N/A'}`;
      meta.response_preview = {
        client_layer: 'DummyJsonClient',
        authenticated_user_id: meData?.id ?? null,
        authenticated_username: meData?.username ?? null,
        jwt_segment_count: jwtSegments,
        access_token_masked: typeof accessToken === 'string' ? `${accessToken.slice(0, 10)}...***redacted***` : null,
        refresh_token_received: Boolean(loginData?.refreshToken),
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('POST /auth/login returns HTTP 200 OK', loginResp.status() === 200);
      check('Issued accessToken has valid 3-segment JWT format (header.payload.signature)', jwtSegments === 3);
      check('Response also includes a non-empty refreshToken', typeof loginData.refreshToken === 'string' && loginData.refreshToken.length > 20);
      check('Protected GET /auth/me with Bearer token returns HTTP 200 OK', Boolean(meResp && meResp.status() === 200));
      check(
        'Authenticated profile matches logged-in user id and username',
        Boolean(meData && meData.id === sampleUser.id && meData.username === sampleUser.username)
      );
      check(`Full JWT auth chain (${elapsedMs} ms) completed within ${slaMs} ms SLA`, elapsedMs < slaMs);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-16: Reject Invalid JWT Login Credentials (Negative 400)', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const endpoint = `${client.baseUrl}/auth/login`;
    const meta = {
      test_id: 'TC-16',
      name: 'Reject Invalid JWT Login Credentials (Negative 400)',
      short_name: 'Invalid JWT Login 400',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'POST',
      endpoint,
      expected_status: '400 Bad Request',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Sends wrong credentials to DummyJsonClient.login() and verifies HTTP 400 Bad Request, 'Invalid credentials' error message, and absence of any accessToken.",
      why_important:
        'Ensures failed authentication attempts return clean 4xx client errors without issuing tokens or leaking internal authentication details.',
      assertions: [],
      request_payload: { username: 'emilys', password: '***redacted***' },
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.login('emilys', 'wrong_qa_password_999');
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 400 Bad Request', response.status() === 400);
      check("Error message indicates 'Invalid credentials'", String(data.message || '').toLowerCase().includes('invalid credentials'));
      check(
        'Response does NOT contain accessToken or refreshToken',
        !Object.prototype.hasOwnProperty.call(data, 'accessToken') && !Object.prototype.hasOwnProperty.call(data, 'refreshToken')
      );
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-17: Reject Unauthenticated Protected Profile Request (Negative 401)', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const endpoint = `${client.baseUrl}/auth/me`;
    const meta = {
      test_id: 'TC-17',
      name: 'Reject Unauthenticated Protected Profile Request (Negative 401)',
      short_name: 'Missing Bearer 401',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '401 Unauthorized',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Calls DummyJsonClient.getAuthMe(null) without an Authorization header and verifies HTTP 401 Unauthorized with 'Access Token is required'.",
      why_important:
        'Confirms strict authentication middleware protection on private user profile endpoints so unauthenticated callers cannot read protected account data.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.getAuthMe(null);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 401 Unauthorized', response.status() === 401);
      check('Error message requires an access token', String(data.message || '').toLowerCase().includes('token'));
      check(
        'Protected user profile fields (email/username) are not exposed',
        !Object.prototype.hasOwnProperty.call(data, 'email') && !Object.prototype.hasOwnProperty.call(data, 'username')
      );
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-18: Products Pagination, Ascending Price Sort & Schema SLA', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/products?limit=5&skip=5&sortBy=price&order=asc`;
    const meta = {
      test_id: 'TC-18',
      name: 'Products Pagination, Ascending Price Sort & Schema SLA',
      short_name: 'Pagination & Price Sort',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '200 OK (5 Sorted Items)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Calls GET /products?limit=5&skip=5&sortBy=price&order=asc and validates pagination metadata (limit, skip, total), strictly non-decreasing price order, product schema fields, and latency SLA.',
      why_important:
        'Ensures e-commerce catalog pagination and server-side sorting behave deterministically without returning misaligned pages or broken sort orders.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.getProducts({ limit: 5, skip: 5, sortBy: 'price', order: 'asc' });
      const elapsedMs = Number((performance.now() - start).toFixed(1));

      const data = await response.json();
      const products = Array.isArray(data.products) ? data.products : [];
      const prices = products.map((p) => p.price);
      const sortedPrices = [...prices].sort((a, b) => a - b);
      const requiredFields = ['id', 'title', 'price', 'category', 'rating', 'stock'];

      meta.duration_ms = elapsedMs;
      meta.actual_status = `${response.status()} ${response.statusText()}`;
      meta.response_preview = {
        total_catalog_items: data.total,
        skip: data.skip,
        limit: data.limit,
        returned_count: products.length,
        sorted_prices_asc: prices,
        sample_titles: products.map((p) => p.title),
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 200 OK', response.status() === 200);
      check('Pagination metadata matches limit=5, skip=5, total>5', data.limit === 5 && data.skip === 5 && Number.isInteger(data.total) && data.total > 5);
      check('Returned exactly 5 products in page slice', products.length === 5);
      check('Prices are sorted in ascending (non-decreasing) order', JSON.stringify(prices) === JSON.stringify(sortedPrices));
      check(
        'Every product contains required schema fields (id, title, price, category, rating, stock)',
        products.every((p) => requiredFields.every((f) => Object.prototype.hasOwnProperty.call(p, f)))
      );
      check(`Response latency (${elapsedMs} ms) is within ${slaMs} ms SLA`, elapsedMs < slaMs);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-19: Full-Text Product Search & Payload Integrity (GET /products/search)', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const slaMs = 3000;
    const query = 'phone';
    const endpoint = `${client.baseUrl}/products/search?q=${query}`;
    const meta = {
      test_id: 'TC-19',
      name: 'Full-Text Product Search & Payload Integrity (GET /products/search)',
      short_name: 'Product Search Query',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '200 OK (Matched Results)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Queries GET /products/search?q=phone via DummyJsonClient.searchProducts() and validates non-empty search results, consistent total count, valid numeric prices, and latency SLA.',
      why_important:
        'Verifies search indexing and query relevance so storefront search endpoints return well-structured, valid product records quickly.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.searchProducts(query);
      const elapsedMs = Number((performance.now() - start).toFixed(1));

      const data = await response.json();
      const products = Array.isArray(data.products) ? data.products : [];

      meta.duration_ms = elapsedMs;
      meta.actual_status = `${response.status()} ${response.statusText()}`;
      meta.response_preview = {
        query,
        total_matches: data.total,
        returned_count: products.length,
        sample_top_5: products.slice(0, 5).map((p) => ({ id: p.id, title: p.title, price: p.price })),
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 200 OK', response.status() === 200);
      check('Search returns a non-empty list of matching products', products.length > 0);
      check("Reported 'total' is >= returned product count", Number.isInteger(data.total) && data.total >= products.length);
      check(
        'Every matched product has positive numeric id, non-empty title, and positive price',
        products.every(
          (p) =>
            Number.isInteger(p.id) &&
            p.id > 0 &&
            typeof p.title === 'string' &&
            p.title.trim().length > 0 &&
            typeof p.price === 'number' &&
            p.price > 0
        )
      );
      check(`Response latency (${elapsedMs} ms) is within ${slaMs} ms SLA`, elapsedMs < slaMs);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-20: Data-Driven Invalid Product ID Boundary Matrix (Negative 404)', async ({ request }, testInfo) => {
    const client = new DummyJsonClient(request);
    const boundaryIds = [0, -1, 'abc', 99999];
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/products/{0, -1, abc, 99999}`;
    const meta = {
      test_id: 'TC-20',
      name: 'Data-Driven Invalid Product ID Boundary Matrix (Negative 404)',
      short_name: 'Boundary Product IDs 404',
      api_name: 'DummyJSON',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '404 Not Found (All 4 Cases)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range product IDs ([0, -1, 'abc', 99999]) to verify consistent HTTP 404 Not Found error payloads and SLA.",
      why_important:
        'Verifies product detail endpoints reject malformed or missing IDs consistently with actionable JSON error messages rather than 500 server failures.',
      assertions: [],
      request_payload: { boundary_id_matrix: boundaryIds, per_request_sla_ms: slaMs },
      response_preview: null,
    };

    try {
      const matrixResults = [];
      const totalStart = performance.now();
      for (const pid of boundaryIds) {
        const reqStart = performance.now();
        const resp = await client.getProduct(pid);
        const reqMs = Number((performance.now() - reqStart).toFixed(1));
        const body = await resp.json();
        matrixResults.push({
          product_id: pid,
          status_code: resp.status(),
          message: body?.message ?? null,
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
          `GET /products/${row.product_id} returns HTTP 404 with 'not found' message (${row.latency_ms} ms)`,
          row.status_code === 404 && String(row.message || '').toLowerCase().includes('not found')
        );
      }
      check(`Every boundary request completed within ${slaMs} ms SLA`, matrixResults.every((r) => r.within_sla));
    } finally {
      recordMeta(testInfo, meta);
    }
  });
});
