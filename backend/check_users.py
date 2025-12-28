# backend/check_users.py
from app import create_app
from models import db, User

app = create_app()

with app.app_context():
    print("\n=== Checking Users in Database ===\n")
    
    users = User.query.all()
    
    if not users:
        print("No users found in database!")
    else:
        print(f"Found {len(users)} users:\n")
        
        for user in users:
            print(f"ID: {user.id}")
            print(f"Email: {user.email}")
            print(f"Name: {user.first_name} {user.last_name}")
            print(f"Role: {user.role.value}")
            print(f"Active: {user.is_active}")
            print(f"Created: {user.created_at}")
            print("-" * 40)
    
    # Check specifically for admin user
    admin = User.query.filter_by(email='admin@catering.com').first()
    if admin:
        print("\nAdmin user found!")
        # Test password
        if admin.check_password('admin123'):
            print("Password 'admin123' is correct!")
        else:
            print("Password 'admin123' is INCORRECT!")
    else:
        print("\nNo admin user found with email 'admin@catering.com'")
        print("\nCreating admin user...")
        
        from models import UserRole
        admin = User(
            email='admin@catering.com',
            first_name='Admin',
            last_name='User',
            role=UserRole.ADMIN,
            phone='1234567890'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully!")