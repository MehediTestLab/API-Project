// @ts-check
/**
 * Reusable API Client (Service Object Model) for JSONPlaceholder (Playwright APIRequestContext).
 */
class JsonPlaceholderClient {
  /**
   * @param {import('@playwright/test').APIRequestContext} request
   * @param {string} [baseUrl]
   */
  constructor(request, baseUrl = 'https://jsonplaceholder.typicode.com') {
    this.request = request;
    this.baseUrl = baseUrl.replace(/\/$/, '');
  }

  async getPost(postId) {
    return this.request.get(`${this.baseUrl}/posts/${postId}`);
  }

  async getPostComments(postId) {
    return this.request.get(`${this.baseUrl}/posts/${postId}/comments`);
  }

  async getCommentsByPostId(postId) {
    return this.request.get(`${this.baseUrl}/comments`, {
      params: { postId },
    });
  }

  async createPost(payload) {
    return this.request.post(`${this.baseUrl}/posts`, {
      data: payload,
      headers: { 'Content-type': 'application/json; charset=UTF-8' },
    });
  }

  async patchPost(postId, payload) {
    return this.request.patch(`${this.baseUrl}/posts/${postId}`, {
      data: payload,
      headers: { 'Content-type': 'application/json; charset=UTF-8' },
    });
  }
}

module.exports = { JsonPlaceholderClient };
