# backend/add_sample_data.py
from app import create_app
from models import db, User, Product, Category, UserRole
from werkzeug.security import generate_password_hash

def add_sample_data():
    app = create_app()
    
    with app.app_context():
        # Clear existing data (optional - comment out if you want to keep existing data)
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()
        
        # Create admin user
        print("Creating admin user...")
        admin = User(
            email='admin@catering.com',
            password_hash=generate_password_hash('admin123'),
            first_name='Admin',
            last_name='User',
            role=UserRole.ADMIN,
            phone='1234567890'
        )
        db.session.add(admin)
        
        # Create sample customer
        print("Creating sample customer...")
        customer = User(
            email='customer@example.com',
            password_hash=generate_password_hash('customer123'),
            first_name='John',
            last_name='Doe',
            role=UserRole.CUSTOMER,
            phone='0987654321'
        )
        db.session.add(customer)
        
        # Create categories
        print("Creating categories...")
        categories = []
        
        cat1 = Category(name='Starters', description='Appetizers and starters')
        db.session.add(cat1)
        db.session.flush()  # Get the ID
        categories.append(cat1)
        
        cat2 = Category(name='Main Course', description='Main dishes')
        db.session.add(cat2)
        db.session.flush()
        categories.append(cat2)
        
        cat3 = Category(name='Desserts', description='Sweet treats')
        db.session.add(cat3)
        db.session.flush()
        categories.append(cat3)
        
        cat4 = Category(name='Beverages', description='Drinks and beverages')
        db.session.add(cat4)
        db.session.flush()
        categories.append(cat4)
        
        cat5 = Category(name='Chef Specials', description='Special dishes by our chef')
        db.session.add(cat5)
        db.session.flush()
        categories.append(cat5)
        
        db.session.commit()
        
        print(f"Created categories with IDs: {[cat.id for cat in categories]}")
        
        # Create products
        print("Creating products...")
        products = [
            # Starters
            Product(
                name='Samosa (2 pcs)',
                description='Crispy fried pastry with spiced potato filling',
                price=40,
                category_id=categories[0].id,  # Starters
                image_url='https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
                preparation_time=15,
                is_available=True
            ),
            Product(
                name='Paneer Tikka',
                description='Grilled cottage cheese marinated in spices',
                price=120,
                category_id=categories[0].id,  # Starters
                image_url='https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=400',
                preparation_time=20,
                is_available=True
            ),
            Product(
                name='Veg Spring Rolls',
                description='Crispy rolls filled with mixed vegetables',
                price=80,
                category_id=categories[0].id,  # Starters
                image_url='https://images.unsplash.com/photo-1609501676725-7186f017a4b7?w=400',
                preparation_time=15,
                is_available=True
            ),
            
            # Main Course
            Product(
                name='Butter Chicken',
                description='Tender chicken in rich tomato and butter gravy',
                price=280,
                category_id=categories[1].id,  # Main Course
                image_url='https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=400',
                preparation_time=35,
                is_available=True
            ),
            Product(
                name='Paneer Butter Masala',
                description='Cottage cheese in creamy tomato gravy',
                price=220,
                category_id=categories[1].id,  # Main Course
                image_url='https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400',
                preparation_time=30,
                is_available=True
            ),
            Product(
                name='Biryani (Veg)',
                description='Fragrant rice with vegetables and aromatic spices',
                price=180,
                category_id=categories[1].id,  # Main Course
                image_url='https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=400',
                preparation_time=45,
                is_available=True
            ),
            Product(
                name='Dal Makhani',
                description='Creamy black lentils slow-cooked overnight',
                price=160,
                category_id=categories[1].id,  # Main Course
                image_url='https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400',
                preparation_time=25,
                is_available=True
            ),
            
            # Desserts
            Product(
                name='Gulab Jamun (2 pcs)',
                description='Soft milk dumplings in sugar syrup',
                price=60,
                category_id=categories[2].id,  # Desserts
                image_url='https://images.unsplash.com/photo-1666190092451-bac605c49e6b?w=400',
                preparation_time=10,
                is_available=True
            ),
            Product(
                name='Rasmalai',
                description='Cottage cheese dumplings in sweetened milk',
                price=80,
                category_id=categories[2].id,  # Desserts
                image_url='https://images.unsplash.com/photo-1658746797885-5f86423e663e?w=400',
                preparation_time=10,
                is_available=True
            ),
            Product(
                name='Chocolate Brownie',
                description='Rich chocolate brownie with vanilla ice cream',
                price=120,
                category_id=categories[2].id,  # Desserts
                image_url='https://images.unsplash.com/photo-1564355808539-22fda35bed7e?w=400',
                preparation_time=15,
                is_available=True
            ),
            
            # Beverages
            Product(
                name='Mango Lassi',
                description='Refreshing yogurt drink with mango',
                price=60,
                category_id=categories[3].id,  # Beverages
                image_url='https://images.unsplash.com/photo-1523371054106-bbf80586c38c?w=400',
                preparation_time=5,
                is_available=True
            ),
            Product(
                name='Masala Chai',
                description='Traditional Indian spiced tea',
                price=30,
                category_id=categories[3].id,  # Beverages
                image_url='https://images.unsplash.com/photo-1564890369478-c89ca6d9cde9?w=400',
                preparation_time=5,
                is_available=True
            ),
            Product(
                name='Fresh Lime Soda',
                description='Refreshing lime drink with soda',
                price=40,
                category_id=categories[3].id,  # Beverages
                image_url='https://images.unsplash.com/photo-1523371054106-bbf80586c38c?w=400',
                preparation_time=5,
                is_available=True
            ),
            
            # Chef Specials
            Product(
                name='Special Thali',
                description='Complete meal with dal, vegetables, rice, bread, and dessert',
                price=350,
                category_id=categories[4].id,  # Chef Specials
                image_url='https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400',
                preparation_time=40,
                is_available=True
            ),
            Product(
                name='Weekend Special Combo',
                description='2 Starters + 2 Main Course + 2 Desserts + 2 Beverages',
                price=599,
                category_id=categories[4].id,  # Chef Specials
                image_url='https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=400',
                preparation_time=50,
                is_available=False  # Currently unavailable
            )
        ]
        
        for product in products:
            db.session.add(product)
        
        db.session.commit()
        
        print("Sample data added successfully!")
        print(f"Created {len(products)} products in {len(categories)} categories")
        print("\nYou can now login with:")
        print("Admin: admin@catering.com / admin123")
        print("Customer: customer@example.com / customer123")

if __name__ == '__main__':
    add_sample_data()