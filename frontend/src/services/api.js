/**
 * API client service for backend communication.
 */

const API_BASE = '/api';

export const api = {
  getToken() {
    return localStorage.getItem('token');
  },

  setToken(token) {
    if (token) {
      localStorage.setItem('token', token);
    } else {
      localStorage.removeItem('token');
    }
  },

  getUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
  },

  setUser(user) {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user));
    } else {
      localStorage.removeItem('user');
    }
  },

  async request(endpoint, options = {}) {
    const token = this.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
      ...options,
      headers,
    };

    const response = await fetch(`${API_BASE}${endpoint}`, config);

    if (response.status === 401) {
      this.setToken(null);
      this.setUser(null);
      window.dispatchEvent(new Event('auth-logout'));
    }

    if (response.status === 204) {
      return null;
    }

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const error = (data && data.detail) || response.statusText || 'An error occurred';
      throw new Error(error);
    }

    return data;
  },

  // Auth endpoints
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.access_token);
    this.setUser(data.user);
    return data;
  },

  async register(email, password, full_name) {
    const data = await this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, full_name }),
    });
    this.setToken(data.access_token);
    this.setUser(data.user);
    return data;
  },

  async getMe() {
    return this.request('/auth/me');
  },

  logout() {
    this.setToken(null);
    this.setUser(null);
    window.dispatchEvent(new Event('auth-logout'));
  },

  // Chat & Conversation endpoints
  async sendMessage(message, conversation_id = null) {
    return this.request('/chat/message', {
      method: 'POST',
      body: JSON.stringify({ message, conversation_id }),
    });
  },

  async getConversations() {
    return this.request('/chat/conversations');
  },

  async getConversation(id) {
    return this.request(`/chat/conversations/${id}`);
  },

  async deleteConversation(id) {
    return this.request(`/chat/conversations/${id}`, {
      method: 'DELETE',
    });
  },

  async getPersonalInsights() {
    return this.request('/chat/insights');
  },

  // Crisis Resources
  async getResources(country = '', category = '') {
    const params = new URLSearchParams();
    if (country) params.append('country', country);
    if (category) params.append('category', category);
    const query = params.toString() ? `?${params.toString()}` : '';
    return this.request(`/resources${query}`);
  },

  // Admin Endpoints
  async getAdminDashboard() {
    return this.request('/admin/dashboard');
  },

  async getAdminCrisisEvents(status = '') {
    const query = status ? `?status=${encodeURIComponent(status)}` : '';
    return this.request(`/admin/crisis-events${query}`);
  },

  async updateCrisisEvent(id, status, resolution_notes = '') {
    return this.request(`/admin/crisis-events/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status, resolution_notes }),
    });
  },

  async createResource(resourceData) {
    return this.request('/admin/resources', {
      method: 'POST',
      body: JSON.stringify(resourceData),
    });
  },

  async updateResource(id, resourceData) {
    return this.request(`/admin/resources/${id}`, {
      method: 'PUT',
      body: JSON.stringify(resourceData),
    });
  },

  async deleteResource(id) {
    return this.request(`/admin/resources/${id}`, {
      method: 'DELETE',
    });
  },

  async getAuditLogs(limit = 50) {
    return this.request(`/admin/audit-logs?limit=${limit}`);
  },

  async getAiConfig() {
    return this.request('/admin/ai-config');
  },

  async updateAiConfig(config) {
    return this.request('/admin/ai-config', {
      method: 'POST',
      body: JSON.stringify(config),
    });
  },
};
