// src/App.js - COMPLETE VERSION WITH NAVBAR
import React, { useEffect, useState } from 'react';
import { Routes, Route, Navigate, Link, useNavigate } from 'react-router-dom';
import { useAuthStore, setupAuthErrorHandler } from './store/authStore';
import { useCartStore } from './store/cartStore';

// Import the actual components from your files
import Login from './components/auth/LoginForm';
import Register from './components/auth/RegisterForm';
import HomePage from './components/customer/HomePage';
import Cart from './components/customer/Cart';
import Checkout from './components/customer/Checkout';
import Dashboard from './components/admin/Dashboard';
import Products from './components/admin/Products';

// Navbar component with dark theme
const Navbar = () => {
  const { user, logout, isAuthenticated } = useAuthStore();
  const { getItemCount } = useCartStore();
  const cartItemCount = getItemCount();
  
  return (
    <nav className="bg-gray-900/95 backdrop-blur-md border-b border-gray-800 sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center py-4">
          <Link to="/" className="flex items-center gap-2 group">
            <div className="w-10 h-10 bg-gradient-to-r from-orange-500 to-pink-600 rounded-full flex items-center justify-center group-hover:shadow-lg group-hover:shadow-orange-500/25 transition-all">
              <span className="text-white font-bold text-xl">M</span>
            </div>
            <span className="text-xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-orange-400 to-pink-600">
              Mrs ABC's Catering
            </span>
          </Link>
          
          <div className="flex items-center gap-6">
            {isAuthenticated && user ? (
              <>
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
                    <span className="text-white text-sm font-medium">
                      {user.first_name.charAt(0).toUpperCase()}
                    </span>
                  </div>
                  <span className="text-gray-300">Hello, {user.first_name}</span>
                </div>
                
                {user.role === 'admin' && (
                  <Link 
                    to="/admin" 
                    className="text-gray-300 hover:text-orange-400 transition-colors flex items-center gap-2"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4" />
                    </svg>
                    Dashboard
                  </Link>
                )}
                
                <Link 
                  to="/orders" 
                  className="text-gray-300 hover:text-orange-400 transition-colors flex items-center gap-2"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                  Orders
                </Link>
                
                <Link 
                  to="/cart" 
                  className="relative text-gray-300 hover:text-orange-400 transition-colors"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                  </svg>
                  {cartItemCount > 0 && (
                    <span className="absolute -top-2 -right-2 bg-gradient-to-r from-orange-500 to-pink-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center animate-pulse">
                      {cartItemCount}
                    </span>
                  )}
                </Link>
                
                <button 
                  onClick={logout} 
                  className="bg-gray-800 hover:bg-gray-700 text-gray-300 hover:text-white px-4 py-2 rounded-lg transition-all border border-gray-700"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link 
                  to="/login" 
                  className="text-gray-300 hover:text-white transition-colors"
                >
                  Login
                </Link>
                <Link 
                  to="/register" 
                  className="bg-gradient-to-r from-orange-500 to-pink-600 text-white px-6 py-2 rounded-full hover:shadow-lg hover:shadow-orange-500/25 transition-all transform hover:scale-105"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

// Components
const Home = () => {
  const { isAuthenticated } = useAuthStore();
  
  // If user is authenticated, show the HomePage with products
  // Otherwise show the landing page
  if (isAuthenticated) {
    return <HomePage />;
  }
  
  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-6xl font-bold text-white mb-6">
          Welcome to <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-400 to-pink-600">Mrs ABC's Catering</span>
        </h1>
        <p className="mt-4 text-xl text-gray-300 mb-8">Delicious food for your events</p>
        <div className="mt-8 space-x-4">
          <Link to="/login" className="bg-gradient-to-r from-orange-500 to-pink-600 text-white font-medium py-3 px-8 rounded-full hover:shadow-lg hover:shadow-orange-500/25 transition-all transform hover:scale-105">
            Login
          </Link>
          <Link to="/register" className="border border-gray-600 text-gray-300 hover:bg-gray-800 hover:text-white font-medium py-3 px-8 rounded-full transition-all">
            Register
          </Link>
        </div>
      </div>
    </div>
  );
};

const Orders = () => (
  <div className="min-h-screen bg-gray-900 py-8">
    <div className="container mx-auto px-4">
      <h2 className="text-3xl font-bold text-white mb-4">My Orders</h2>
      <div className="bg-gray-800 rounded-2xl border border-gray-700 p-8 text-center">
        <p className="text-gray-400">Orders component coming soon...</p>
      </div>
    </div>
  </div>
);

const Success = () => {
  const navigate = useNavigate();
  
  return (
    <div className="min-h-screen bg-gray-900 flex items-center justify-center">
      <div className="max-w-md mx-auto p-8">
        <div className="bg-gray-800 rounded-2xl border border-gray-700 p-8 text-center">
          <div className="w-16 h-16 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-6">
            <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          
          <h1 className="text-3xl font-bold text-white mb-4">Order Successful!</h1>
          <p className="text-gray-400 mb-6">
            Thank you for your order! We've received it and will start preparing your delicious food right away!
          </p>
          
          <div className="bg-gray-700/50 rounded-xl p-6 mb-8">
            <p className="text-sm text-gray-400 mb-2">Estimated Delivery Time</p>
            <p className="text-2xl font-semibold text-white">30-45 minutes</p>
          </div>
          
          <div className="space-y-3">
            <button
              onClick={() => navigate('/orders')}
              className="w-full bg-gradient-to-r from-orange-500 to-pink-600 text-white font-medium py-3 rounded-xl hover:shadow-lg hover:shadow-orange-500/25 transition-all"
            >
              View Order Details
            </button>
            
            <button
              onClick={() => navigate('/')}
              className="w-full bg-gray-700 hover:bg-gray-600 text-gray-300 font-medium py-3 rounded-xl transition-colors"
            >
              Continue Shopping
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Protected Route component to handle authentication
const ProtectedRoute = ({ children, adminOnly = false }) => {
  const { isAuthenticated, user, isLoading } = useAuthStore();

  // Show loading while checking auth
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="relative">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-orange-500 border-t-transparent"></div>
          <div className="absolute inset-0 rounded-full h-16 w-16 border-4 border-gray-600"></div>
        </div>
      </div>
    );
  }

  // If not authenticated, redirect to login
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  // If admin route but user is not admin, redirect to home
  if (adminOnly && user?.role !== 'admin') {
    return <Navigate to="/" replace />;
  }

  return children;
};

// Public Route component (for login/register when already authenticated)
const PublicRoute = ({ children }) => {
  const { isAuthenticated, user, isLoading } = useAuthStore();

  // Show loading while checking auth
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="relative">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-orange-500 border-t-transparent"></div>
          <div className="absolute inset-0 rounded-full h-16 w-16 border-4 border-gray-600"></div>
        </div>
      </div>
    );
  }

  // If authenticated, redirect based on user role
  if (isAuthenticated && user) {
    if (user.role === 'admin') {
      return <Navigate to="/admin" replace />;
    } else {
      return <Navigate to="/" replace />;
    }
  }

  return children;
};

// Auth Error Handler Component
const AuthErrorHandler = () => {
  const navigate = useNavigate();

  useEffect(() => {
    const handleAuthError = () => {
      console.log('Auth error event received, navigating to login');
      navigate('/login', { replace: true });
    };

    window.addEventListener('auth-error', handleAuthError);
    return () => window.removeEventListener('auth-error', handleAuthError);
  }, [navigate]);

  return null;
};

function App() {
  const { checkAuth, isLoading } = useAuthStore();
  const { loadCart } = useCartStore();
  const [authInitialized, setAuthInitialized] = useState(false);

  // Set up centralized auth error handling
  useEffect(() => {
    setupAuthErrorHandler();
  }, []);

  // Prevent double mounting and handle initial auth check properly
  useEffect(() => {
    let isMounted = true;
    
    const initializeAuth = async () => {
      console.log('App: Initializing authentication check');
      try {
        await checkAuth();
      } catch (error) {
        console.error('Auth check failed:', error);
      } finally {
        if (isMounted) {
          setAuthInitialized(true);
        }
      }
    };
    
    if (!authInitialized) {
      initializeAuth();
    }

    return () => {
      isMounted = false;
    };
  }, [checkAuth, authInitialized]);

  // Load cart only when user is authenticated and auth is initialized
  useEffect(() => {
    if (authInitialized) {
      const { user, isAuthenticated } = useAuthStore.getState();
      if (isAuthenticated && user) {
        console.log('App: Loading cart for authenticated user');
        loadCart();
      }
    }
  }, [loadCart, authInitialized]);

  // Show loading spinner during initial auth check
  if (isLoading || !authInitialized) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center">
        <div className="relative">
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-orange-500 border-t-transparent"></div>
          <div className="absolute inset-0 rounded-full h-16 w-16 border-4 border-gray-600"></div>
        </div>
      </div>
    );
  }

  return (
    <>
      <AuthErrorHandler />
      <div className="min-h-screen bg-gray-900">
        <Navbar />
        <main>
          <Routes>
            {/* Public routes - redirect to dashboard if already authenticated */}
            <Route 
              path="/login" 
              element={
                <PublicRoute>
                  <Login />
                </PublicRoute>
              } 
            />
            <Route 
              path="/register" 
              element={
                <PublicRoute>
                  <Register />
                </PublicRoute>
              } 
            />

            {/* Protected customer routes */}
            <Route 
              path="/" 
              element={
                <ProtectedRoute>
                  <Home />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/cart" 
              element={
                <ProtectedRoute>
                  <Cart />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/checkout" 
              element={
                <ProtectedRoute>
                  <Checkout />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/orders" 
              element={
                <ProtectedRoute>
                  <Orders />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/success" 
              element={
                <ProtectedRoute>
                  <Success />
                </ProtectedRoute>
              } 
            />

            {/* Protected admin routes */}
            <Route 
              path="/admin" 
              element={
                <ProtectedRoute adminOnly={true}>
                  <Dashboard />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/admin/products" 
              element={
                <ProtectedRoute adminOnly={true}>
                  <Products />
                </ProtectedRoute>
              } 
            />

            {/* Catch all route */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </>
  );
}

export default App;