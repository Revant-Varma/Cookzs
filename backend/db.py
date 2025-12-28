# ✅ db.py (cleaned version)
from flask import Flask
from models import db  # Models are now fully in models.py
from werkzeug.security import generate_password_hash
import os

def create_app():
    app = Flask(__name__)

    # Load configuration
    config_name = os.environ.get('FLASK_CONFIG', 'development')
    from config import config
    app.config.from_object(config[config_name])

    # Initialize database
    db.init_app(app)

    return app

def init_database(app):
    from models import User, Category, Product, UserRole

    with app.app_context():
        db.create_all()

        # Create admin user
        admin_user = User.query.filter_by(email='admin@catering.com').first()
        if not admin_user:
            admin_user = User(
                email='admin@catering.com',
                first_name='Admin',
                last_name='User',
                phone='+1234567890',
                role=UserRole.ADMIN
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)

        if not Category.query.first():
            appetizers = Category(name='Appetizers', description='Starters')
            main_courses = Category(name='Main Courses', description='Meals')
            desserts = Category(name='Desserts', description='Sweets')
            beverages = Category(name='Beverages', description='Drinks')

            db.session.add_all([appetizers, main_courses, desserts, beverages])
            db.session.commit()

            vegetarian = Category(name='Vegetarian', parent_id=main_courses.id)
            non_vegetarian = Category(name='Non-Vegetarian', parent_id=main_courses.id)
            cold_drinks = Category(name='Cold Drinks', parent_id=beverages.id)
            hot_drinks = Category(name='Hot Drinks', parent_id=beverages.id)

            db.session.add_all([vegetarian, non_vegetarian, cold_drinks, hot_drinks])

        if not Product.query.first():
            db.session.commit()

            appetizers_cat = Category.query.filter_by(name='Appetizers').first()
            vegetarian_cat = Category.query.filter_by(name='Vegetarian').first()

            sample_products = [
                Product(
                    name='Samosas (6 pieces)',
                    description='Spiced potato pastries',
                    price=150.00,
                    category_id=appetizers_cat.id,
                    preparation_time=20
                ),
                Product(
                    name='Paneer Butter Masala',
                    description='Creamy paneer curry',
                    price=280.00,
                    category_id=vegetarian_cat.id,
                    preparation_time=30
                ),
                Product(
                    name='Vegetable Biryani',
                    description='Basmati rice with vegetables',
                    price=320.00,
                    category_id=vegetarian_cat.id,
                    preparation_time=45
                )
            ]
            db.session.add_all(sample_products)

        db.session.commit()
        print("Database initialized successfully!")

if __name__ == '__main__':
    app = create_app()
    init_database(app)
