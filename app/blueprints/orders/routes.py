from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_required, current_user
from app.blueprints.orders import orders_bp
from app.models import db, Cart, Order, OrderItem, Product
from functools import wraps


def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'customer':
            flash('Please log in as a customer.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


PAYMENT_LABELS = {
    'cod':    'Cash on Delivery',
    'card':   'Credit / Debit Card',
    'bakong': 'Bakong (KHQR)',
}


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
@customer_required
def checkout():
    items = Cart.query.filter_by(customer_id=current_user.id).all()
    if not items:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('cart.view'))

    total = sum(item.subtotal() for item in items)

    if request.method == 'POST':
        # Validate stock
        for item in items:
            if item.quantity > item.product.stock:
                flash(f'"{item.product.name}" is out of stock.', 'danger')
                return redirect(url_for('cart.view'))

        payment_method = request.form.get('payment_method', 'cod')
        if payment_method not in PAYMENT_LABELS:
            payment_method = 'cod'

        order = Order(
            customer_id    = current_user.id,
            total_price    = total,
            status         = 'pending',
            payment_method = payment_method,
            payment_status = 'paid' if payment_method != 'cod' else 'unpaid',
            shipping_name  = request.form.get('shipping_name') or current_user.name,
            shipping_phone = request.form.get('shipping_phone') or current_user.phone,
            shipping_addr  = request.form.get('shipping_addr') or current_user.address,
            note           = request.form.get('note', '').strip(),
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            db.session.add(OrderItem(
                order_id   = order.id,
                product_id = item.product_id,
                quantity   = item.quantity,
                price      = item.product.price,
            ))
            item.product.stock -= item.quantity
            db.session.delete(item)

        db.session.commit()
        flash(f'Order #{order.id} placed successfully! 🎉', 'success')
        return redirect(url_for('orders.detail', order_id=order.id))

    return render_template('checkout.html', items=items, total=total,
                           payment_labels=PAYMENT_LABELS)


@orders_bp.route('/')
@login_required
@customer_required
def history():
    page   = request.args.get('page', 1, type=int)
    orders = Order.query.filter_by(customer_id=current_user.id)\
                        .order_by(Order.created_at.desc())\
                        .paginate(page=page, per_page=10, error_out=False)
    return render_template('orders/history.html', orders=orders)


@orders_bp.route('/<int:order_id>')
@login_required
@customer_required
def detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.customer_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('index'))
    return render_template('orders/detail.html', order=order,
                           payment_labels=PAYMENT_LABELS)
