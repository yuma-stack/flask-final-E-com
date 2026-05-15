from flask import (render_template, redirect, url_for, flash,
                   request, session, abort)
from flask_login import login_user, logout_user, login_required, current_user
from functools import wraps
from app.blueprints.admin import admin_bp
from app.models import db, Product, Order, Customer, Category, User, StockLog
from app import bcrypt


# ── Guard: Ensures ONLY Admin users can enter ───────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Check if user is authenticated AND has the admin role
        if not current_user.is_authenticated or session.get('role') != 'admin':
            flash("Administrator access required.", "danger")
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)

    return decorated


# ── Admin Auth ────────────────────────────────────────────────────────────────
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If already an admin, don't show login page
    if current_user.is_authenticated and session.get('role') == 'admin':
        return redirect(url_for('admin.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email, is_active=True).first()

        # Verify user exists, is an admin, and password matches
        if user and user.role == 'admin' and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            session['role'] = 'admin'
            flash(f'Welcome, {user.name}!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid admin credentials.', 'danger')

    return render_template('admin/auth/login.html')


@admin_bp.route('/logout')
def logout():
    session.pop('role', None)
    logout_user()
    flash('Logged out of admin panel.', 'info')
    return redirect(url_for('admin.login'))


# ── Dashboard ─────────────────────────────────────────────────────────────────
@admin_bp.route('/')
@admin_required  # admin_required already handles login check
def dashboard():
    total_products = Product.query.filter_by(is_active=True).count()
    total_orders = Order.query.count()
    total_customers = Customer.query.filter_by(is_active=True).count()
    pending_orders = Order.query.filter_by(status='pending').count()
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           total_products=total_products,
                           total_orders=total_orders,
                           total_customers=total_customers,
                           pending_orders=pending_orders,
                           recent_orders=recent_orders)


# ── Products Module ───────────────────────────────────────────────────────────
@admin_bp.route('/products')
@admin_required
def products():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    status = request.args.get('status', 'active')

    query = Product.query
    if q:
        query = query.filter(Product.name.ilike(f'%{q}%'))
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'inactive':
        query = query.filter_by(is_active=False)

    products = query.order_by(Product.created_at.desc()) \
        .paginate(page=page, per_page=15, error_out=False)

    return render_template('admin/products/index.html',
                           products=products, q=q, status=status)

# ... (rest of your routes remain the same, just use @admin_required)