// @ts-check
const { test, expect } = require('@playwright/test');
const { RestfulBookerClient } = require('../../clients/restfulBookerClient');

function recordMeta(testInfo, meta) {
  testInfo.annotations.push({
    type: 'api-meta',
    description: JSON.stringify(meta),
  });
}

test.describe('Restful-Booker API Tests (Playwright + API Client Layer)', () => {
  test('TC-01: Retrieve All Booking IDs (GET /booking)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const endpoint = `${client.baseUrl}/booking`;
    const meta = {
      test_id: 'TC-01',
      name: 'Retrieve All Booking IDs',
      short_name: 'Get Booking IDs',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '200 OK',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Calls RestfulBookerClient.getBookingIds() and validates HTTP 200 status, JSON content type, non-empty array response, and valid positive integer bookingid fields.',
      why_important:
        'Confirms the Restful-Booker service is reachable and its core listing endpoint returns a structurally valid list of booking identifiers.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.getBookingIds();
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const contentType = (response.headers()['content-type'] || '').toLowerCase();
      const data = await response.json();
      meta.response_preview = {
        client_layer: 'RestfulBookerClient.getBookingIds()',
        total_booking_ids_returned: Array.isArray(data) ? data.length : 0,
        sample_first_5_items: Array.isArray(data) ? data.slice(0, 5) : data,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 200', response.status() === 200);
      check('Content-Type header includes application/json', contentType.includes('application/json'));
      check('Response body is a non-empty array', Array.isArray(data) && data.length > 0);
      check(
        "Every item contains a positive integer 'bookingid'",
        data.every((item) => item && Number.isInteger(item.bookingid) && item.bookingid > 0)
      );
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-02: Create New Booking & Verify Persistence (POST /booking -> GET /booking/:id)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const payload = {
      firstname: 'Alex',
      lastname: 'QA-Playwright',
      totalprice: 275,
      depositpaid: true,
      bookingdates: {
        checkin: '2026-12-20',
        checkout: '2026-12-25',
      },
      additionalneeds: 'Breakfast',
    };

    const meta = {
      test_id: 'TC-02',
      name: 'Create New Booking & Verify Persistence',
      short_name: 'Create & Verify Booking',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'POST',
      endpoint: `${client.baseUrl}/booking -> GET /booking/:id`,
      expected_status: '200 OK (POST & GET)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Creates a new booking through RestfulBookerClient.createBooking(), validates the generated bookingid and echoed payload, then calls getBooking() to confirm persistence.',
      why_important:
        'Verifies end-to-end write and read data integrity (CRUD persistence) across both creation and retrieval endpoints.',
      assertions: [],
      request_payload: payload,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const createResp = await client.createBooking(payload);
      const createData = await createResp.json();
      const bookingId = createData?.bookingid;

      let verifyResp = null;
      let verifyData = null;
      if (createResp.status() === 200 && Number.isInteger(bookingId)) {
        verifyResp = await client.getBooking(bookingId);
        if (verifyResp.status() === 200) {
          verifyData = await verifyResp.json();
        }
      }

      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      const verifyStatus = verifyResp ? `${verifyResp.status()} ${verifyResp.statusText()}` : 'Not Executed';
      meta.actual_status = `POST: ${createResp.status()} ${createResp.statusText()} | GET: ${verifyStatus}`;
      meta.response_preview = {
        post_response: createData,
        get_verification_response: verifyData,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('POST /booking returns HTTP 200', createResp.status() === 200);
      check("Response returns a valid positive integer 'bookingid'", Number.isInteger(bookingId) && bookingId > 0);
      check(
        'POST response echoes exact booking fields',
        JSON.stringify(createData?.booking) === JSON.stringify(payload)
      );
      check(`GET /booking/${bookingId} returns HTTP 200`, Boolean(verifyResp && verifyResp.status() === 200));
      check(
        'Persisted booking data matches submitted payload',
        JSON.stringify(verifyData) === JSON.stringify(payload)
      );
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-05: Reject Unauthorized Booking Deletion (Negative DELETE /booking/1)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const endpoint = `${client.baseUrl}/booking/1`;
    const meta = {
      test_id: 'TC-05',
      name: 'Reject Unauthorized Booking Deletion (Negative)',
      short_name: 'Unauthorized Delete',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'DELETE',
      endpoint,
      expected_status: '403 Forbidden',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Calls RestfulBookerClient.deleteBooking(1, null) without an authentication token and verifies the API blocks the destructive request with HTTP 403 Forbidden.',
      why_important:
        'Confirms access-control enforcement on destructive endpoints so unauthenticated callers cannot delete existing customer bookings.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.deleteBooking(1, null);
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const bodyText = (await response.text()).trim();
      meta.response_preview = {
        status_code: response.status(),
        reason: response.statusText(),
        body_text: bodyText,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 403 Forbidden', response.status() === 403);
      check("Response body explicitly indicates 'Forbidden'", bodyText.toLowerCase().includes('forbidden'));
      check('Destructive request does not return a 2xx success status', response.status() < 200 || response.status() >= 300);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-07: Authenticated Full CRUD Lifecycle (Auth -> POST -> PUT -> DELETE -> 404)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const initialPayload = {
      firstname: 'Jordan',
      lastname: 'Lifecycle-PW',
      totalprice: 310,
      depositpaid: true,
      bookingdates: { checkin: '2026-12-22', checkout: '2026-12-26' },
      additionalneeds: 'Late Checkout',
    };
    const updatedPayload = {
      firstname: 'Jordan',
      lastname: 'Lifecycle-Updated',
      totalprice: 420,
      depositpaid: false,
      bookingdates: { checkin: '2026-12-23', checkout: '2026-12-28' },
      additionalneeds: 'Airport Shuttle',
    };

    const meta = {
      test_id: 'TC-07',
      name: 'Authenticated Full CRUD Lifecycle (Auth -> POST -> PUT -> DELETE -> 404)',
      short_name: 'Auth Full CRUD Chain',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'PUT',
      endpoint: `${client.baseUrl}/auth -> /booking -> PUT/DELETE/GET /booking/:id`,
      expected_status: 'Auth 200 | POST 200 | PUT 200 | DEL 201 | GET 404',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Executes the complete authenticated REST lifecycle through RestfulBookerClient: authenticate() -> createBooking() -> updateBooking() -> deleteBooking() -> getBooking() 404.',
      why_important:
        'Validates end-to-end stateful request chaining, token-based authorization, update integrity, and permanent deletion cleanup across a clean API Client Layer.',
      assertions: [],
      request_payload: {
        step_1_auth: 'RestfulBookerClient.authenticate() (public sandbox credentials)',
        step_2_create: initialPayload,
        step_3_update_put: updatedPayload,
      },
      response_preview: null,
    };

    try {
      const start = performance.now();
      const authResp = await client.authenticate();
      const authJson = authResp.status() === 200 ? await authResp.json() : {};
      const token = authJson?.token || null;

      const createResp = await client.createBooking(initialPayload);
      const createData = createResp.status() === 200 ? await createResp.json() : {};
      const bookingId = createData?.bookingid;

      let putResp = null;
      let putData = null;
      let delResp = null;
      let verifyDelResp = null;

      if (Number.isInteger(bookingId) && token) {
        putResp = await client.updateBooking(bookingId, updatedPayload, token);
        if (putResp.status() === 200) {
          putData = await putResp.json();
        }
        delResp = await client.deleteBooking(bookingId, token);
        verifyDelResp = await client.getBooking(bookingId);
      }

      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `Auth ${authResp.status()} | POST ${createResp.status()} | PUT ${
        putResp ? putResp.status() : 'N/A'
      } | DEL ${delResp ? delResp.status() : 'N/A'} | GET ${verifyDelResp ? verifyDelResp.status() : 'N/A'}`;
      meta.response_preview = {
        client_layer: 'RestfulBookerClient',
        auth_token_received: Boolean(token),
        auth_token_masked: token ? `${String(token).slice(0, 3)}***masked***` : null,
        created_booking_id: bookingId,
        put_updated_booking: putData,
        delete_status: delResp ? `${delResp.status()} ${delResp.statusText()}` : null,
        post_delete_get_status: verifyDelResp ? `${verifyDelResp.status()} ${verifyDelResp.statusText()}` : null,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('POST /auth returns HTTP 200 with non-empty token', authResp.status() === 200 && Boolean(token));
      check('POST /booking returns HTTP 200 with positive bookingid', createResp.status() === 200 && Number.isInteger(bookingId) && bookingId > 0);
      check(`Authenticated PUT /booking/${bookingId} returns HTTP 200`, Boolean(putResp && putResp.status() === 200));
      check('PUT response reflects all updated booking fields', JSON.stringify(putData) === JSON.stringify(updatedPayload));
      check(`Authenticated DELETE /booking/${bookingId} returns HTTP 201`, Boolean(delResp && delResp.status() === 201));
      check(`Subsequent GET /booking/${bookingId} confirms HTTP 404 Not Found`, Boolean(verifyDelResp && verifyDelResp.status() === 404));
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-09: Service Health Check & Latency SLA (GET /ping)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/ping`;
    const meta = {
      test_id: 'TC-09',
      name: 'Service Health Check & Latency SLA (GET /ping)',
      short_name: 'Health Check & SLA',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '201 Created (< 3000 ms)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Calls RestfulBookerClient.ping() to confirm the API liveness probe responds with HTTP 201 Created, exact body text 'Created', and stays under the 3000 ms response-time SLA.",
      why_important:
        'Health endpoints serve as the first gate for CI pipelines, uptime monitors, and load balancers to detect service outages or severe latency degradation immediately.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.ping();
      const elapsedMs = Number((performance.now() - start).toFixed(1));
      const bodyText = (await response.text()).trim();

      meta.duration_ms = elapsedMs;
      meta.actual_status = `${response.status()} ${response.statusText()}`;
      meta.response_preview = {
        status_code: response.status(),
        body_text: bodyText,
        measured_latency_ms: elapsedMs,
        sla_threshold_ms: slaMs,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 201 Created', response.status() === 201);
      check("Response body equals 'Created'", bodyText === 'Created');
      check(`Response latency (${elapsedMs} ms) is within ${slaMs} ms SLA`, elapsedMs < slaMs);
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-10: Reject Invalid Auth Credentials (Negative POST /auth)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const endpoint = `${client.baseUrl}/auth`;
    const meta = {
      test_id: 'TC-10',
      name: 'Reject Invalid Auth Credentials (Negative POST /auth)',
      short_name: 'Invalid Auth Negative',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'POST',
      endpoint,
      expected_status: '200 OK (Bad credentials, No Token)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Submits invalid credentials to RestfulBookerClient.authenticate() and verifies the API refuses token issuance and explicitly returns {'reason': 'Bad credentials'}.",
      why_important:
        'Prevents authentication bypasses and confirms failed login attempts never leak session tokens.',
      assertions: [],
      request_payload: { username: 'invalid_qa_user', password: '***redacted***' },
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await client.authenticate('invalid_qa_user', 'wrong_password_123');
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const data = await response.json();
      meta.response_preview = data;

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('HTTP status code is 200 OK (sandbox error contract)', response.status() === 200);
      check("Response does NOT issue a 'token' key", !Object.prototype.hasOwnProperty.call(data, 'token'));
      check("Response reason equals 'Bad credentials'", data.reason === 'Bad credentials');
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-11: Query Filtering & Authenticated Partial Update (GET ?filter -> PATCH)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const initialPayload = {
      firstname: 'FilterPWQA',
      lastname: 'PatchSuite',
      totalprice: 180,
      depositpaid: true,
      bookingdates: { checkin: '2026-12-21', checkout: '2026-12-24' },
      additionalneeds: 'WiFi',
    };
    const patchPayload = { firstname: 'PatchedPWQA', totalprice: 225 };

    const meta = {
      test_id: 'TC-11',
      name: 'Query Filtering & Authenticated Partial Update (GET ?filter -> PATCH)',
      short_name: 'Query Filter & PATCH',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'PATCH',
      endpoint: `${client.baseUrl}/booking?firstname&lastname -> PATCH /booking/:id`,
      expected_status: 'POST 200 | Filter 200 | PATCH 200 | DEL 201',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Creates a fresh booking, locates it using GET /booking?firstname&lastname query filtering, applies a cookie-authenticated PATCH updating only firstname and totalprice while verifying untouched fields remain intact, then cleans up via DELETE.',
      why_important:
        'Validates search/filter query indexing and ensures partial PATCH updates modify only targeted attributes without overwriting unrelated booking data.',
      assertions: [],
      request_payload: { create_payload: initialPayload, patch_payload: patchPayload },
      response_preview: null,
    };

    try {
      const start = performance.now();
      const authResp = await client.authenticate();
      const token = authResp.status() === 200 ? (await authResp.json())?.token : null;

      const createResp = await client.createBooking(initialPayload);
      const bookingId = createResp.status() === 200 ? (await createResp.json())?.bookingid : null;

      let filterResp = null;
      let filterIds = [];
      let patchResp = null;
      let patchData = null;
      let delResp = null;

      if (Number.isInteger(bookingId)) {
        filterResp = await client.getBookingIds({
          firstname: initialPayload.firstname,
          lastname: initialPayload.lastname,
        });
        if (filterResp.status() === 200) {
          const list = await filterResp.json();
          filterIds = Array.isArray(list) ? list.map((x) => x.bookingid) : [];
        }
        if (token) {
          patchResp = await client.partialUpdateBooking(bookingId, patchPayload, token);
          if (patchResp.status() === 200) {
            patchData = await patchResp.json();
          }
          delResp = await client.deleteBooking(bookingId, token);
        }
      }

      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `POST ${createResp.status()} | Filter ${
        filterResp ? filterResp.status() : 'N/A'
      } | PATCH ${patchResp ? patchResp.status() : 'N/A'} | DEL ${delResp ? delResp.status() : 'N/A'}`;
      meta.response_preview = {
        created_booking_id: bookingId,
        filtered_matching_ids: filterIds.slice(0, 10),
        patched_booking: patchData,
        cleanup_delete_status: delResp ? delResp.status() : null,
      };

      const check = (label, cond) => {
        meta.assertions.push({ label, passed: Boolean(cond) });
        expect(cond, label).toBeTruthy();
      };

      check('POST /booking created record with positive bookingid', createResp.status() === 200 && Number.isInteger(bookingId));
      check('GET /booking?firstname&lastname returns HTTP 200', Boolean(filterResp && filterResp.status() === 200));
      check(`Query filter locates created bookingid (${bookingId})`, filterIds.includes(bookingId));
      check('Authenticated PATCH /booking/:id returns HTTP 200', Boolean(patchResp && patchResp.status() === 200));
      check(
        "PATCH updated 'firstname' and 'totalprice' accurately",
        Boolean(patchData && patchData.firstname === patchPayload.firstname && patchData.totalprice === patchPayload.totalprice)
      );
      check(
        'Untouched fields (lastname, depositpaid, bookingdates, additionalneeds) remained intact',
        Boolean(
          patchData &&
            patchData.lastname === initialPayload.lastname &&
            patchData.depositpaid === initialPayload.depositpaid &&
            JSON.stringify(patchData.bookingdates) === JSON.stringify(initialPayload.bookingdates) &&
            patchData.additionalneeds === initialPayload.additionalneeds
        )
      );
      check('Cleanup DELETE /booking/:id succeeded (HTTP 201)', Boolean(delResp && delResp.status() === 201));
    } finally {
      recordMeta(testInfo, meta);
    }
  });

  test('TC-12: Data-Driven Invalid Booking ID Boundary Matrix (Negative 404)', async ({ request }, testInfo) => {
    const client = new RestfulBookerClient(request);
    const boundaryIds = [0, -1, 'abc', 9999999];
    const slaMs = 3000;
    const endpoint = `${client.baseUrl}/booking/{0, -1, abc, 9999999}`;

    const meta = {
      test_id: 'TC-12',
      name: 'Data-Driven Invalid Booking ID Boundary Matrix (Negative 404)',
      short_name: 'Boundary IDs 404 Matrix',
      api_name: 'Restful-Booker',
      base_url: client.baseUrl,
      method: 'GET',
      endpoint,
      expected_status: '404 Not Found (All 4 Cases)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        "Executes a data-driven matrix of zero, negative, non-numeric, and out-of-range booking IDs ([0, -1, 'abc', 9999999]) to verify consistent HTTP 404 Not Found handling without 5xx crashes.",
      why_important:
        'Ensures path-parameter parsing safely handles malformed and boundary IDs instead of leaking stack traces or returning 500 Internal Server Error.',
      assertions: [],
      request_payload: { boundary_id_matrix: boundaryIds, per_request_sla_ms: slaMs },
      response_preview: null,
    };

    try {
      const matrixResults = [];
      const totalStart = performance.now();
      for (const bid of boundaryIds) {
        const reqStart = performance.now();
        const resp = await client.getBooking(bid);
        const reqMs = Number((performance.now() - reqStart).toFixed(1));
        matrixResults.push({
          booking_id: bid,
          status_code: resp.status(),
          body_text: (await resp.text()).trim(),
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
        check(`GET /booking/${row.booking_id} returns HTTP 404 Not Found (${row.latency_ms} ms)`, row.status_code === 404);
      }
      check(`Every boundary request completed within ${slaMs} ms SLA`, matrixResults.every((r) => r.within_sla));
    } finally {
      recordMeta(testInfo, meta);
    }
  });
});
