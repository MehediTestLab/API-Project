// @ts-check
/**
 * Reusable API Client (Service Object Model) for Restful-Booker (Playwright APIRequestContext).
 */
class RestfulBookerClient {
  /**
   * @param {import('@playwright/test').APIRequestContext} request
   * @param {string} [baseUrl]
   */
  constructor(request, baseUrl = 'https://restful-booker.herokuapp.com') {
    this.request = request;
    this.baseUrl = baseUrl.replace(/\/$/, '');
  }

  async ping() {
    return this.request.get(`${this.baseUrl}/ping`);
  }

  async getBookingIds(params = null) {
    const options = { headers: { Accept: 'application/json' } };
    if (params) {
      options.params = params;
    }
    return this.request.get(`${this.baseUrl}/booking`, options);
  }

  async getBooking(bookingId) {
    return this.request.get(`${this.baseUrl}/booking/${bookingId}`, {
      headers: { Accept: 'application/json' },
    });
  }

  async createBooking(payload) {
    return this.request.post(`${this.baseUrl}/booking`, {
      data: payload,
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    });
  }

  async authenticate(username = 'admin', password = 'password123') {
    return this.request.post(`${this.baseUrl}/auth`, {
      data: { username, password },
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    });
  }

  async updateBooking(bookingId, payload, token) {
    return this.request.put(`${this.baseUrl}/booking/${bookingId}`, {
      data: payload,
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        Cookie: `token=${token}`,
      },
    });
  }

  async partialUpdateBooking(bookingId, payload, token) {
    return this.request.patch(`${this.baseUrl}/booking/${bookingId}`, {
      data: payload,
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        Cookie: `token=${token}`,
      },
    });
  }

  async deleteBooking(bookingId, token = null) {
    const headers = { 'Content-Type': 'application/json' };
    if (token) {
      headers.Cookie = `token=${token}`;
    }
    return this.request.delete(`${this.baseUrl}/booking/${bookingId}`, { headers });
  }
}

module.exports = { RestfulBookerClient };
