from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    request,
    jsonify,
    session
)

from flask_login import (
    login_required,
    current_user
)

from functools import wraps

from app.blueprints.cart import cart_bp
from app.models import db, Cart, Product


# =====================================================
# Customer Middleware
# =====================================================
def customer_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):

        # Prevent admin access
        if session.get('role') != 'customer':

            flash(
                'Please login as customer.',
                'warning'
            )

            return redirect(
                url_for('auth.login')
            )

        return f(*args, **kwargs)

    return decorated_function


# =====================================================
# View Cart
# =====================================================
@cart_bp.route('/')
@login_required
@customer_required
def view():

    items = Cart.query.filter_by(
        customer_id=current_user.id
    ).all()

    total = sum(
        item.subtotal()
        for item in items
    )

    return render_template(
        'cart.html',
        items=items,
        total=total
    )


# =====================================================
# Normal Add To Cart
# =====================================================
@cart_bp.route('/add', methods=['POST'])
@login_required
@customer_required
def add():

    product_id = request.form.get(
        'product_id',
        type=int
    )

    quantity = request.form.get(
        'quantity',
        1,
        type=int
    )

    back_url = request.form.get(
        'back_url'
    )

    if not back_url:

        back_url = url_for(
            'products.detail',
            product_id=product_id
        )

    # Product
    product = Product.query.get_or_404(
        product_id
    )

    # Invalid quantity
    if quantity < 1:

        flash(
            'Invalid quantity.',
            'danger'
        )

        return redirect(back_url)

    # Stock validation
    if quantity > product.stock:

        flash(
            'Quantity exceeds stock.',
            'danger'
        )

        return redirect(back_url)

    # Existing cart item
    existing = Cart.query.filter_by(
        customer_id=current_user.id,
        product_id=product_id
    ).first()

    # Update quantity
    if existing:

        new_quantity = (
            existing.quantity + quantity
        )

        if new_quantity > product.stock:

            new_quantity = product.stock

        existing.quantity = new_quantity

    else:

        item = Cart(
            customer_id=current_user.id,
            product_id=product_id,
            quantity=quantity
        )

        db.session.add(item)

    db.session.commit()

    flash(
        f'"{product.name}" added to cart!',
        'success'
    )

    return redirect(back_url)


# =====================================================
# AJAX Add To Cart
# =====================================================
@cart_bp.route('/ajax/add', methods=['POST'])
@login_required
@customer_required
def ajax_add():

    data = request.get_json()

    # Invalid request
    if not data:

        return jsonify({
            'success': False,
            'message': 'Invalid request'
        }), 400

    product_id = data.get(
        'product_id'
    )

    quantity = int(
        data.get('quantity', 1)
    )

    # Product
    product = Product.query.get_or_404(
        product_id
    )

    # Invalid quantity
    if quantity < 1:

        return jsonify({
            'success': False,
            'message': 'Invalid quantity'
        })

    # Stock validation
    if quantity > product.stock:

        return jsonify({
            'success': False,
            'message': 'Quantity exceeds stock'
        })

    existing = Cart.query.filter_by(
        customer_id=current_user.id,
        product_id=product_id
    ).first()

    # Existing cart item
    if existing:

        new_quantity = (
            existing.quantity + quantity
        )

        if new_quantity > product.stock:

            new_quantity = product.stock

        existing.quantity = new_quantity

    else:

        item = Cart(
            customer_id=current_user.id,
            product_id=product_id,
            quantity=quantity
        )

        db.session.add(item)

    db.session.commit()

    # Cart count
    cart_count = Cart.query.filter_by(
        customer_id=current_user.id
    ).count()

    return jsonify({
        'success': True,
        'message': f'{product.name} added to cart',
        'cart_count': cart_count
    })


# =====================================================
# Normal Update Cart
# =====================================================
@cart_bp.route('/update/<int:item_id>', methods=['POST'])
@login_required
@customer_required
def update(item_id):

    item = Cart.query.get_or_404(
        item_id
    )

    # Unauthorized
    if item.customer_id != current_user.id:

        flash(
            'Unauthorized.',
            'danger'
        )

        return redirect(
            url_for('cart.view')
        )

    quantity = request.form.get(
        'quantity',
        type=int
    )

    # Remove if invalid
    if not quantity or quantity <= 0:

        db.session.delete(item)

        db.session.commit()

        flash(
            'Item removed.',
            'info'
        )

        return redirect(
            url_for('cart.view')
        )

    # Stock limit
    item.quantity = min(
        quantity,
        item.product.stock
    )

    db.session.commit()

    flash(
        'Cart updated.',
        'success'
    )

    return redirect(
        url_for('cart.view')
    )


# =====================================================
# AJAX Update Cart
# =====================================================
@cart_bp.route('/ajax/update/<int:item_id>', methods=['POST'])
@login_required
@customer_required
def ajax_update(item_id):

    item = Cart.query.get_or_404(
        item_id
    )

    # Unauthorized
    if item.customer_id != current_user.id:

        return jsonify({
            'success': False,
            'message': 'Unauthorized'
        }), 403

    data = request.get_json()

    if not data:

        return jsonify({
            'success': False,
            'message': 'Invalid request'
        }), 400

    quantity = int(
        data.get('quantity', 1)
    )

    # Remove item
    if quantity < 1:

        db.session.delete(item)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Item removed'
        })

    # Stock limit
    if quantity > item.product.stock:

        quantity = item.product.stock

    item.quantity = quantity

    db.session.commit()

    subtotal = (
        item.quantity * item.product.price
    )

    cart_total = sum(
        cart.subtotal()
        for cart in Cart.query.filter_by(
            customer_id=current_user.id
        ).all()
    )

    return jsonify({
        'success': True,
        'message': 'Cart updated',
        'subtotal': subtotal,
        'cart_total': cart_total
    })


# =====================================================
# Remove Cart Item
# =====================================================
@cart_bp.route('/remove/<int:item_id>')
@login_required
@customer_required
def remove(item_id):

    item = Cart.query.get_or_404(
        item_id
    )

    # Unauthorized
    if item.customer_id != current_user.id:

        flash(
            'Unauthorized.',
            'danger'
        )

        return redirect(
            url_for('cart.view')
        )

    db.session.delete(item)

    db.session.commit()

    flash(
        'Item removed from cart.',
        'success'
    )

    return redirect(
        url_for('cart.view')
    )