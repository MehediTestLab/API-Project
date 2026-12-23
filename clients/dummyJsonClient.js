// @ts-check
/**
 * Reusable API Client (Service Object Model) for DummyJSON (Playwright APIRequestContext).
 */
class DummyJsonClient {
  /**
   * @param {import('@playwright/test').APIRequestContext} request
   * @param {string} [baseUrl]
   */
  constructor(request, baseUrl = 'https://dummyjson.com') {
    this.request = request;
    this.baseUrl = baseUrl.replace(/\/$/, '');
  }

  async getUsers(limit = 1) {
    return this.request.get(`${this.baseUrl}/users`, {
      params: { limit },
      headers: { Accept: 'application/json' },
    });
  }

  async login(username, password, expiresInMins = 30) {
    return this.request.post(`${this.baseUrl}/auth/login`, {
      data: { username, password, expiresInMins },
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    });
  }

  async getAuthMe(accessToken = null) {
    const headers = { Accept: 'application/json' };
    if (accessToken) {
      headers.Authorization = `Bearer ${accessToken}`;
    }
    return this.request.get(`${this.baseUrl}/auth/me`, { headers });
  }

  async getProducts({ limit = 10, skip = 0, sortBy = null, order = null } = {}) {
    const params = { limit, skip };
    if (sortBy) params.sortBy = sortBy;
    if (order) params.order = order;
    return this.request.get(`${this.baseUrl}/products`, {
      params,
      headers: { Accept: 'application/json' },
    });
  }

  async searchProducts(query) {
    return this.request.get(`${this.baseUrl}/products/search`, {
      params: { q: query },
      headers: { Accept: 'application/json' },
    });
  }

  async getProduct(productId) {
    return this.request.get(`${this.baseUrl}/products/${productId}`, {
      headers: { Accept: 'application/json' },
    });
  }
}

module.exports = { DummyJsonClient };
