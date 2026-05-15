from flask import Flask, render_template, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

from app.models import db, User, Customer
from app.config import config

migrate       = Migrate()
login_manager = LoginManager()
bcrypt        = Bcrypt()


@login_manager.user_loader
def load_user(user_id):
    """Handle both admin (plain int) and customer (c_<int>) sessions."""
    if str(user_id).startswith('c_'):
        return Customer.query.get(int(user_id[2:]))
    return User.query.get(int(user_id))


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    login_manager.login_view             = 'auth.login'
    login_manager.login_message          = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    # ── Blueprints ────────────────────────────────────────────────
    from app.blueprints.auth.routes     import auth_bp
    from app.blueprints.customer.routes import customer_bp
    from app.blueprints.products.routes import products_bp
    from app.blueprints.cart.routes     import cart_bp
    from app.blueprints.orders.routes   import orders_bp
    from app.blueprints.admin.routes    import admin_bp

    app.register_blueprint(auth_bp,     url_prefix='/auth')
    app.register_blueprint(customer_bp, url_prefix='/customer')
    app.register_blueprint(products_bp, url_prefix='/products')
    app.register_blueprint(cart_bp,     url_prefix='/cart')
    app.register_blueprint(orders_bp,   url_prefix='/orders')
    app.register_blueprint(admin_bp,    url_prefix='/admin')

    # ── App-level routes ──────────────────────────────────────────
    from app.models import Product, Category

    @app.route('/')
    def index():
        featured   = Product.query.filter_by(is_active=True)\
                                  .filter(Product.stock > 0).limit(8).all()
        categories = Category.query.filter_by(is_active=True).all()
        return render_template('index.html', featured=featured, categories=categories)

    @app.route('/contact')
    def contact():
        return render_template('contact.html')

    # ── Error handlers ────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    return app
