// src/utils/backendHealth.js - NEW FILE - Backend Health Check Utility
import { createApiClient } from '../api/apiClient';

const healthAPI = createApiClient('http://localhost:5000/api');

class BackendHealthChecker {
  constructor() {
    this.isHealthy = false;
    this.lastCheck = null;
    this.listeners = [];
  }

  // Add listener for health status changes
  addListener(callback) {
    this.listeners.push(callback);
  }

  // Remove listener
  removeListener(callback) {
    this.listeners = this.listeners.filter(l => l !== callback);
  }

  // Notify all listeners of health status change
  notifyListeners(isHealthy, error = null) {
    this.listeners.forEach(callback => callback(isHealthy, error));
  }

  // Check if backend is available
  async checkHealth() {
    try {
      console.log('BackendHealth: Checking backend health...');
      const response = await healthAPI.get('/health', { 
        timeout: 5000 // 5 second timeout
      });
      
      if (response.status === 200 && response.data.status === 'healthy') {
        console.log('BackendHealth: Backend is healthy');
        this.isHealthy = true;
        this.lastCheck = Date.now();
        this.notifyListeners(true);
        return true;
      } else {
        throw new Error('Invalid health response');
      }
    } catch (error) {
      console.error('BackendHealth: Backend health check failed:', error);
      this.isHealthy = false;
      this.lastCheck = Date.now();
      this.notifyListeners(false, error);
      return false;
    }
  }

  // Get current health status (with cache)
  async getHealthStatus() {
    const now = Date.now();
    const cacheAge = this.lastCheck ? now - this.lastCheck : Infinity;
    
    // Check cache age (refresh every 30 seconds)
    if (cacheAge > 30000) {
      await this.checkHealth();
    }
    
    return this.isHealthy;
  }

  // Check specific endpoint availability
  async checkEndpoint(endpoint, method = 'GET', data = null) {
    try {
      const config = { timeout: 5000 };
      if (data) config.data = data;

      let response;
      switch (method.toUpperCase()) {
        case 'GET':
          response = await healthAPI.get(endpoint, config);
          break;
        case 'POST':
          response = await healthAPI.post(endpoint, data, config);
          break;
        default:
          throw new Error(`Unsupported method: ${method}`);
      }

      return {
        available: true,
        status: response.status,
        data: response.data
      };
    } catch (error) {
      return {
        available: false,
        error: error.message,
        status: error.response?.status || 0
      };
    }
  }
}

// Create singleton instance
export const backendHealthChecker = new BackendHealthChecker();

// React hook for backend health status
import { useState, useEffect } from 'react';

export const useBackendHealth = () => {
  const [isHealthy, setIsHealthy] = useState(false);
  const [isChecking, setIsChecking] = useState(true);
  const [lastError, setLastError] = useState(null);

  useEffect(() => {
    // Initial health check
    const initialCheck = async () => {
      setIsChecking(true);
      const healthy = await backendHealthChecker.getHealthStatus();
      setIsHealthy(healthy);
      setIsChecking(false);
    };

    // Listen for health status changes
    const handleHealthChange = (healthy, error) => {
      setIsHealthy(healthy);
      setLastError(error);
      setIsChecking(false);
    };

    backendHealthChecker.addListener(handleHealthChange);
    initialCheck();

    // Cleanup
    return () => {
      backendHealthChecker.removeListener(handleHealthChange);
    };
  }, []);

  const recheckHealth = async () => {
    setIsChecking(true);
    const healthy = await backendHealthChecker.checkHealth();
    setIsChecking(false);
    return healthy;
  };

  return {
    isHealthy,
    isChecking,
    lastError,
    recheckHealth
  };
};