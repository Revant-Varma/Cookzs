# backend/recreate_users.py
from app import create_app
from models import db, User, UserRole
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("\n=== Recreating Users ===\n")
    
    # Delete existing admin if exists
    existing_admin = User.query.filter_by(email='admin@catering.com').first()
    if existing_admin:
        db.session.delete(existing_admin)
        db.session.commit()
        print("Deleted existing admin user")
    
    # Create admin user
    admin = User(
        email='admin@catering.com',
        first_name='Admin',
        last_name='User',
        role=UserRole.ADMIN,
        phone='1234567890',
        is_active=True
    )
    admin.password_hash = generate_password_hash('admin123')
    db.session.add(admin)
    
    # Create test customer
    customer = User(
        email='customer@example.com',
        first_name='John',
        last_name='Doe',
        role=UserRole.CUSTOMER,
        phone='9876543210',
        is_active=True
    )
    customer.password_hash = generate_password_hash('customer123')
    db.session.add(customer)
    
    db.session.commit()
    
    print("Users created successfully!")
    print("\nYou can now login with:")
    print("Admin: admin@catering.com / admin123")
    print("Customer: customer@example.com / customer123")
    
    # Verify passwords
    admin_check = User.query.filter_by(email='admin@catering.com').first()
    if admin_check and admin_check.check_password('admin123'):
        print("\n✓ Admin password verified!")
    else:
        print("\n✗ Admin password verification failed!")