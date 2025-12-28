// src/api/simpleApiClient.js - SIMPLIFIED VERSION WITHOUT INTERCEPTORS
// This version manually adds auth headers to each request

const BASE_URL = 'http://localhost:5000/api';

// Helper function to get auth token
function getAuthToken() {
  try {
    const authStorage = localStorage.getItem('auth-storage');
    if (authStorage) {
      const authData = JSON.parse(authStorage);
      return authData.state?.token;
    }
  } catch (error) {
    console.error('Error getting auth token:', error);
  }
  return null;
}

// Helper function to make authenticated requests
async function makeAuthenticatedRequest(url, options = {}) {
  const token = getAuthToken();
  
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  };
  
  if (token) {
    headers.Authorization = `Bearer ${token}`;
    console.log('Adding auth token to request:', url);
  } else {
    console.warn('No auth token found for request:', url);
  }
  
  const config = {
    ...options,
    headers,
  };
  
  console.log('Making request to:', url);
  console.log('Headers:', headers);
  
  try {
    const response = await fetch(url, config);
    
    console.log('Response status:', response.status);
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      console.error('Request failed:', response.status, errorData);
      throw new Error(errorData.error || `HTTP ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Request error:', error);
    throw error;
  }
}

// Auth API
export const authAPI = {
  login: async (credentials) => {
    const response = await fetch(`${BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.error || 'Login failed');
    }
    
    return await response.json();
  },
  
  getProfile: async () => {
    return makeAuthenticatedRequest(`${BASE_URL}/auth/profile`);
  },
};

// Products API
export const productsAPI = {
  getProducts: async (params = {}) => {
    const queryString = new URLSearchParams(params).toString();
    const url = `${BASE_URL}/products${queryString ? `?${queryString}` : ''}`;
    return makeAuthenticatedRequest(url);
  },
  
  getProduct: async (id) => {
    return makeAuthenticatedRequest(`${BASE_URL}/products/${id}`);
  },
  
  createProduct: async (productData) => {
    return makeAuthenticatedRequest(`${BASE_URL}/products`, {
      method: 'POST',
      body: JSON.stringify(productData),
    });
  },
  
  updateProduct: async (id, productData) => {
    console.log('=== UPDATING PRODUCT ===');
    console.log('Product ID:', id);
    console.log('Product Data:', productData);
    
    return makeAuthenticatedRequest(`${BASE_URL}/products/${id}`, {
      method: 'PUT',
      body: JSON.stringify(productData),
    });
  },
  
  deleteProduct: async (id) => {
    return makeAuthenticatedRequest(`${BASE_URL}/products/${id}`, {
      method: 'DELETE',
    });
  },
};