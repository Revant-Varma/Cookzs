// src/components/admin/Dashboard.js - WORKING VERSION (No Backend API Calls)
import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';

const AdminDashboard = () => {
  const { user } = useAuthStore();
  
  // Using static stats since backend APIs aren't available
  const [stats] = useState({
    totalOrders: 0,
    revenueToday: 0,
    activeProducts: 0,
    customers: 0
  });

  const dashboardCards = [
    {
      title: 'Products',
      description: 'Manage your menu items',
      icon: '🍽️',
      link: '/admin/products',
      color: 'bg-blue-500'
    },
    {
      title: 'Orders',
      description: 'View and manage orders',
      icon: '📦',
      link: '/admin/orders',
      color: 'bg-green-500'
    },
    {
      title: 'Categories',
      description: 'Manage product categories',
      icon: '📂',
      link: '/admin/categories',
      color: 'bg-purple-500'
    },
    {
      title: 'Reports',
      description: 'View sales and analytics',
      icon: '📊',
      link: '/admin/reports',
      color: 'bg-yellow-500'
    },
    {
      title: 'Customers',
      description: 'Manage customer accounts',
      icon: '👥',
      link: '/admin/customers',
      color: 'bg-pink-500'
    },
    {
      title: 'Settings',
      description: 'Configure system settings',
      icon: '⚙️',
      link: '/admin/settings',
      color: 'bg-gray-500'
    }
  ];

  return (
    <div className="container mx-auto px-4 py-8 bg-gray-900 min-h-screen">
      {/* Info Panel */}
      <div className="bg-green-900 border border-green-600 rounded-lg p-4 mb-6">
        <h3 className="text-green-200 font-bold mb-2">✅ Admin Dashboard Working</h3>
        <p className="text-green-100 text-sm">
          <strong>Status:</strong> Authentication fixed! Dashboard API calls disabled since backend endpoints are not available.
        </p>
        <p className="text-green-100 text-sm mt-2">
          <strong>Backend Status:</strong> API endpoints `/api/reports/dashboard-stats` and `/api/orders/stats` returning Network Error
        </p>
      </div>

      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-100">Admin Dashboard</h1>
        <p className="text-gray-400 mt-2">Welcome back, {user?.first_name}!</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-gray-800 rounded-lg shadow p-6 border border-gray-700">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Total Orders</p>
              <p className="text-2xl font-bold text-white">{stats.totalOrders}</p>
            </div>
            <div className="text-3xl">📈</div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-lg shadow p-6 border border-gray-700">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Revenue Today</p>
              <p className="text-2xl font-bold text-white">₹{stats.revenueToday.toLocaleString()}</p>
            </div>
            <div className="text-3xl">💰</div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-lg shadow p-6 border border-gray-700">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Active Products</p>
              <p className="text-2xl font-bold text-white">{stats.activeProducts}</p>
            </div>
            <div className="text-3xl">🍕</div>
          </div>
        </div>
        <div className="bg-gray-800 rounded-lg shadow p-6 border border-gray-700">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-400 text-sm">Customers</p>
              <p className="text-2xl font-bold text-white">{stats.customers}</p>
            </div>
            <div className="text-3xl">👤</div>
          </div>
        </div>
      </div>

      {/* Management Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {dashboardCards.map((card, index) => (
          <Link
            key={index}
            to={card.link}
            className="bg-gray-800 rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 border border-gray-700"
          >
            <div className="flex items-center mb-4">
              <div className={`${card.color} text-white text-3xl p-3 rounded-lg`}>
                {card.icon}
              </div>
              <h3 className="text-xl font-semibold ml-4 text-white">{card.title}</h3>
            </div>
            <p className="text-gray-400">{card.description}</p>
          </Link>
        ))}
      </div>
    </div>
  );
};

export default AdminDashboard;