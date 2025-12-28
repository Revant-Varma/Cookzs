# backend/complete_reset.py - Complete authentication reset
from app import create_app
from models import db, User, UserRole, Product, Category
from werkzeug.security import generate_password_hash
import os

def complete_reset():
    """Complete reset of authentication and database"""
    
    app = create_app()
    with app.app_context():
        print("🔄 Starting complete authentication reset...")
        
        # 1. Drop and recreate all tables
        print("1. Recreating database tables...")
        db.drop_all()
        db.create_all()
        print("✅ Database tables recreated")
        
        # 2. Create admin user with explicit role
        print("2. Creating admin user...")
        admin = User(
            email='admin@catering.com',
            first_name='Admin',
            last_name='User',
            phone='1234567890',
            role=UserRole.ADMIN,
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.flush()  # Get the ID
        print(f"✅ Admin user created with ID: {admin.id}")
        
        # 3. Create a regular customer for testing
        print("3. Creating test customer...")
        customer = User(
            email='customer@test.com',
            first_name='Test',
            last_name='Customer',
            phone='0987654321',
            role=UserRole.CUSTOMER,
            is_active=True
        )
        customer.set_password('customer123')
        db.session.add(customer)
        db.session.flush()
        print(f"✅ Customer user created with ID: {customer.id}")
        
        # 4. Create categories
        print("4. Creating categories...")
        categories = [
            Category(name='Starters', description='Appetizers and starters'),
            Category(name='Main Course', description='Main dishes'),
            Category(name='Desserts', description='Sweet treats'),
            Category(name='Beverages', description='Drinks'),
            Category(name='Chef Specials', description='Chef recommendations')
        ]
        
        for cat in categories:
            db.session.add(cat)
        
        db.session.flush()  # Get category IDs
        print("✅ Categories created")
        
        # 5. Create sample products
        print("5. Creating sample products...")
        products = [
            Product(
                name='Chicken Biryani',
                description='Aromatic basmati rice with tender chicken and traditional spices',
                price=250.00,
                category_id=2,  # Main Course
                image_url='https://images.unsplash.com/photo-1563379091339-03246963d51d?w=400',
                preparation_time=45,
                is_available=True
            ),
            Product(
                name='Paneer Butter Masala',
                description='Creamy tomato-based curry with soft paneer cubes',
                price=200.00,
                category_id=2,  # Main Course
                image_url='https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=400',
                preparation_time=30,
                is_available=True
            ),
            Product(
                name='Samosa (2 pcs)',
                description='Crispy fried pastry with spiced potato filling',
                price=40.00,
                category_id=1,  # Starters
                image_url='https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
                preparation_time=15,
                is_available=True
            ),
            Product(
                name='Gulab Jamun (4 pcs)',
                description='Sweet milk dumplings in sugar syrup',
                price=80.00,
                category_id=3,  # Desserts
                image_url='https://images.unsplash.com/photo-1575908539629-ec2ce2b4ac3b?w=400',
                preparation_time=10,
                is_available=True
            ),
            Product(
                name='Masala Chai',
                description='Traditional spiced tea with milk',
                price=25.00,
                category_id=4,  # Beverages
                image_url='https://images.unsplash.com/photo-1571934811356-5cc061b6821f?w=400',
                preparation_time=5,
                is_available=True
            ),
            Product(
                name='Butter Naan',
                description='Soft leavened bread with butter',
                price=35.00,
                category_id=2,  # Main Course
                image_url='https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=400',
                preparation_time=20,
                is_available=True
            )
        ]
        
        for product in products:
            db.session.add(product)
        
        # 6. Commit all changes
        db.session.commit()
        print("✅ All data committed to database")
        
        # 7. Verify admin user
        print("\n📋 Verification:")
        admin_check = User.query.filter_by(email='admin@catering.com').first()
        print(f"   - Admin user exists: {admin_check is not None}")
        print(f"   - Admin email: {admin_check.email}")
        print(f"   - Admin role: {admin_check.role}")
        print(f"   - Admin role == UserRole.ADMIN: {admin_check.role == UserRole.ADMIN}")
        print(f"   - Admin is_active: {admin_check.is_active}")
        print(f"   - Password check: {admin_check.check_password('admin123')}")
        
        # 8. Test product count
        product_count = Product.query.count()
        print(f"   - Products created: {product_count}")
        
        print("\n🎉 Complete reset successful!")
        print("🔑 Login credentials:")
        print("   Admin: admin@catering.com / admin123")
        print("   Customer: customer@test.com / customer123")
        print("\n💡 Next steps:")
        print("   1. Restart your Flask server")
        print("   2. Clear browser localStorage")
        print("   3. Login as admin")
        print("   4. Try updating a product")

if __name__ == '__main__':
    complete_reset()