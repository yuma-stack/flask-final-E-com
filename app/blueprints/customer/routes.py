"""
Customer profile module – view & edit own account, address, order history.
Requires: session role == 'customer'
"""
from flask import render_template, redirect, url_for, flash, request, session
from flask_login import login_required, current_user
from app.blueprints.customer import customer_bp
from app.models import db, Customer, Order
from app import bcrypt
from functools import wraps


def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'customer':
            flash('Please log in as a customer.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@customer_bp.route('/profile')
@login_required
@customer_required
def profile():
    orders = Order.query.filter_by(customer_id=current_user.id)\
                        .order_by(Order.created_at.desc()).all()
    return render_template('customer/profile.html', orders=orders)


@customer_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
@customer_required
def edit_profile():
    if request.method == 'POST':
        current_user.name    = request.form.get('name', '').strip()
        current_user.phone   = request.form.get('phone', '').strip()
        current_user.address = request.form.get('address', '').strip()

        new_pw  = request.form.get('new_password', '')
        confirm = request.form.get('confirm_password', '')
        if new_pw:
            if len(new_pw) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return redirect(url_for('customer.edit_profile'))
            if new_pw != confirm:
                flash('Passwords do not match.', 'danger')
                return redirect(url_for('customer.edit_profile'))
            current_user.password_hash = bcrypt.generate_password_hash(new_pw).decode('utf-8')

        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('customer.profile'))

    return render_template('customer/edit_profile.html')
