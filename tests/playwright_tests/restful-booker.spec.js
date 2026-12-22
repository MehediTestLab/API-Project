// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'https://restful-booker.herokuapp.com';

function recordMeta(testInfo, meta) {
  testInfo.annotations.push({
    type: 'api-meta',
    description: JSON.stringify(meta),
  });
}

test.describe('Restful-Booker API Tests (Playwright)', () => {
  test('TC-01: Retrieve All Booking IDs (GET /booking)', async ({ request }, testInfo) => {
    const endpoint = `${BASE_URL}/booking`;
    const meta = {
      test_id: 'TC-01',
      name: 'Retrieve All Booking IDs',
      short_name: 'Get Booking IDs',
      api_name: 'Restful-Booker',
      base_url: BASE_URL,
      method: 'GET',
      endpoint,
      expected_status: '200 OK',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Sends a GET request to /booking and validates HTTP 200 status, JSON content type, non-empty array response, and valid positive integer bookingid fields.',
      why_important:
        'Confirms the Restful-Booker service is reachable and its core listing endpoint returns a structurally valid list of booking identifiers.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await request.get(endpoint, { headers: { Accept: 'application/json' } });
      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `${response.status()} ${response.statusText()}`;

      const contentType = (response.headers()['content-type'] || '').toLowerCase();
      const data = await response.json();
      meta.response_preview = {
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
    const endpoint = `${BASE_URL}/booking`;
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
      base_url: BASE_URL,
      method: 'POST',
      endpoint: `${endpoint} -> GET /booking/:id`,
      expected_status: '200 OK (POST & GET)',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Creates a new booking with POST /booking, validates the generated bookingid and echoed payload, then calls GET /booking/{bookingid} to confirm the booking was persisted accurately.',
      why_important:
        'Verifies end-to-end write and read data integrity (CRUD persistence) across both creation and retrieval endpoints.',
      assertions: [],
      request_payload: payload,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const createResp = await request.post(endpoint, {
        data: payload,
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
      });
      const createData = await createResp.json();
      const bookingId = createData?.bookingid;

      let verifyResp = null;
      let verifyData = null;
      if (createResp.status() === 200 && Number.isInteger(bookingId)) {
        verifyResp = await request.get(`${endpoint}/${bookingId}`, {
          headers: { Accept: 'application/json' },
        });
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
    const endpoint = `${BASE_URL}/booking/1`;
    const meta = {
      test_id: 'TC-05',
      name: 'Reject Unauthorized Booking Deletion (Negative)',
      short_name: 'Unauthorized Delete',
      api_name: 'Restful-Booker',
      base_url: BASE_URL,
      method: 'DELETE',
      endpoint,
      expected_status: '403 Forbidden',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Sends DELETE /booking/1 without an authentication Cookie token or Basic Authorization header and verifies the API blocks the destructive request with HTTP 403 Forbidden.',
      why_important:
        'Confirms access-control enforcement on destructive endpoints so unauthenticated callers cannot delete existing customer bookings.',
      assertions: [],
      request_payload: null,
      response_preview: null,
    };

    try {
      const start = performance.now();
      const response = await request.delete(endpoint, {
        headers: { 'Content-Type': 'application/json' },
      });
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
    const authUrl = `${BASE_URL}/auth`;
    const bookingUrl = `${BASE_URL}/booking`;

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
      base_url: BASE_URL,
      method: 'PUT',
      endpoint: `${BASE_URL}/auth -> /booking -> PUT/DELETE/GET /booking/:id`,
      expected_status: 'Auth 200 | POST 200 | PUT 200 | DEL 201 | GET 404',
      actual_status: 'N/A',
      duration_ms: 0,
      description:
        'Obtains a live auth token via POST /auth, creates a new booking, updates it with PUT using the Cookie token header, deletes it via authenticated DELETE, and confirms GET returns 404.',
      why_important:
        'Validates end-to-end stateful request chaining, token-based authorization, update integrity, and permanent deletion cleanup across the full REST lifecycle.',
      assertions: [],
      request_payload: {
        step_1_auth: 'POST /auth (public sandbox credentials)',
        step_2_create: initialPayload,
        step_3_update_put: updatedPayload,
      },
      response_preview: null,
    };

    try {
      const jsonHeaders = { 'Content-Type': 'application/json', Accept: 'application/json' };
      const start = performance.now();

      const authResp = await request.post(authUrl, {
        data: { username: 'admin', password: 'password123' },
        headers: jsonHeaders,
      });
      const authJson = authResp.status() === 200 ? await authResp.json() : {};
      const token = authJson?.token || null;

      const createResp = await request.post(bookingUrl, { data: initialPayload, headers: jsonHeaders });
      const createData = createResp.status() === 200 ? await createResp.json() : {};
      const bookingId = createData?.bookingid;

      let putResp = null;
      let putData = null;
      let delResp = null;
      let verifyDelResp = null;

      if (Number.isInteger(bookingId) && token) {
        putResp = await request.put(`${bookingUrl}/${bookingId}`, {
          data: updatedPayload,
          headers: { ...jsonHeaders, Cookie: `token=${token}` },
        });
        if (putResp.status() === 200) {
          putData = await putResp.json();
        }

        delResp = await request.delete(`${bookingUrl}/${bookingId}`, {
          headers: { 'Content-Type': 'application/json', Cookie: `token=${token}` },
        });

        verifyDelResp = await request.get(`${bookingUrl}/${bookingId}`, {
          headers: { Accept: 'application/json' },
        });
      }

      meta.duration_ms = Number((performance.now() - start).toFixed(1));
      meta.actual_status = `Auth ${authResp.status()} | POST ${createResp.status()} | PUT ${
        putResp ? putResp.status() : 'N/A'
      } | DEL ${delResp ? delResp.status() : 'N/A'} | GET ${verifyDelResp ? verifyDelResp.status() : 'N/A'}`;
      meta.response_preview = {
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
});
