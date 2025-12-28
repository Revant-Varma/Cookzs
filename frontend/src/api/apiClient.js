// src/api/apiClient.js - NEW FILE - Centralized API Client
import axios from 'axios';

// Create a centralized event emitter for auth events
class AuthEventEmitter {
  constructor() {
    this.listeners = [];
  }
  
  addListener(callback) {
    this.listeners.push(callback);
  }
  
  removeListener(callback) {
    this.listeners = this.listeners.filter(l => l !== callback);
  }
  
  emit(event, data) {
    this.listeners.forEach(callback => callback(event, data));
  }
}

export const authEventEmitter = new AuthEventEmitter();

// Create base API client
export const createApiClient = (baseURL) => {
  const api = axios.create({
    baseURL,
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor - consistent token handling
  api.interceptors.request.use(
    (config) => {
      // Don't add auth header if it's already set
      if (config.headers.Authorization) {
        return config;
      }

      // Try to get token from auth-storage (zustand format)
      const authStorage = localStorage.getItem('auth-storage');
      if (authStorage) {
        try {
          const authData = JSON.parse(authStorage);
          if (authData.state?.token) {
            config.headers.Authorization = `Bearer ${authData.state.token}`;
            return config;
          }
        } catch (error) {
          console.error('Error parsing auth-storage:', error);
        }
      }

      // Fallback to simple token storage
      const simpleToken = localStorage.getItem('catering_token');
      if (simpleToken) {
        config.headers.Authorization = `Bearer ${simpleToken}`;
      }

      return config;
    },
    (error) => Promise.reject(error)
  );

  // Response interceptor - centralized error handling
  api.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;

      // Handle 401 errors
      if (error.response?.status === 401 && !originalRequest._retry) {
        originalRequest._retry = true;

        // Emit auth error event instead of direct redirect
        authEventEmitter.emit('auth_error', {
          error,
          originalRequest,
          shouldLogout: true
        });

        return Promise.reject(error);
      }

      return Promise.reject(error);
    }
  );

  return api;
};

// Pre-configured API clients for different endpoints
export const authAPI = createApiClient('http://localhost:5000/api/auth');
export const productsAPI = createApiClient('http://localhost:5000/api/products');
export const categoriesAPI = createApiClient('http://localhost:5000/api/categories');
export const ordersAPI = createApiClient('http://localhost:5000/api/orders');
export const reportingAPI = createApiClient('http://localhost:5000/api/reports');

// Enhanced auth API with specific methods
export const authService = {
  // Set authorization header consistently
  setAuthHeader: (token) => {
    if (token) {
      // Set for all API clients
      [authAPI, productsAPI, categoriesAPI, ordersAPI, reportingAPI].forEach(api => {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      });
      
      // Update localStorage in both formats for compatibility
      localStorage.setItem('catering_token', token);
      
      // Update zustand storage format
      const authStorage = localStorage.getItem('auth-storage');
      if (authStorage) {
        try {
          const authData = JSON.parse(authStorage);
          authData.state.token = token;
          localStorage.setItem('auth-storage', JSON.stringify(authData));
        } catch (error) {
          console.error('Error updating auth-storage:', error);
        }
      }
    } else {
      // Clear for all API clients
      [authAPI, productsAPI, categoriesAPI, ordersAPI, reportingAPI].forEach(api => {
        delete api.defaults.headers.common['Authorization'];
      });
    }
  },

  // Clear authorization header consistently
  clearAuthHeader: () => {
    [authAPI, productsAPI, categoriesAPI, ordersAPI, reportingAPI].forEach(api => {
      delete api.defaults.headers.common['Authorization'];
    });
    localStorage.removeItem('catering_token');
    localStorage.removeItem('auth-storage');
  },

  // Auth endpoints
  login: (credentials) => authAPI.post('/login', credentials),
  register: (userData) => authAPI.post('/register', userData),
  getProfile: () => authAPI.get('/profile'),
  updateProfile: (profileData) => authAPI.put('/profile', profileData),
  changePassword: (passwordData) => authAPI.post('/change-password', passwordData),
  refreshToken: () => authAPI.post('/refresh'),
  getUsers: () => authAPI.get('/users'),
  toggleUserStatus: (userId) => authAPI.post(`/users/${userId}/toggle-status`),
};

// Categories API methods
export const categoriesService = {
  getCategories: () => categoriesAPI.get('/'),
  getCategory: (id) => categoriesAPI.get(`/${id}`),
  createCategory: (categoryData) => categoriesAPI.post('/', categoryData),
  updateCategory: (id, categoryData) => categoriesAPI.put(`/${id}`, categoryData),
  deleteCategory: (id) => categoriesAPI.delete(`/${id}`),
};

// Products API methods
export const productsService = {
  getProducts: (params = {}) => productsAPI.get('/', { params }),
  getProduct: (id) => productsAPI.get(`/${id}`),
  createProduct: (productData) => productsAPI.post('/', productData),
  updateProduct: (id, productData) => productsAPI.put(`/${id}`, productData),
  deleteProduct: (id) => productsAPI.delete(`/${id}`),
  getProductReviews: (productId) => productsAPI.get(`/${productId}/reviews`),
  createReview: (productId, reviewData) => productsAPI.post(`/${productId}/reviews`, reviewData),
  updateReview: (productId, reviewId, reviewData) => productsAPI.put(`/${productId}/reviews/${reviewId}`, reviewData),
  deleteReview: (productId, reviewId) => productsAPI.delete(`/${productId}/reviews/${reviewId}`),
};

// Orders API methods  
export const ordersService = {
  getOrders: (params = {}) => ordersAPI.get('/', { params }),
  getOrder: (id) => ordersAPI.get(`/${id}`),
  createOrder: (orderData) => ordersAPI.post('/', orderData),
  updateOrder: (id, orderData) => ordersAPI.put(`/${id}`, orderData),
  cancelOrder: (id) => ordersAPI.post(`/${id}/cancel`),
  getOrderStats: () => ordersAPI.get('/stats'),
};

// Reporting API methods
export const reportingService = {
  getDashboardStats: () => reportingAPI.get('/dashboard-stats'),
  getSalesReport: (params) => reportingAPI.get('/sales', { params }),
  getProductReport: (params) => reportingAPI.get('/products', { params }),
  getCustomerReport: (params) => reportingAPI.get('/customers', { params }),
};