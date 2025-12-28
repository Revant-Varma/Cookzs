from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Order, OrderItem, Product, User, UserRole, OrderStatus
from datetime import datetime
import uuid
from decimal import Decimal

orders_bp = Blueprint('orders', __name__)

def generate_order_number():
    """Generate unique order number"""
    timestamp = datetime.now().strftime('%Y%m%d')
    unique_id = str(uuid.uuid4())[:8].upper()
    return f"ORD-{timestamp}-{unique_id}"

@orders_bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Query parameters
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Build query based on user role
        if user.role == UserRole.ADMIN:
            # Admin can see all orders
            query = Order.query
        else:
            # Customers can only see their own orders
            query = Order.query.filter(Order.customer_id == current_user_id)
        
        # Filter by status if provided
        if status:
            try:
                status_enum = OrderStatus(status)
                query = query.filter(Order.status == status_enum)
            except ValueError:
                return jsonify({'error': 'Invalid status'}), 400
        
        # Order by creation date (newest first)
        query = query.order_by(Order.created_at.desc())
        
        # Pagination
        orders = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'orders': [order.to_dict() for order in orders.items],
            'total': orders.total,
            'pages': orders.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Check access permissions
        if user.role != UserRole.ADMIN and order.customer_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({'order': order.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/', methods=['POST'])
@jwt_required()
def create_order():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('items') or not isinstance(data['items'], list):
            return jsonify({'error': 'Order items are required'}), 400
        
        if not data.get('delivery_address'):
            return jsonify({'error': 'Delivery address is required'}), 400
        
        # Calculate total and validate items
        total_amount = Decimal('0.00')
        order_items = []
        
        for item_data in data['items']:
            if not all(k in item_data for k in ['product_id', 'quantity']):
                return jsonify({'error': 'Product ID and quantity required for each item'}), 400
            
            product = Product.query.get(item_data['product_id'])
            if not product:
                return jsonify({'error': f'Product {item_data["product_id"]} not found'}), 404
            
            if not product.is_available:
                return jsonify({'error': f'Product {product.name} is not available'}), 400
            
            quantity = int(item_data['quantity'])
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be positive'}), 400
            
            unit_price = product.price
            subtotal = unit_price * quantity
            total_amount += subtotal
            
            order_items.append({
                'product': product,
                'quantity': quantity,
                'unit_price': unit_price,
                'subtotal': subtotal
            })
        
        # Create order
        order = Order(
            customer_id=current_user_id,
            order_number=generate_order_number(),
            total_amount=total_amount,
            delivery_address=data['delivery_address'],
            delivery_date=datetime.fromisoformat(data['delivery_date']) if data.get('delivery_date') else None,
            special_instructions=data.get('special_instructions', '')
        )
        
        db.session.add(order)
        db.session.flush()  # To get the order ID
        
        # Create order items
        for item_data in order_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data['product'].id,
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                subtotal=item_data['subtotal']
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order created successfully',
            'order': order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        data = request.get_json()
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({'error': 'Status is required'}), 400
        
        try:
            status_enum = OrderStatus(new_status)
        except ValueError:
            return jsonify({'error': 'Invalid status'}), 400
        
        order.status = status_enum
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order status updated successfully',
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/<int:order_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_order(order_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Check permissions
        if user.role != UserRole.ADMIN and order.customer_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Check if order can be cancelled
        if order.status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED]:
            return jsonify({'error': 'Order cannot be cancelled'}), 400
        
        order.status = OrderStatus.CANCELLED
        order.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order cancelled successfully',
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_order_stats():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get date range from query params
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        query = Order.query
        
        if from_date:
            query = query.filter(Order.created_at >= datetime.fromisoformat(from_date))
        if to_date:
            query = query.filter(Order.created_at <= datetime.fromisoformat(to_date))
        
        orders = query.all()
        
        # Calculate statistics
        total_orders = len(orders)
        total_revenue = sum(float(order.total_amount) for order in orders)
        
        status_counts = {}
        for status in OrderStatus:
            status_counts[status.value] = len([o for o in orders if o.status == status])
        
        # Average order value
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        return jsonify({
            'total_orders': total_orders,
            'total_revenue': total_revenue,
            'average_order_value': avg_order_value,
            'status_counts': status_counts
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@orders_bp.route('/search', methods=['GET'])
@jwt_required()
def search_orders():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Query parameters
        order_number = request.args.get('order_number')
        customer_email = request.args.get('customer_email')
        status = request.args.get('status')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        query = Order.query.join(User)
        
        if order_number:
            query = query.filter(Order.order_number.contains(order_number))
        
        if customer_email:
            query = query.filter(User.email.contains(customer_email))
        
        if status:
            try:
                status_enum = OrderStatus(status)
                query = query.filter(Order.status == status_enum)
            except ValueError:
                return jsonify({'error': 'Invalid status'}), 400
        
        if from_date:
            query = query.filter(Order.created_at >= datetime.fromisoformat(from_date))
        
        if to_date:
            query = query.filter(Order.created_at <= datetime.fromisoformat(to_date))
        
        orders = query.order_by(Order.created_at.desc()).limit(50).all()
        
        return jsonify({
            'orders': [order.to_dict() for order in orders]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500