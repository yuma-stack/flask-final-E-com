"""
auth blueprint – handles BOTH:
  - Customer login/register (storefront)
  - Admin login (redirects to /admin/login)
"""
from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app.blueprints.auth import auth_bp
from app.models import db, Customer
from app import bcrypt


# ── Customer Register ─────────────────────────────────────────────────────────
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        phone    = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All required fields must be filled.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif Customer.query.filter_by(email=email).first():
            flash('Email already registered. Please login.', 'warning')
        else:
            hashed   = bcrypt.generate_password_hash(password).decode('utf-8')
            customer = Customer(name=name, email=email,
                                phone=phone, password_hash=hashed)
            db.session.add(customer)
            db.session.commit()
            login_user(customer)
            session['role'] = 'customer'
            flash(f'Welcome to ShopKH, {customer.name}! 🎉', 'success')
            return redirect(url_for('index'))

    return render_template('auth/register.html')


# ── Customer Login ────────────────────────────────────────────────────────────
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if session.get('role') == 'admin':
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        customer = Customer.query.filter_by(email=email, is_active=True).first()
        if customer and bcrypt.check_password_hash(customer.password_hash, password):
            login_user(customer)
            session['role'] = 'customer'
            flash(f'Welcome back, {customer.name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')


# ── Logout ────────────────────────────────────────────────────────────────────
@auth_bp.route('/logout')
@login_required
def logout():
    role = session.pop('role', 'customer')
    logout_user()
    flash('You have been logged out.', 'info')
    if role == 'admin':
        return redirect(url_for('admin.login'))
    return redirect(url_for('index'))
