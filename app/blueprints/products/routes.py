from flask import render_template, redirect, url_for, flash, request, abort, current_app, session
from flask_login import login_required, current_user
from app.blueprints.products import products_bp
from app.models import db, Product, Category, StockLog
from functools import wraps
import os
from PIL import Image as PILImage
import uuid


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'admin' or not current_user.is_authenticated:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def save_product_images(file_obj):
    """Save uploaded image in three sizes. Returns (small, medium, original) paths."""
    ext       = os.path.splitext(file_obj.filename)[1].lower() or '.jpg'
    base_name = uuid.uuid4().hex
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'products')
    os.makedirs(upload_dir, exist_ok=True)

    img = PILImage.open(file_obj)
    img = img.convert('RGB')

    sizes = {
        'small':    (150, 150),
        'medium':   (400, 400),
        'original': None,
    }
    paths = {}
    for label, size in sizes.items():
        fname = f'{base_name}_{label}.jpg'
        fpath = os.path.join(upload_dir, fname)
        if size:
            thumb = img.copy()
            thumb.thumbnail(size, PILImage.LANCZOS)
            # Pad to exact square
            canvas = PILImage.new('RGB', size, (248, 249, 250))
            offset = ((size[0] - thumb.width) // 2,
                      (size[1] - thumb.height) // 2)
            canvas.paste(thumb, offset)
            canvas.save(fpath, 'JPEG', quality=85)
        else:
            img.save(fpath, 'JPEG', quality=90)
        paths[label] = f'uploads/products/{fname}'

    return paths['small'], paths['medium'], paths['original']


# ── Public routes ─────────────────────────────────────────────────────────────

@products_bp.route('/')
def list():
    q           = request.args.get('q', '').strip()
    category_id = request.args.get('category', type=int)
    page        = request.args.get('page', 1, type=int)

    query = Product.query.filter_by(is_active=True).filter(Product.stock > 0)
    if q:
        query = query.filter(Product.name.ilike(f'%{q}%'))
    if category_id:
        query = query.filter_by(category_id=category_id)

    products   = query.paginate(page=page, per_page=12, error_out=False)
    categories = Category.query.filter_by(is_active=True).all()

    return render_template('products/list.html', products=products,
                           categories=categories, q=q,
                           selected_category=category_id)


@products_bp.route('/<int:product_id>')
def detail(product_id):
    product = Product.query.filter_by(id=product_id, is_active=True).first_or_404()
    related = Product.query.filter_by(is_active=True,
                                      category_id=product.category_id)\
                           .filter(Product.id != product.id).limit(4).all()
    return render_template('products/detail.html', product=product, related=related)


# ── Admin routes (all behind admin_required) ──────────────────────────────────

@products_bp.route('/admin/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create():
    categories = Category.query.filter_by(is_active=True).all()
    if request.method == 'POST':
        name        = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price       = request.form.get('price', 0, type=float)
        stock       = request.form.get('stock', 0, type=int)
        category_id = request.form.get('category_id', type=int)
        file_obj    = request.files.get('image_file')

        if not name or price <= 0:
            flash('Name and valid price are required.', 'danger')
        else:
            small = medium = original = None
            if file_obj and file_obj.filename:
                try:
                    small, medium, original = save_product_images(file_obj)
                except Exception as e:
                    flash(f'Image error: {e}', 'danger')
                    return render_template('admin/products/form.html',
                                           product=None, categories=categories)

            product = Product(name=name, description=description,
                              price=price, stock=stock,
                              image_small=small, image_medium=medium,
                              image_original=original,
                              category_id=category_id)
            db.session.add(product)
            db.session.flush()
            if stock > 0:
                db.session.add(StockLog(product_id=product.id,
                                        change=stock, reason='Initial stock'))
            db.session.commit()
            flash('Product created successfully!', 'success')
            return redirect(url_for('admin.products'))

    return render_template('admin/products/form.html',
                           product=None, categories=categories)


@products_bp.route('/admin/<int:product_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(product_id):
    product    = Product.query.get_or_404(product_id)
    categories = Category.query.filter_by(is_active=True).all()

    if request.method == 'POST':
        old_stock = product.stock
        product.name        = request.form.get('name', '').strip()
        product.description = request.form.get('description', '').strip()
        product.price       = request.form.get('price', 0, type=float)
        product.stock       = request.form.get('stock', 0, type=int)
        product.category_id = request.form.get('category_id', type=int)
        file_obj            = request.files.get('image_file')

        if file_obj and file_obj.filename:
            try:
                small, medium, original = save_product_images(file_obj)
                product.image_small    = small
                product.image_medium   = medium
                product.image_original = original
            except Exception as e:
                flash(f'Image error: {e}', 'danger')
                return render_template('admin/products/form.html',
                                       product=product, categories=categories)

        diff = product.stock - old_stock
        if diff != 0:
            db.session.add(StockLog(product_id=product.id, change=diff,
                                    reason='Manual adjustment'))
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin.products'))

    return render_template('admin/products/form.html',
                           product=product, categories=categories)


@products_bp.route('/admin/<int:product_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = False          # soft-delete only
    db.session.commit()
    flash(f'"{product.name}" has been deactivated.', 'info')
    return redirect(url_for('admin.products'))


@products_bp.route('/admin/<int:product_id>/restore', methods=['POST'])
@login_required
@admin_required
def restore(product_id):
    product = Product.query.get_or_404(product_id)
    product.is_active = True
    db.session.commit()
    flash(f'"{product.name}" has been restored.', 'success')
    return redirect(url_for('admin.products'))
