// src/store/authStore.js - REPLACE EXISTING FILE
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authService, authEventEmitter } from '../api/apiClient';
import toast from 'react-hot-toast';

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isLoading: false,
      isAuthenticated: false,

      login: async (credentials) => {
        set({ isLoading: true });

        try {
          const response = await authService.login(credentials);
          const { user, access_token } = response.data;

          if (!user || !access_token) throw new Error('Invalid login response');

          // Set token consistently across all APIs
          authService.setAuthHeader(access_token);

          set({
            user,
            token: access_token,
            isAuthenticated: true,
            isLoading: false,
          });

          toast.success('Login successful!');
          return { success: true };
        } catch (error) {
          set({ user: null, token: null, isAuthenticated: false, isLoading: false });
          authService.clearAuthHeader();

          const message = error.response?.data?.error || 'Login failed';
          toast.error(message);
          return { success: false, error: message };
        }
      },

      register: async (userData) => {
        set({ isLoading: true });

        try {
          const registrationData = {
            first_name: userData.first_name || userData.firstName,
            last_name: userData.last_name || userData.lastName,
            email: userData.email,
            password: userData.password,
            phone: userData.phone || '',
          };

          const response = await authService.register(registrationData);
          const { user, access_token } = response.data;

          authService.setAuthHeader(access_token);

          set({
            user,
            token: access_token,
            isAuthenticated: true,
            isLoading: false,
          });

          toast.success('Registration successful!');
          return { success: true };
        } catch (error) {
          set({ isLoading: false });

          const message =
            error.response?.data?.error ||
            (error.response?.status === 500
              ? 'Server error. Please try again later.'
              : 'Registration failed');

          toast.error(message);
          return { success: false, error: message };
        }
      },

      logout: () => {
        set({ user: null, token: null, isAuthenticated: false });
        authService.clearAuthHeader();
        toast.success('Logged out successfully');
      },

      checkAuth: async () => {
        // Check both token storage methods
        const authStorage = localStorage.getItem('auth-storage');
        let token = null;
        
        if (authStorage) {
          try {
            const authData = JSON.parse(authStorage);
            token = authData.state?.token;
          } catch (error) {
            console.error('Error parsing auth storage:', error);
          }
        }
        
        // Fallback to simple token storage
        if (!token) {
          token = localStorage.getItem('catering_token');
        }

        if (!token) {
          set({ isAuthenticated: false, isLoading: false });
          return;
        }

        set({ isLoading: true });

        try {
          authService.setAuthHeader(token);
          const response = await authService.getProfile();
          const user = response.data.user || response.data;

          set({
            user,
            token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error) {
          console.error('Auth check failed:', error);
          set({ user: null, token: null, isAuthenticated: false, isLoading: false });
          authService.clearAuthHeader();
        }
      },

      updateProfile: async (profileData) => {
        set({ isLoading: true });
        try {
          const res = await authService.updateProfile(profileData);
          set({ user: res.data.user, isLoading: false });
          toast.success('Profile updated!');
          return { success: true };
        } catch (error) {
          set({ isLoading: false });
          toast.error(error.response?.data?.error || 'Update failed');
          return { success: false, error };
        }
      },

      changePassword: async (passwordData) => {
        set({ isLoading: true });
        try {
          await authService.changePassword(passwordData);
          set({ isLoading: false });
          toast.success('Password changed!');
          return { success: true };
        } catch (error) {
          set({ isLoading: false });
          toast.error(error.response?.data?.error || 'Change failed');
          return { success: false, error };
        }
      },

      isAdmin: () => get().user?.role === 'admin',
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

// Set up centralized auth error handling
let authErrorHandlerSetup = false;

export const setupAuthErrorHandler = () => {
  if (authErrorHandlerSetup) return;
  
  authEventEmitter.addListener((event, data) => {
    if (event === 'auth_error' && data.shouldLogout) {
      console.log('Auth error detected, logging out user');
      
      // Clear auth state
      const { logout } = useAuthStore.getState();
      logout();
      
      // Use React Router navigation instead of direct window redirect
      // This will be handled by the App.js routing logic
      window.dispatchEvent(new CustomEvent('auth-error'));
    }
  });
  
  authErrorHandlerSetup = true;
};