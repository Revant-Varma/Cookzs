from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Order, OrderItem, Product, User, UserRole, Payment, OrderStatus, PaymentStatus
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import io
import os
import csv
from sqlalchemy import func

reporting_bp = Blueprint('reporting', __name__)

@reporting_bp.route('/sales', methods=['GET'])
@jwt_required()
def sales_report():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get query parameters
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        group_by = request.args.get('group_by', 'day')  # day, week, month
        
        # Default to last 30 days if no dates provided
        if not from_date:
            from_date = (datetime.now() - timedelta(days=30)).isoformat()
        if not to_date:
            to_date = datetime.now().isoformat()
        
        # Base query for completed orders
        query = db.session.query(Order).filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED]),
            Order.created_at >= datetime.fromisoformat(from_date),
            Order.created_at <= datetime.fromisoformat(to_date)
        )
        
        orders = query.all()
        
        # Calculate totals
        total_orders = len(orders)
        total_revenue = sum(float(order.total_amount) for order in orders)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        # Group sales by time period
        sales_by_period = {}
        for order in orders:
            if group_by == 'day':
                period_key = order.created_at.strftime('%Y-%m-%d')
            elif group_by == 'week':
                period_key = order.created_at.strftime('%Y-W%U')
            else:  # month
                period_key = order.created_at.strftime('%Y-%m')
            
            if period_key not in sales_by_period:
                sales_by_period[period_key] = {
                    'orders': 0,
                    'revenue': 0
                }
            
            sales_by_period[period_key]['orders'] += 1
            sales_by_period[period_key]['revenue'] += float(order.total_amount)
        
        # Convert to list for response
        period_data = []
        for period, data in sorted(sales_by_period.items()):
            period_data.append({
                'period': period,
                'orders': data['orders'],
                'revenue': data['revenue']
            })
        
        return jsonify({
            'summary': {
                'total_orders': total_orders,
                'total_revenue': total_revenue,
                'average_order_value': avg_order_value,
                'period': f"{from_date} to {to_date}"
            },
            'sales_by_period': period_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@reporting_bp.route('/products', methods=['GET'])
@jwt_required()
def product_performance():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        # Build query for product performance
        query = db.session.query(
            Product.id,
            Product.name,
            Product.price,
            func.sum(OrderItem.quantity).label('total_quantity'),
            func.sum(OrderItem.subtotal).label('total_revenue'),
            func.count(OrderItem.id).label('order_count')
        ).join(OrderItem).join(Order)
        
        # Apply date filters if provided
        if from_date:
            query = query.filter(Order.created_at >= datetime.fromisoformat(from_date))
        if to_date:
            query = query.filter(Order.created_at <= datetime.fromisoformat(to_date))
        
        # Only completed orders
        product_stats = query.filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED])
        ).group_by(Product.id).order_by(func.sum(OrderItem.subtotal).desc()).all()
        
        products = []
        for stat in product_stats:
            products.append({
                'product_id': stat.id,
                'name': stat.name,
                'unit_price': float(stat.price),
                'total_quantity': int(stat.total_quantity or 0),
                'total_revenue': float(stat.total_revenue or 0),
                'order_count': int(stat.order_count or 0)
            })
        
        return jsonify({
            'period': f"{from_date or 'All time'} to {to_date or 'Present'}",
            'products': products
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@reporting_bp.route('/customers', methods=['GET'])
@jwt_required()
def customer_analytics():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        # Build query for customer analytics
        query = db.session.query(
            User.id,
            User.first_name,
            User.last_name,
            User.email,
            func.count(Order.id).label('total_orders'),
            func.sum(Order.total_amount).label('total_spent'),
            func.max(Order.created_at).label('last_order_date')
        ).join(Order, User.id == Order.customer_id)
        
        # Apply date filters if provided
        if from_date:
            query = query.filter(Order.created_at >= datetime.fromisoformat(from_date))
        if to_date:
            query = query.filter(Order.created_at <= datetime.fromisoformat(to_date))
        
        customer_stats = query.filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED])
        ).group_by(User.id).order_by(func.sum(Order.total_amount).desc()).all()
        
        customers = []
        for stat in customer_stats:
            customers.append({
                'customer_id': stat.id,
                'name': f"{stat.first_name} {stat.last_name}",
                'email': stat.email,
                'total_orders': int(stat.total_orders or 0),
                'total_spent': float(stat.total_spent or 0),
                'last_order_date': stat.last_order_date.isoformat() if stat.last_order_date else None
            })
        
        return jsonify({
            'period': f"{from_date or 'All time'} to {to_date or 'Present'}",
            'customers': customers
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@reporting_bp.route('/export/sales', methods=['GET'])
@jwt_required()
def export_sales_report():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        format_type = request.args.get('format', 'pdf')  # pdf or csv
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        # Default to last 30 days
        if not from_date:
            from_date = (datetime.now() - timedelta(days=30)).isoformat()
        if not to_date:
            to_date = datetime.now().isoformat()
        
        # Get orders data
        orders = Order.query.filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED]),
            Order.created_at >= datetime.fromisoformat(from_date),
            Order.created_at <= datetime.fromisoformat(to_date)
        ).order_by(Order.created_at.desc()).all()
        
        if format_type.lower() == 'csv':
            return export_sales_csv(orders, from_date, to_date)
        else:
            return export_sales_pdf(orders, from_date, to_date)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def export_sales_csv(orders, from_date, to_date):
    """Export sales report as CSV"""
    # Create in-memory file
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write headers
    headers = ['Order Number', 'Customer Name', 'Customer Email', 'Order Date', 
               'Status', 'Total Amount', 'Items Count', 'Delivery Address']
    writer.writerow(headers)
    
    # Write data
    for order in orders:
        row = [
            order.order_number,
            f"{order.customer.first_name} {order.customer.last_name}",
            order.customer.email,
            order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            order.status.value,
            float(order.total_amount),
            len(order.items),
            order.delivery_address[:50] + '...' if len(order.delivery_address) > 50 else order.delivery_address
        ]
        writer.writerow(row)
    
    output.seek(0)
    
    # Convert to bytes
    csv_data = io.BytesIO()
    csv_data.write(output.getvalue().encode('utf-8'))
    csv_data.seek(0)
    
    filename = f"sales_report_{from_date}_{to_date}.csv"
    
    return send_file(
        csv_data,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

def export_sales_pdf(orders, from_date, to_date):
    """Export sales report as PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    story.append(Paragraph("Sales Report", title_style))
    story.append(Spacer(1, 12))
    
    # Report period
    period_style = ParagraphStyle(
        'Period',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=20,
        alignment=1
    )
    story.append(Paragraph(f"Period: {from_date} to {to_date}", period_style))
    
    # Summary statistics
    total_orders = len(orders)
    total_revenue = sum(float(order.total_amount) for order in orders)
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Orders', str(total_orders)],
        ['Total Revenue', f'₹{total_revenue:,.2f}'],
        ['Average Order Value', f'₹{avg_order_value:,.2f}']
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Orders table
    story.append(Paragraph("Order Details", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    # Prepare order data
    order_data = [['Order #', 'Customer', 'Date', 'Status', 'Amount']]
    
    for order in orders[:50]:  # Limit to 50 orders for PDF
        order_data.append([
            order.order_number[:10],
            f"{order.customer.first_name} {order.customer.last_name}"[:20],
            order.created_at.strftime('%Y-%m-%d'),
            order.status.value,
            f'₹{float(order.total_amount):,.2f}'
        ])
    
    order_table = Table(order_data, colWidths=[1.5*inch, 2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    order_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
    ]))
    
    story.append(order_table)
    
    if len(orders) > 50:
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"... and {len(orders) - 50} more orders", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    filename = f"sales_report_{from_date}_{to_date}.pdf"
    
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )

@reporting_bp.route('/export/products', methods=['GET'])
@jwt_required()
def export_product_report():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        format_type = request.args.get('format', 'csv')
        from_date = request.args.get('from_date')
        to_date = request.args.get('to_date')
        
        # Default to last 30 days
        if not from_date:
            from_date = (datetime.now() - timedelta(days=30)).isoformat()
        if not to_date:
            to_date = datetime.now().isoformat()
        
        # Get product performance data
        product_stats = db.session.query(
            Product.id,
            Product.name,
            Product.price,
            func.sum(OrderItem.quantity).label('total_quantity'),
            func.sum(OrderItem.subtotal).label('total_revenue'),
            func.count(OrderItem.id).label('order_count')
        ).join(OrderItem).join(Order).filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED]),
            Order.created_at >= datetime.fromisoformat(from_date),
            Order.created_at <= datetime.fromisoformat(to_date)
        ).group_by(Product.id).order_by(func.sum(OrderItem.subtotal).desc()).all()
        
        if format_type.lower() == 'pdf':
            return export_product_performance_pdf(product_stats, from_date, to_date)
        else:
            return export_product_performance_csv(product_stats, from_date, to_date)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def export_product_performance_csv(product_stats, from_date, to_date):
    """Export product performance as CSV"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write headers
    headers = ['Product ID', 'Product Name', 'Unit Price', 'Total Quantity Sold', 
               'Total Revenue', 'Number of Orders']
    writer.writerow(headers)
    
    # Write data
    for stat in product_stats:
        row = [
            stat.id,
            stat.name,
            float(stat.price),
            int(stat.total_quantity or 0),
            float(stat.total_revenue or 0),
            int(stat.order_count or 0)
        ]
        writer.writerow(row)
    
    output.seek(0)
    
    # Convert to bytes
    csv_data = io.BytesIO()
    csv_data.write(output.getvalue().encode('utf-8'))
    csv_data.seek(0)
    
    filename = f"product_performance_{from_date}_{to_date}.csv"
    
    return send_file(
        csv_data,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

def export_product_performance_pdf(product_stats, from_date, to_date):
    """Export product performance as PDF"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1
    )
    story.append(Paragraph("Product Performance Report", title_style))
    story.append(Spacer(1, 12))
    
    # Report period
    story.append(Paragraph(f"Period: {from_date} to {to_date}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Product table
    product_data = [['Product Name', 'Price', 'Qty Sold', 'Revenue', 'Orders']]
    
    for stat in product_stats[:30]:  # Limit to 30 products
        product_data.append([
            stat.name[:30],
            f'₹{float(stat.price)}',
            str(int(stat.total_quantity or 0)),
            f'₹{float(stat.total_revenue or 0):,.2f}',
            str(int(stat.order_count or 0))
        ])
    
    product_table = Table(product_data, colWidths=[2.5*inch, 1.2*inch, 1*inch, 1.5*inch, 1*inch])
    product_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
    ]))
    
    story.append(product_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    filename = f"product_performance_{from_date}_{to_date}.pdf"
    
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )

@reporting_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard_stats():
    """Get dashboard statistics for admin"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user or user.role != UserRole.ADMIN:
            return jsonify({'error': 'Admin access required'}), 403
        
        # Today's stats
        today = datetime.now().date()
        today_start = datetime.combine(today, datetime.min.time())
        
        # Total products
        total_products = Product.query.count()
        
        # Total orders
        total_orders = Order.query.filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED])
        ).count()
        
        # Today's orders
        today_orders = Order.query.filter(
            Order.created_at >= today_start
        ).count()
        
        # Total revenue
        revenue_query = db.session.query(
            func.sum(Order.total_amount)
        ).filter(
            Order.status.in_([OrderStatus.DELIVERED, OrderStatus.CONFIRMED])
        ).scalar()
        
        total_revenue = float(revenue_query or 0)
        
        # Recent orders
        recent_orders = Order.query.order_by(
            Order.created_at.desc()
        ).limit(5).all()
        
        recent_orders_data = []
        for order in recent_orders:
            recent_orders_data.append({
                'id': order.id,
                'order_number': order.order_number,
                'customer': f"{order.customer.first_name} {order.customer.last_name}",
                'total': float(order.total_amount),
                'status': order.status.value,
                'created_at': order.created_at.isoformat()
            })
        
        return jsonify({
            'stats': {
                'total_products': total_products,
                'total_orders': total_orders,
                'today_orders': today_orders,
                'total_revenue': total_revenue
            },
            'recent_orders': recent_orders_data
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500  