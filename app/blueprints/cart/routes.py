from flask import render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import login_required, current_user
from app.blueprints.cart import cart_bp
from app.models import db, Cart, Product
from functools import wraps


def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'customer':
            flash('Please log in as a customer to use the cart.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@cart_bp.route('/')
@login_required
@customer_required
def view():
    items = Cart.query.filter_by(customer_id=current_user.id).all()
    total = sum(item.subtotal() for item in items)
    return render_template('cart.html', items=items, total=total)


@cart_bp.route('/add', methods=['POST'])
@login_required
@customer_required
def add():
    product_id = request.form.get('product_id', type=int)
    quantity   = request.form.get('quantity', 1, type=int)
    # Where to redirect back – default product detail page
    back_url   = request.form.get('back_url') or \
                 url_for('products.detail', product_id=product_id)

    product = Product.query.get_or_404(product_id)

    if quantity < 1 or quantity > product.stock:
        flash('Invalid quantity.', 'danger')
        return redirect(back_url)

    existing = Cart.query.filter_by(
        customer_id=current_user.id, product_id=product_id
    ).first()

    if existing:
        existing.quantity = min(existing.quantity + quantity, product.stock)
    else:
        db.session.add(Cart(customer_id=current_user.id,
                            product_id=product_id,
                            quantity=quantity))

    db.session.commit()
    flash(f'"{product.name}" added to cart!', 'success')
    return redirect(back_url)          # ← stays on same page


@cart_bp.route('/update/<int:item_id>', methods=['POST'])
@login_required
@customer_required
def update(item_id):
    item     = Cart.query.get_or_404(item_id)
    quantity = request.form.get('quantity', type=int)

    if item.customer_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('cart.view'))

    if quantity and quantity > 0:
        item.quantity = min(quantity, item.product.stock)
        db.session.commit()
    else:
        db.session.delete(item)
        db.session.commit()

    return redirect(url_for('cart.view'))


@cart_bp.route('/remove/<int:item_id>', methods=['POST'])
@login_required
@customer_required
def remove(item_id):
    item = Cart.query.get_or_404(item_id)
    if item.customer_id != current_user.id:
        flash('Unauthorized.', 'danger')
    else:
        db.session.delete(item)
        db.session.commit()
        flash('Item removed from cart.', 'info')
    return redirect(url_for('cart.view'))
