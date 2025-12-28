from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Payment, Order, User, UserRole, PaymentStatus
from datetime import datetime
import uuid
from abc import ABC, abstractmethod

payments_bp = Blueprint('payments', __name__)

# Payment processor classes demonstrating polymorphism
class PaymentProcessor(ABC):
    @abstractmethod
    def process_payment(self, amount, payment_data):
        pass
    
    @abstractmethod
    def refund_payment(self, transaction_id, amount):
        pass

class CashPaymentProcessor(PaymentProcessor):
    def process_payment(self, amount, payment_data):
        # Simulate cash payment processing
        return {
            'success': True,
            'transaction_id': f"CASH-{str(uuid.uuid4())[:8].upper()}",
            'message': 'Cash payment recorded'
        }
    
    def refund_payment(self, transaction_id, amount):
        return {
            'success': True,
            'refund_id': f"REFUND-{str(uuid.uuid4())[:8].upper()}",
            'message': 'Cash refund processed'
        }

class CardPaymentProcessor(PaymentProcessor):
    def process_payment(self, amount, payment_data):
        # Simulate card payment processing
        # In real implementation, this would integrate with payment gateway
        card_number = payment_data.get('card_number', '')
        if not card_number or len(card_number) < 16:
            return {
                'success': False,
                'message': 'Invalid card number'
            }
        
        return {
            'success': True,
            'transaction_id': f"CARD-{str(uuid.uuid4())[:8].upper()}",
            'message': 'Card payment processed successfully'
        }
    
    def refund_payment(self, transaction_id, amount):
        return {
            'success': True,
            'refund_id': f"REFUND-{str(uuid.uuid4())[:8].upper()}",
            'message': 'Card refund processed'
        }

class UPIPaymentProcessor(PaymentProcessor):
    def process_payment(self, amount, payment_data):
        # Simulate UPI payment processing
        upi_id = payment_data.get('upi_id', '')
        if not upi_id or '@' not in upi_id:
            return {
                'success': False,
                'message': 'Invalid UPI ID'
            }
        
        return {
            'success': True,
            'transaction_id': f"UPI-{str(uuid.uuid4())[:8].upper()}",
            'message': 'UPI payment processed successfully'
        }
    
    def refund_payment(self, transaction_id, amount):
        return {
            'success': True,
            'refund_id': f"REFUND-{str(uuid.uuid4())[:8].upper()}",
            'message': 'UPI refund processed'
        }

class PaymentProcessorFactory:
    @staticmethod
    def get_processor(payment_method):
        processors = {
            'cash': CashPaymentProcessor(),
            'card': CardPaymentProcessor(),
            'upi': UPIPaymentProcessor()
        }
        return processors.get(payment_method.lower())

@payments_bp.route('/methods', methods=['GET'])
def get_payment_methods():
    """Get available payment methods"""
    return jsonify({
        'payment_methods': [
            {'id': 'cash', 'name': 'Cash on Delivery', 'description': 'Pay with cash when order is delivered'},
            {'id': 'card', 'name': 'Credit/Debit Card', 'description': 'Pay with credit or debit card'},
            {'id': 'upi', 'name': 'UPI', 'description': 'Pay using UPI (Google Pay, PhonePe, etc.)'}
        ]
    }), 200

@payments_bp.route('/', methods=['POST'])
@jwt_required()
def create_payment():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['order_id', 'payment_method']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Get order
        order = Order.query.get(data['order_id'])
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Check if user owns the order or is admin
        if user.role != UserRole.ADMIN and order.customer_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Check if payment already exists
        existing_payment = Payment.query.filter_by(order_id=order.id).first()
        if existing_payment:
            return jsonify({'error': 'Payment already exists for this order'}), 400
        
        # Get payment processor
        processor = PaymentProcessorFactory.get_processor(data['payment_method'])
        if not processor:
            return jsonify({'error': 'Invalid payment method'}), 400
        
        # Process payment
        payment_result = processor.process_payment(
            amount=float(order.total_amount),
            payment_data=data.get('payment_data', {})
        )
        
        if not payment_result['success']:
            return jsonify({'error': payment_result['message']}), 400
        
        # Create payment record
        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            payment_method=data['payment_method'],
            payment_status=PaymentStatus.COMPLETED if payment_result['success'] else PaymentStatus.FAILED,
            transaction_id=payment_result.get('transaction_id'),
            payment_date=datetime.utcnow()
        )
        
        db.session.add(payment)
        db.session.commit()
        
        return jsonify({
            'message': 'Payment processed successfully',
            'payment': payment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/<int:payment_id>', methods=['GET'])
@jwt_required()
def get_payment(payment_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        # Check access permissions
        if user.role != UserRole.ADMIN and payment.order.customer_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({'payment': payment.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/order/<int:order_id>', methods=['GET'])
@jwt_required()
def get_payment_by_order(order_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Check access permissions
        if user.role != UserRole.ADMIN and order.customer_id != current_user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        payment = Payment.query.filter_by(order_id=order_id).first()
        if not payment:
            return jsonify({'error': 'Payment not found for this order'}), 404
        
        return jsonify({'payment': payment.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/<int:payment_id>/refund', methods=['POST'])
@jwt_required()
def refund_payment(payment_id):
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        payment = Payment.query.get(payment_id)
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.payment_status != PaymentStatus.COMPLETED:
            return jsonify({'error': 'Can only refund completed payments'}), 400
        
        data = request.get_json()
        refund_amount = data.get('amount', float(payment.amount))
        
        if refund_amount > float(payment.amount):
            return jsonify({'error': 'Refund amount cannot exceed payment amount'}), 400
        
        # Get payment processor
        processor = PaymentProcessorFactory.get_processor(payment.payment_method)
        if not processor:
            return jsonify({'error': 'Payment processor not found'}), 400
        
        # Process refund
        refund_result = processor.refund_payment(
            transaction_id=payment.transaction_id,
            amount=refund_amount
        )
        
        if not refund_result['success']:
            return jsonify({'error': refund_result['message']}), 400
        
        # Update payment status
        payment.payment_status = PaymentStatus.REFUNDED
        db.session.commit()
        
        return jsonify({
            'message': 'Refund processed successfully',
            'refund_id': refund_result.get('refund_id'),
            'payment': payment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/', methods=['GET'])
@jwt_required()
def get_payments():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Query parameters
        status = request.args.get('status')
        payment_method = request.args.get('payment_method')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        query = Payment.query.join(Order)
        
        if status:
            try:
                status_enum = PaymentStatus(status)
                query = query.filter(Payment.payment_status == status_enum)
            except ValueError:
                return jsonify({'error': 'Invalid payment status'}), 400
        
        if payment_method:
            query = query.filter(Payment.payment_method == payment_method)
        
        if from_date:
            query = query.filter(Payment.created_at >= datetime.fromisoformat(from_date))
        
        if to_date:
            query = query.filter(Payment.created_at <= datetime.fromisoformat(to_date))
        
        # Order by creation date (newest first)
        query = query.order_by(Payment.created_at.desc())
        
        # Pagination
        payments = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'payments': [payment.to_dict() for payment in payments.items],
            'total': payments.total,
            'pages': payments.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@payments_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_payment_stats():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get date range from query params
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        query = Payment.query
        
        if from_date:
            query = query.filter(Payment.created_at >= datetime.fromisoformat(from_date))
        if to_date:
            query = query.filter(Payment.created_at <= datetime.fromisoformat(to_date))
        
        payments = query.all()
        
        # Calculate statistics
        total_payments = len(payments)
        total_amount = sum(float(payment.amount) for payment in payments)
        
        # Status distribution
        status_counts = {}
        for status in PaymentStatus:
            status_counts[status.value] = len([p for p in payments if p.payment_status == status])
        
        # Payment method distribution
        method_stats = {}
        for payment in payments:
            method = payment.payment_method
            if method not in method_stats:
                method_stats[method] = {'count': 0, 'total_amount': 0}
            method_stats[method]['count'] += 1
            method_stats[method]['total_amount'] += float(payment.amount)
        
        return jsonify({
            'total_payments': total_payments,
            'total_amount': total_amount,
            'status_distribution': status_counts,
            'payment_method_stats': method_stats
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500