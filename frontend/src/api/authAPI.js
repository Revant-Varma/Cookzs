// src/api/authAPI.js
import axios from 'axios';

// Create axios instance
const api = axios.create({
  baseURL: 'http://localhost:5000/api/auth',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    // Check if auth header is already set
    if (!config.headers.Authorization) {
      // FIXED: Use consistent token storage method
      const authStorage = localStorage.getItem('auth-storage');
      if (authStorage) {
        try {
          const authData = JSON.parse(authStorage);
          if (authData.state?.token) {
            config.headers.Authorization = `Bearer ${authData.state.token}`;
          }
        } catch (error) {
          console.error('Error parsing auth token:', error);
          // Fallback to simple token storage if parsing fails
          const simpleToken = localStorage.getItem('catering_token');
          if (simpleToken) {
            config.headers.Authorization = `Bearer ${simpleToken}`;
          }
        }
      }
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('auth-storage');
      localStorage.removeItem('catering_token');
      
      // Only redirect if not already on login/register page
      if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  // Set authorization header - FIXED to update both storage methods
  setAuthHeader: (token) => {
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      // Also set it for axios globally if needed
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      
      // Update both storage methods for consistency
      localStorage.setItem('catering_token', token);
      
      // Update the zustand storage format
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
      delete api.defaults.headers.common['Authorization'];
      delete axios.defaults.headers.common['Authorization'];
    }
  },

  // Clear authorization header - FIXED to clear both storage methods
  clearAuthHeader: () => {
    delete api.defaults.headers.common['Authorization'];
    delete axios.defaults.headers.common['Authorization'];
    localStorage.removeItem('catering_token');
    localStorage.removeItem('auth-storage');
  },

  // Authentication endpoints
  login: (credentials) => {
    return api.post('/login', credentials);
  },

  register: (userData) => {
    return api.post('/register', userData);
  },

  getProfile: () => {
    return api.get('/profile');
  },

  updateProfile: (profileData) => {
    return api.put('/profile', profileData);
  },

  changePassword: (passwordData) => {
    return api.post('/change-password', passwordData);
  },

  refreshToken: () => {
    return api.post('/refresh');
  },

  // Admin endpoints
  getUsers: () => {
    return api.get('/users');
  },

  toggleUserStatus: (userId) => {
    return api.post(`/users/${userId}/toggle-status`);
  },
};

export default api;