// src/components/customer/HomePage.js - UPDATED WITH API INTEGRATION
import React, { useState, useEffect } from 'react';
import { productsService } from '../../api/apiClient';
import ProductCard from '../ui/ProductCard';
import toast from 'react-hot-toast';

const HomePage = () => {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [backendAvailable, setBackendAvailable] = useState(true);

  // Demo products as fallback
  const demoProducts = [
    {
      id: 1,
      name: 'Chicken Biryani',
      description: 'Aromatic basmati rice with tender chicken and traditional spices',
      price: 250,
      category_id: 2,
      image_url: 'https://images.unsplash.com/photo-1563379091339-03246963d51d?w=400',
      preparation_time: 45,
      is_available: true
    },
    {
      id: 2,
      name: 'Paneer Butter Masala',
      description: 'Creamy tomato-based curry with soft paneer cubes',
      price: 200,
      category_id: 2,
      image_url: 'https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=400',
      preparation_time: 30,
      is_available: true
    },
    {
      id: 3,
      name: 'Samosa (2 pcs)',
      description: 'Crispy fried pastry with spiced potato filling',
      price: 40,
      category_id: 1,
      image_url: 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
      preparation_time: 15,
      is_available: true
    },
    {
      id: 4,
      name: 'Gulab Jamun (4 pcs)',
      description: 'Sweet milk dumplings in sugar syrup',
      price: 80,
      category_id: 3,
      image_url: 'https://images.unsplash.com/photo-1575908539629-ec2ce2b4ac3b?w=400',
      preparation_time: 10,
      is_available: true
    },
    {
      id: 5,
      name: 'Masala Chai',
      description: 'Traditional spiced tea with milk',
      price: 25,
      category_id: 4,
      image_url: 'https://images.unsplash.com/photo-1571934811356-5cc061b6821f?w=400',
      preparation_time: 5,
      is_available: true
    },
    {
      id: 6,
      name: 'Butter Naan',
      description: 'Soft leavened bread with butter',
      price: 35,
      category_id: 2,
      image_url: 'https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=400',
      preparation_time: 20,
      is_available: true
    }
  ];

  const demoCategories = [
    { id: 'all', name: 'All Categories' },
    { id: 1, name: 'Starters' },
    { id: 2, name: 'Main Course' },
    { id: 3, name: 'Desserts' },
    { id: 4, name: 'Beverages' },
    { id: 5, name: 'Chef Specials' }
  ];

  // Fetch products from API
  const fetchProducts = async () => {
    setIsLoading(true);
    try {
      console.log('HomePage: Fetching products from API...');
      
      const params = {
        page: currentPage,
        per_page: 12,
        available_only: true
      };

      if (selectedCategory && selectedCategory !== 'all') {
        params.category_id = selectedCategory;
      }
      if (searchTerm.trim()) {
        params.search = searchTerm.trim();
      }

      const response = await productsService.getProducts(params);
      console.log('HomePage: API Response:', response.data);
      
      if (response.data && response.data.products) {
        setProducts(response.data.products);
        setTotalPages(response.data.pages || 1);
        setBackendAvailable(true);
        console.log('HomePage: Successfully loaded products from API:', response.data.products.length);
      } else {
        throw new Error('Invalid API response format');
      }
    } catch (error) {
      console.error('HomePage: Error fetching products from API:', error);
      
      // Check if it's a network error (backend not available)
      if (error.code === 'ERR_NETWORK' || error.message === 'Network Error') {
        console.log('HomePage: Backend not available, using demo products');
        setBackendAvailable(false);
        loadDemoProducts();
        toast.error('Backend server not available. Showing demo products.');
      } else if (error.response?.status === 401) {
        // Auth errors are handled centrally, just log
        console.log('HomePage: Authentication error - will be handled centrally');
        setBackendAvailable(false);
        loadDemoProducts();
      } else {
        console.log('HomePage: Other API error, falling back to demo products');
        setBackendAvailable(false);
        loadDemoProducts();
        toast.error('Failed to load products from server. Showing demo products.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  // Load demo products as fallback
  const loadDemoProducts = () => {
    console.log('HomePage: Loading demo products...');
    let filtered = demoProducts;

    // Apply category filter
    if (selectedCategory && selectedCategory !== 'all') {
      filtered = filtered.filter(product => product.category_id === selectedCategory);
    }

    // Apply search filter
    if (searchTerm.trim()) {
      const searchLower = searchTerm.toLowerCase();
      filtered = filtered.filter(product =>
        product.name.toLowerCase().includes(searchLower) ||
        product.description.toLowerCase().includes(searchLower)
      );
    }

    setProducts(filtered);
    setTotalPages(1);
    console.log('HomePage: Demo products loaded:', filtered.length);
  };

  // Fetch categories from API
  const fetchCategories = async () => {
    try {
      console.log('HomePage: Fetching categories from API...');
      const response = await productsService.getProducts({ per_page: 1 }); // Just to check if API is working
      
      // For now, use demo categories since categories endpoint might not be ready
      setCategories(demoCategories);
      console.log('HomePage: Using demo categories');
    } catch (error) {
      console.error('HomePage: Error checking API, using demo categories:', error);
      setCategories(demoCategories);
    }
  };

  // Initial load
  useEffect(() => {
    console.log('HomePage: Component mounted, loading data...');
    fetchCategories();
    fetchProducts();
  }, []);

  // Reload products when filters change
  useEffect(() => {
    if (backendAvailable) {
      fetchProducts();
    } else {
      loadDemoProducts();
    }
  }, [currentPage, selectedCategory, searchTerm]);

  const handleCategoryChange = (categoryId) => {
    console.log('HomePage: Category changed to:', categoryId);
    setSelectedCategory(categoryId === 'all' ? null : categoryId);
    setCurrentPage(1);
  };

  const handleSearch = (e) => {
    e.preventDefault();
    console.log('HomePage: Search submitted:', searchTerm);
    setCurrentPage(1);
    if (backendAvailable) {
      fetchProducts();
    } else {
      loadDemoProducts();
    }
  };

  const clearFilters = () => {
    setSelectedCategory(null);
    setSearchTerm('');
    setCurrentPage(1);
  };

  const retryApiConnection = () => {
    console.log('HomePage: Retrying API connection...');
    setBackendAvailable(true);
    fetchProducts();
  };

  return (
    <div className="container mx-auto px-4 py-8 text-white bg-gray-900 min-h-screen">
      {/* Backend Status Banner */}
      {!backendAvailable && (
        <div className="bg-yellow-900 border border-yellow-600 rounded-lg p-4 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-yellow-200 font-bold mb-1">⚠️ Demo Mode</h3>
              <p className="text-yellow-100 text-sm">
                Backend server not available. Showing demo products. 
                Make sure your Flask backend is running on http://localhost:5000
              </p>
            </div>
            <button
              onClick={retryApiConnection}
              className="bg-yellow-600 hover:bg-yellow-700 text-white px-4 py-2 rounded-lg transition-colors duration-200 text-sm"
            >
              Retry Connection
            </button>
          </div>
        </div>
      )}

      {/* Success Banner */}
      {backendAvailable && (
        <div className="bg-green-900 border border-green-600 rounded-lg p-4 mb-6">
          <h3 className="text-green-200 font-bold mb-1">✅ Connected to Database</h3>
          <p className="text-green-100 text-sm">
            Successfully loading products from your backend database.
          </p>
        </div>
      )}

      {/* Hero Section */}
      <div className="bg-gradient-to-r from-orange-600 to-orange-800 rounded-lg p-8 mb-8 text-white">
        <h1 className="text-4xl font-bold mb-4">Welcome to Mrs ABC's Catering</h1>
        <p className="text-xl">Delicious homemade food delivered to your doorstep</p>
      </div>

      {/* Search Bar */}
      <form onSubmit={handleSearch} className="mb-8">
        <div className="flex gap-2 max-w-2xl mx-auto">
          <input
            type="text"
            placeholder="Search for dishes..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="flex-1 px-4 py-2 bg-gray-800 border border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-orange-500 text-white placeholder-gray-400"
          />
          <button
            type="submit"
            className="bg-orange-600 hover:bg-orange-700 text-white px-6 py-2 rounded-lg transition-colors duration-200"
          >
            Search
          </button>
        </div>
      </form>

      {/* Categories */}
      <div className="mb-8">
        <h2 className="text-2xl font-semibold mb-4">Categories</h2>
        <div className="flex flex-wrap gap-2">
          {categories.map((category) => (
            <button
              key={category.id}
              onClick={() => handleCategoryChange(category.id)}
              className={`px-4 py-2 rounded-full transition-colors duration-200 ${
                (category.id === 'all' && !selectedCategory) || selectedCategory === category.id
                  ? 'bg-orange-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              {category.name}
            </button>
          ))}
        </div>
      </div>

      {/* Products Grid */}
      <div className="mb-8">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-semibold">Our Menu</h2>
          <span className="text-gray-400 text-sm">
            Showing {products.length} items
            {!backendAvailable && ' (demo data)'}
          </span>
        </div>

        {isLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500"></div>
          </div>
        ) : products.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-gray-400 mb-4">No products found matching your criteria</p>
            <button
              onClick={clearFilters}
              className="bg-orange-600 hover:bg-orange-700 text-white px-4 py-2 rounded-lg"
            >
              Clear Filters
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {products.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}
      </div>

      {/* Pagination - only show for API results */}
      {backendAvailable && totalPages > 1 && (
        <div className="flex justify-center gap-2">
          <button
            onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
            disabled={currentPage === 1}
            className={`px-4 py-2 rounded ${
              currentPage === 1
                ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                : 'bg-orange-600 hover:bg-orange-700 text-white'
            } transition-colors duration-200`}
          >
            Previous
          </button>

          <span className="px-4 py-2 text-gray-300">
            Page {currentPage} of {totalPages}
          </span>

          <button
            onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
            disabled={currentPage === totalPages}
            className={`px-4 py-2 rounded ${
              currentPage === totalPages
                ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
                : 'bg-orange-600 hover:bg-orange-700 text-white'
            } transition-colors duration-200`}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
};

export default HomePage;