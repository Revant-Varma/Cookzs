// src/api/ordersAPI.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5000/api/orders',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth-storage');
    if (token) {
      try {
        const authData = JSON.parse(token);
        if (authData.state?.token) {
          config.headers.Authorization = `Bearer ${authData.state.token}`;
          console.log('Adding auth token to orders request:', config.url);
        } else {
          console.warn('Token exists in storage but state.token is missing');
        }
      } catch (error) {
        console.error('Error parsing auth token:', error);
      }
    } else {
      console.warn('No auth token found in localStorage for orders API');
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Add response interceptor to handle token errors
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // If the error is 401 (Unauthorized) and we haven't tried to refresh the token yet
    if (error.response && error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      console.log('Token expired in orders API, attempting to refresh...');
      
      try {
        // Import authAPI dynamically to avoid circular dependency
        const { authAPI } = await import('./authAPI');
        
        // Try to refresh the token using the improved refresh mechanism
        const response = await authAPI.refreshToken();
        const { access_token } = response.data;
        
        // Update token in localStorage
        const authStorage = localStorage.getItem('auth-storage');
        if (authStorage) {
          const authData = JSON.parse(authStorage);
          authData.state.token = access_token;
          localStorage.setItem('auth-storage', JSON.stringify(authData));
        }
        
        // Update the Authorization header
        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        
        // Retry the original request
        return api(originalRequest);
      } catch (refreshError) {
        console.error('Token refresh failed:', refreshError);
        console.error('Error details:', refreshError.response?.data || refreshError.message);
        
        // If refresh fails, redirect to login
        localStorage.removeItem('auth-storage');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

export const ordersAPI = {
  // Create new order
  createOrder: (orderData) => {
    return api.post('/', orderData);
  },

  // Get all orders (for user)
  getOrders: (params = {}) => {
    return api.get('/', { params });
  },

  // Get single order
  getOrder: (orderId) => {
    return api.get(`/${orderId}`);
  },

  // Update order status (admin only)
  updateOrderStatus: (orderId, status) => {
    return api.put(`/${orderId}/status`, { status });
  },

  // Cancel order
  cancelOrder: (orderId) => {
    return api.post(`/${orderId}/cancel`);
  },

  // Get order statistics (admin only)
  getOrderStats: () => {
    return api.get('/stats');
  },
};

export default api;