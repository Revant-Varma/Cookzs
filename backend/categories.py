from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Category, User, UserRole
from datetime import datetime

categories_bp = Blueprint('categories', __name__)

@categories_bp.route('/', methods=['GET'])
def get_categories():
    try:
        include_children = request.args.get('include_children', 'false').lower() == 'true'
        only_parent = request.args.get('only_parent', 'false').lower() == 'true'
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        query = Category.query
        
        if active_only:
            query = query.filter(Category.is_active == True)
        
        if only_parent:
            query = query.filter(Category.parent_id.is_(None))
        
        categories = query.order_by(Category.name).all()
        
        return jsonify({
            'categories': [category.to_dict(include_children) for category in categories]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/<int:category_id>', methods=['GET'])
def get_category(category_id):
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        include_children = request.args.get('include_children', 'false').lower() == 'true'
        
        return jsonify({
            'category': category.to_dict(include_children)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/', methods=['POST'])
@jwt_required()
def create_category():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        if not data.get('name'):
            return jsonify({'error': 'Category name is required'}), 400
        
        # Check if parent category exists (if parent_id provided)
        if data.get('parent_id'):
            parent = Category.query.get(data['parent_id'])
            if not parent:
                return jsonify({'error': 'Parent category not found'}), 404
        
        category = Category(
            name=data['name'],
            description=data.get('description', ''),
            parent_id=data.get('parent_id'),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(category)
        db.session.commit()
        
        return jsonify({
            'message': 'Category created successfully',
            'category': category.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/<int:category_id>', methods=['PUT'])
@jwt_required()
def update_category(category_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            category.name = data['name']
        if 'description' in data:
            category.description = data['description']
        if 'parent_id' in data:
            # Prevent circular reference
            if data['parent_id'] == category_id:
                return jsonify({'error': 'Category cannot be its own parent'}), 400
            
            # Check if new parent would create a cycle
            if data['parent_id']:
                parent = Category.query.get(data['parent_id'])
                if not parent:
                    return jsonify({'error': 'Parent category not found'}), 404
                
                # Check for circular reference
                current_parent = parent
                while current_parent:
                    if current_parent.id == category_id:
                        return jsonify({'error': 'Circular reference detected'}), 400
                    current_parent = current_parent.parent
            
            category.parent_id = data['parent_id']
        
        if 'is_active' in data:
            category.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Category updated successfully',
            'category': category.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/<int:category_id>', methods=['DELETE'])
@jwt_required()
def delete_category(category_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        # Check if category has products
        if category.products:
            return jsonify({
                'error': 'Cannot delete category with products. Move products to another category first.'
            }), 400
        
        # Check if category has children
        if category.children:
            return jsonify({
                'error': 'Cannot delete category with subcategories. Delete subcategories first.'
            }), 400
        
        db.session.delete(category)
        db.session.commit()
        
        return jsonify({'message': 'Category deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/<int:category_id>/children', methods=['GET'])
def get_category_children(category_id):
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        children = category.children
        if active_only:
            children = [child for child in children if child.is_active]
        
        return jsonify({
            'children': [child.to_dict() for child in children]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/<int:category_id>/all-children', methods=['GET'])
def get_all_category_children(category_id):
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        all_children = category.get_all_children()
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        if active_only:
            all_children = [child for child in all_children if child.is_active]
        
        return jsonify({
            'all_children': [child.to_dict() for child in all_children]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@categories_bp.route('/tree', methods=['GET'])
def get_category_tree():
    try:
        # Get all root categories (no parent)
        root_categories = Category.query.filter(
            Category.parent_id.is_(None),
            Category.is_active == True
        ).order_by(Category.name).all()
        
        return jsonify({
            'tree': [category.to_dict(include_children=True) for category in root_categories]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500