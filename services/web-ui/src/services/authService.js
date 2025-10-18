import axios from 'axios';

const AUTH_API_URL = import.meta.env.VITE_AUTH_API_URL || 'http://localhost:8005';

class AuthService {
  constructor() {
    this.axios = axios.create({
      baseURL: AUTH_API_URL,
      headers: {
        'Content-Type': 'application/json'
      }
    });

    // Add request interceptor to include auth token
    this.axios.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('sessionToken');
        if (token) {
          config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Add response interceptor to handle 401 errors
    this.axios.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Clear auth data and redirect to login
          localStorage.removeItem('sessionToken');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // ============= STRATEGIES =============

  async createStrategy(strategyData) {
    const response = await this.axios.post('/strategies', strategyData);
    return response.data;
  }

  async getStrategies(strategyType = null) {
    const params = strategyType ? { strategy_type: strategyType } : {};
    const response = await this.axios.get('/strategies', { params });
    return response.data;
  }

  async getStrategy(strategyId) {
    const response = await this.axios.get(`/strategies/${strategyId}`);
    return response.data;
  }

  async updateStrategy(strategyId, strategyData) {
    const response = await this.axios.put(`/strategies/${strategyId}`, strategyData);
    return response.data;
  }

  async deleteStrategy(strategyId) {
    const response = await this.axios.delete(`/strategies/${strategyId}`);
    return response.data;
  }

  // ============= BACKTESTS =============

  async saveBacktest(backtestData) {
    const response = await this.axios.post('/backtests', backtestData);
    return response.data;
  }

  async getBacktests(strategyId = null) {
    const params = strategyId ? { strategy_id: strategyId } : {};
    const response = await this.axios.get('/backtests', { params });
    return response.data;
  }

  // ============= USER =============

  async getCurrentUser() {
    const response = await this.axios.get('/auth/me');
    return response.data;
  }
}

export const authService = new AuthService();
export default authService;
