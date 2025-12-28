# backend/product.py - COMPLETE FIXED VERSION with string user ID support
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Product, Category, User, UserRole, Review
from datetime import datetime
import os
from werkzeug.utils import secure_filename

products_bp = Blueprint('products', __name__)

def allowed_file(filename):
    from config import Config
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@products_bp.route('/', methods=['GET'])
def get_products():
    try:
        # Query parameters
        category_id = request.args.get('category_id', type=int)
        search = request.args.get('search', '')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        available_only = request.args.get('available_only', 'true').lower() == 'true'
        
        # Build query
        query = Product.query
        
        if category_id:
            query = query.filter(Product.category_id == category_id)
        
        if search:
            query = query.filter(Product.name.contains(search))
        
        if available_only:
            query = query.filter(Product.is_available == True)
        
        # Pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'products': [product.to_dict() for product in products.items],
            'total': products.total,
            'pages': products.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        product_data = product.to_dict()
        product_data['reviews'] = [review.to_dict() for review in product.reviews]
        
        return jsonify({'product': product_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@products_bp.route('/', methods=['POST'])
@jwt_required()
def create_product():
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'price', 'category_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if category exists
        category = Category.query.get(data['category_id'])
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        product = Product(
            name=data['name'],
            description=data.get('description', ''),
            price=data['price'],
            category_id=data['category_id'],
            image_url=data.get('image_url', ''),
            preparation_time=data.get('preparation_time', 30),
            is_available=data.get('is_available', True)
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product created successfully',
            'product': product.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'price' in data:
            product.price = data['price']
        if 'category_id' in data:
            category = Category.query.get(data['category_id'])
            if not category:
                return jsonify({'error': 'Category not found'}), 404
            product.category_id = data['category_id']
        if 'image_url' in data:
            product.image_url = data['image_url']
        if 'preparation_time' in data:
            product.preparation_time = data['preparation_time']
        if 'is_available' in data:
            product.is_available = data['is_available']
        
        product.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Product updated successfully',
            'product': product.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({'message': 'Product deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>/reviews', methods=['GET'])
def get_product_reviews(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        reviews = Review.query.filter_by(product_id=product_id).order_by(Review.created_at.desc()).all()
        
        return jsonify({
            'reviews': [review.to_dict() for review in reviews],
            'average_rating': product.average_rating,
            'total_reviews': len(reviews)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>/reviews', methods=['POST'])
@jwt_required()
def create_review(product_id):
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        data = request.get_json()
        
        if not data.get('rating') or not (1 <= data['rating'] <= 5):
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        # Check if user already reviewed this product - use converted user_id
        existing_review = Review.query.filter_by(user_id=user_id, product_id=product_id).first()
        if existing_review:
            return jsonify({'error': 'You have already reviewed this product'}), 400
        
        review = Review(
            user_id=user_id,  # Use converted user_id
            product_id=product_id,
            rating=data['rating'],
            comment=data.get('comment', '')
        )
        
        db.session.add(review)
        db.session.commit()
        
        return jsonify({
            'message': 'Review created successfully',
            'review': review.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>/reviews/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(product_id, review_id):
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        
        review = Review.query.filter_by(
            id=review_id, 
            product_id=product_id, 
            user_id=user_id  # Use converted user_id
        ).first()
        
        if not review:
            return jsonify({'error': 'Review not found or access denied'}), 404
        
        data = request.get_json()
        
        if 'rating' in data:
            if not (1 <= data['rating'] <= 5):
                return jsonify({'error': 'Rating must be between 1 and 5'}), 400
            review.rating = data['rating']
        
        if 'comment' in data:
            review.comment = data['comment']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Review updated successfully',
            'review': review.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@products_bp.route('/<int:product_id>/reviews/<int:review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(product_id, review_id):
    try:
        current_user_id = get_jwt_identity()
        # FIX: Convert string user ID to int for database lookup
        user_id = int(current_user_id) if isinstance(current_user_id, str) else current_user_id
        user = User.query.get(user_id)
        
        review = Review.query.filter_by(id=review_id, product_id=product_id).first()
        
        if not review:
            return jsonify({'error': 'Review not found'}), 404
        
        # Allow deletion if user owns the review or is admin - use converted user_id
        if review.user_id != user_id and user.role != UserRole.ADMIN:
            return jsonify({'error': 'Access denied'}), 403
        
        db.session.delete(review)
        db.session.commit()
        
        return jsonify({'message': 'Review deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500