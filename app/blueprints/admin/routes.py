from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    request,
    session,
    abort
)

from flask_login import (
    login_user,
    logout_user,
    current_user
)

from functools import wraps

from app.blueprints.admin import admin_bp

from app.models import (
    db,
    Product,
    Order,
    Customer,
    Category,
    User,
    StockLog
)

from app import bcrypt


# =========================================================
# ADMIN GUARD
# =========================================================
def admin_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):

        if (
            not current_user.is_authenticated
            or session.get('role') != 'admin'
        ):

            flash(
                'Administrator access required.',
                'danger'
            )

            return redirect(
                url_for('admin.login')
            )

        return f(*args, **kwargs)

    return decorated


# =========================================================
# ADMIN LOGIN
# =========================================================
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():

    # Already logged in
    if (
        current_user.is_authenticated
        and session.get('role') == 'admin'
    ):

        return redirect(
            url_for('admin.dashboard')
        )

    if request.method == 'POST':

        email = request.form.get(
            'email',
            ''
        ).strip().lower()

        password = request.form.get(
            'password',
            ''
        )

        user = User.query.filter_by(
            email=email,
            is_active=True
        ).first()

        # Validate admin
        if (
            user
            and user.role == 'admin'
            and bcrypt.check_password_hash(
                user.password_hash,
                password
            )
        ):

            login_user(user)

            session['role'] = 'admin'
            session['admin_id'] = user.id

            flash(
                f'Welcome back, {user.name}!',
                'success'
            )

            return redirect(
                url_for('admin.dashboard')
            )

        flash(
            'Invalid admin credentials.',
            'danger'
        )

    return render_template(
        'admin/auth/login.html'
    )


# =========================================================
# ADMIN LOGOUT
# =========================================================
@admin_bp.route('/logout')
@admin_required
def logout():

    session.pop('role', None)
    session.pop('admin_id', None)

    logout_user()

    flash(
        'Logged out successfully.',
        'info'
    )

    return redirect(
        url_for('admin.login')
    )


# =========================================================
# DASHBOARD
# =========================================================
@admin_bp.route('/')
@admin_required
def dashboard():

    total_products = Product.query.filter_by(
        is_active=True
    ).count()

    total_orders = Order.query.count()

    total_customers = Customer.query.filter_by(
        is_active=True
    ).count()

    pending_orders = Order.query.filter_by(
        status='pending'
    ).count()

    recent_orders = Order.query.order_by(
        Order.created_at.desc()
    ).limit(5).all()

    low_stock_products = Product.query.filter(
        Product.stock <= 5,
        Product.is_active == True
    ).limit(5).all()

    return render_template(
        'admin/dashboard.html',

        total_products=total_products,
        total_orders=total_orders,
        total_customers=total_customers,
        pending_orders=pending_orders,
        recent_orders=recent_orders,
        low_stock_products=low_stock_products
    )


# =========================================================
# PRODUCTS
# =========================================================
@admin_bp.route('/products')
@admin_required
def products():

    page = request.args.get(
        'page',
        1,
        type=int
    )

    q = request.args.get(
        'q',
        ''
    ).strip()

    status = request.args.get(
        'status',
        'active'
    )

    category_id = request.args.get(
        'category',
        type=int
    )

    query = Product.query

    # Search
    if q:

        query = query.filter(
            Product.name.ilike(f'%{q}%')
        )

    # Category
    if category_id:

        query = query.filter_by(
            category_id=category_id
        )

    # Status
    if status == 'active':

        query = query.filter_by(
            is_active=True
        )

    elif status == 'inactive':

        query = query.filter_by(
            is_active=False
        )

    products = query.order_by(
        Product.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    categories = Category.query.order_by(
        Category.name.asc()
    ).all()

    return render_template(
        'admin/products/index.html',

        products=products,
        categories=categories,
        q=q,
        status=status,
        category_id=category_id
    )


# =========================================================
# PRODUCT DETAIL
# =========================================================
@admin_bp.route('/products/<int:product_id>')
@admin_required
def product_detail(product_id):

    product = Product.query.get_or_404(
        product_id
    )

    return render_template(
        'admin/products/detail.html',
        product=product
    )


# =========================================================
# SOFT DELETE PRODUCT
# =========================================================
@admin_bp.route('/products/<int:product_id>/delete')
@admin_required
def product_delete(product_id):

    product = Product.query.get_or_404(
        product_id
    )

    product.is_active = False

    db.session.commit()

    flash(
        'Product moved to inactive.',
        'warning'
    )

    return redirect(
        url_for('admin.products')
    )


# =========================================================
# RESTORE PRODUCT
# =========================================================
@admin_bp.route('/products/<int:product_id>/restore')
@admin_required
def product_restore(product_id):

    product = Product.query.get_or_404(
        product_id
    )

    product.is_active = True

    db.session.commit()

    flash(
        'Product restored.',
        'success'
    )

    return redirect(
        url_for('admin.products')
    )


# =========================================================
# ORDERS
# =========================================================
@admin_bp.route('/orders')
@admin_required
def orders():

    page = request.args.get(
        'page',
        1,
        type=int
    )

    status = request.args.get(
        'status',
        ''
    )

    q = request.args.get(
        'q',
        ''
    ).strip()

    query = Order.query

    # Status filter
    if status:

        query = query.filter_by(
            status=status
        )

    # Search
    if q:

        query = query.join(Customer).filter(
            Customer.name.ilike(f'%{q}%')
        )

    orders = query.order_by(
        Order.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        'admin/orders/index.html',

        orders=orders,
        q=q,
        status=status
    )


# =========================================================
# ORDER DETAIL
# =========================================================
@admin_bp.route('/orders/<int:order_id>')
@admin_required
def order_detail(order_id):

    order = Order.query.get_or_404(
        order_id
    )

    return render_template(
        'admin/orders/detail.html',
        order=order
    )


# =========================================================
# UPDATE ORDER STATUS
# =========================================================
@admin_bp.route(
    '/orders/<int:order_id>/status',
    methods=['POST']
)
@admin_required
def update_order_status(order_id):

    order = Order.query.get_or_404(
        order_id
    )

    status = request.form.get(
        'status'
    )

    allowed = [
        'pending',
        'processing',
        'shipping',
        'delivered',
        'cancelled'
    ]

    if status not in allowed:

        flash(
            'Invalid status.',
            'danger'
        )

        return redirect(
            url_for(
                'admin.order_detail',
                order_id=order.id
            )
        )

    order.status = status

    db.session.commit()

    flash(
        'Order status updated.',
        'success'
    )

    return redirect(
        url_for(
            'admin.order_detail',
            order_id=order.id
        )
    )


# =========================================================
# CUSTOMERS
# =========================================================
@admin_bp.route('/customers')
@admin_required
def customers():

    page = request.args.get(
        'page',
        1,
        type=int
    )

    q = request.args.get(
        'q',
        ''
    ).strip()

    query = Customer.query

    if q:

        query = query.filter(
            Customer.name.ilike(f'%{q}%')
        )

    customers = query.order_by(
        Customer.created_at.desc()
    ).paginate(
        page=page,
        per_page=10,
        error_out=False
    )

    return render_template(
        'admin/customers/index.html',

        customers=customers,
        q=q
    )


# =========================================================
# CUSTOMER DETAIL
# =========================================================
@admin_bp.route('/customers/<int:customer_id>')
@admin_required
def customer_detail(customer_id):

    customer = Customer.query.get_or_404(
        customer_id
    )

    return render_template(
        'admin/customers/detail.html',
        customer=customer
    )


# =========================================================
# DISABLE CUSTOMER
# =========================================================
@admin_bp.route('/customers/<int:customer_id>/disable')
@admin_required
def disable_customer(customer_id):

    customer = Customer.query.get_or_404(
        customer_id
    )

    customer.is_active = False

    db.session.commit()

    flash(
        'Customer disabled.',
        'warning'
    )

    return redirect(
        url_for('admin.customers')
    )


# =========================================================
# STOCK LOGS
# =========================================================
@admin_bp.route('/stocks')
@admin_required
def stocks():

    page = request.args.get(
        'page',
        1,
        type=int
    )

    logs = StockLog.query.order_by(
        StockLog.created_at.desc()
    ).paginate(
        page=page,
        per_page=15,
        error_out=False
    )

    return render_template(
        'admin/stocks/index.html',
        logs=logs
    )