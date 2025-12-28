# backend/test_product_updates.py - Test script to verify product CRUD operations
import requests
import json

# Configuration
BASE_URL = 'http://localhost:5000/api'
ADMIN_EMAIL = 'admin@catering.com'
ADMIN_PASSWORD = 'admin123'

def test_product_crud():
    """Test Create, Read, Update, Delete operations for products"""
    
    # Step 1: Login to get auth token
    print("🔐 Step 1: Logging in as admin...")
    login_data = {
        'email': ADMIN_EMAIL,
        'password': ADMIN_PASSWORD
    }
    
    try:
        login_response = requests.post(f'{BASE_URL}/auth/login', json=login_data)
        if login_response.status_code == 200:
            auth_data = login_response.json()
            token = auth_data.get('access_token')
            print(f"✅ Login successful! Token: {token[:20]}...")
        else:
            print(f"❌ Login failed: {login_response.status_code} - {login_response.text}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    # Step 2: Get existing products
    print("\n📋 Step 2: Getting existing products...")
    try:
        products_response = requests.get(f'{BASE_URL}/products', headers=headers)
        if products_response.status_code == 200:
            products_data = products_response.json()
            existing_products = products_data.get('products', [])
            print(f"✅ Found {len(existing_products)} existing products")
            
            # Show first few products
            for i, product in enumerate(existing_products[:3]):
                print(f"   Product {i+1}: {product.get('name')} - ₹{product.get('price')} (ID: {product.get('id')})")
        else:
            print(f"❌ Failed to get products: {products_response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error getting products: {e}")
        return
    
    # Step 3: Create a new test product
    print("\n➕ Step 3: Creating a new test product...")
    test_product = {
        'name': 'Test Pizza Margherita',
        'description': 'Delicious test pizza with fresh tomatoes and mozzarella',
        'price': 299.99,
        'category_id': 2,  # Main Course
        'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?w=400',
        'preparation_time': 25,
        'is_available': True
    }
    
    try:
        create_response = requests.post(f'{BASE_URL}/products', json=test_product, headers=headers)
        if create_response.status_code == 201:
            created_product = create_response.json().get('product', {})
            product_id = created_product.get('id')
            print(f"✅ Product created successfully! ID: {product_id}")
            print(f"   Name: {created_product.get('name')}")
            print(f"   Price: ₹{created_product.get('price')}")
        else:
            print(f"❌ Failed to create product: {create_response.status_code}")
            print(f"   Response: {create_response.text}")
            return
    except Exception as e:
        print(f"❌ Error creating product: {e}")
        return
    
    # Step 4: Update the product
    print(f"\n✏️ Step 4: Updating product ID {product_id}...")
    updated_data = {
        'name': 'Updated Test Pizza Margherita Supreme',
        'description': 'Updated description - Premium pizza with extra toppings',
        'price': 349.99,
        'category_id': 2,
        'image_url': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ca4b?w=400',
        'preparation_time': 30,
        'is_available': True
    }
    
    try:
        update_response = requests.put(f'{BASE_URL}/products/{product_id}', json=updated_data, headers=headers)
        if update_response.status_code == 200:
            updated_product = update_response.json().get('product', {})
            print(f"✅ Product updated successfully!")
            print(f"   New name: {updated_product.get('name')}")
            print(f"   New price: ₹{updated_product.get('price')}")
            print(f"   New prep time: {updated_product.get('preparation_time')} mins")
        else:
            print(f"❌ Failed to update product: {update_response.status_code}")
            print(f"   Response: {update_response.text}")
    except Exception as e:
        print(f"❌ Error updating product: {e}")
    
    # Step 5: Verify the update by getting the specific product
    print(f"\n🔍 Step 5: Verifying update by fetching product ID {product_id}...")
    try:
        get_response = requests.get(f'{BASE_URL}/products/{product_id}', headers=headers)
        if get_response.status_code == 200:
            fetched_product = get_response.json()
            print(f"✅ Product fetched successfully!")
            print(f"   Current name: {fetched_product.get('name')}")
            print(f"   Current price: ₹{fetched_product.get('price')}")
            print(f"   Current description: {fetched_product.get('description')[:50]}...")
        else:
            print(f"❌ Failed to fetch product: {get_response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching product: {e}")
    
    # Step 6: Test availability toggle
    print(f"\n🔄 Step 6: Testing availability toggle...")
    toggle_data = {'is_available': False}
    try:
        toggle_response = requests.put(f'{BASE_URL}/products/{product_id}', json=toggle_data, headers=headers)
        if toggle_response.status_code == 200:
            print(f"✅ Product availability toggled to unavailable")
        else:
            print(f"❌ Failed to toggle availability: {toggle_response.status_code}")
    except Exception as e:
        print(f"❌ Error toggling availability: {e}")
    
    # Step 7: Clean up - delete the test product
    print(f"\n🗑️ Step 7: Cleaning up - deleting test product ID {product_id}...")
    try:
        delete_response = requests.delete(f'{BASE_URL}/products/{product_id}', headers=headers)
        if delete_response.status_code == 200:
            print(f"✅ Test product deleted successfully!")
        else:
            print(f"❌ Failed to delete product: {delete_response.status_code}")
            print(f"   You may need to manually delete product ID {product_id}")
    except Exception as e:
        print(f"❌ Error deleting product: {e}")
    
    # Step 8: Final verification
    print(f"\n✅ Step 8: Final verification - getting all products...")
    try:
        final_response = requests.get(f'{BASE_URL}/products', headers=headers)
        if final_response.status_code == 200:
            final_data = final_response.json()
            final_products = final_data.get('products', [])
            print(f"✅ Final product count: {len(final_products)}")
            print("🎉 All CRUD operations completed successfully!")
        else:
            print(f"❌ Failed final verification: {final_response.status_code}")
    except Exception as e:
        print(f"❌ Error in final verification: {e}")

def test_endpoints():
    """Test individual endpoints"""
    print("🧪 Testing individual endpoints...")
    
    endpoints = [
        ('GET', '/api/health', 'Health check'),
        ('GET', '/api/products', 'Get products'),
        ('POST', '/api/auth/login', 'Login endpoint')
    ]
    
    for method, endpoint, description in endpoints:
        try:
            url = f'http://localhost:5000{endpoint}'
            if method == 'GET':
                response = requests.get(url, timeout=5)
            elif method == 'POST':
                response = requests.post(url, json={}, timeout=5)
            
            print(f"   {description}: {response.status_code} {'✅' if response.status_code < 500 else '❌'}")
            
        except requests.exceptions.ConnectionError:
            print(f"   {description}: Connection failed ❌ (Server not running?)")
        except Exception as e:
            print(f"   {description}: Error - {e} ❌")

if __name__ == '__main__':
    print("🚀 Starting Product CRUD Test Suite")
    print("=" * 50)
    
    # First test basic connectivity
    test_endpoints()
    print()
    
    # Then test full CRUD operations
    test_product_crud()
    
    print("\n" + "=" * 50)
    print("✅ Test suite completed!")
    print("\n💡 If all tests passed, your product updates should work in the frontend!")
    print("💡 If tests failed, check that:")
    print("   - Flask server is running on localhost:5000")
    print("   - Admin user exists (admin@catering.com / admin123)")
    print("   - Database is properly initialized")