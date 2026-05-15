from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Admin / staff accounts – for dashboard login only."""
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.String(20), default='admin')   # 'admin' | 'staff'
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.email}>'


class Customer(UserMixin, db.Model):
    """Storefront customers – register / login on the frontend."""
    __tablename__ = 'customers'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    phone         = db.Column(db.String(20), nullable=True)
    address       = db.Column(db.String(300), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active     = db.Column(db.Boolean, default=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    cart_items = db.relationship('Cart', backref='customer', lazy=True,
                                 cascade='all, delete-orphan')
    orders     = db.relationship('Order', backref='customer', lazy=True)

    def get_id(self):
        return f'c_{self.id}'

    def __repr__(self):
        return f'<Customer {self.email}>'


class Category(db.Model):
    __tablename__ = 'categories'

    id        = db.Column(db.Integer, primary_key=True)
    name      = db.Column(db.String(100), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    products  = db.relationship('Product', backref='category', lazy=True)

    def __repr__(self):
        return f'<Category {self.name}>'


class Product(db.Model):
    __tablename__ = 'products'

    id             = db.Column(db.Integer, primary_key=True)
    name           = db.Column(db.String(150), nullable=False)
    description    = db.Column(db.Text, nullable=True)
    price          = db.Column(db.Numeric(10, 2), nullable=False)
    stock          = db.Column(db.Integer, default=0)
    image_small    = db.Column(db.String(300), nullable=True)
    image_medium   = db.Column(db.String(300), nullable=True)
    image_original = db.Column(db.String(300), nullable=True)
    category_id    = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    is_active      = db.Column(db.Boolean, default=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    cart_items  = db.relationship('Cart', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    stock_logs  = db.relationship('StockLog', backref='product', lazy=True)

    @property
    def image_url(self):
        return self.image_medium or self.image_original or self.image_small

    def __repr__(self):
        return f'<Product {self.name}>'


class Cart(db.Model):
    __tablename__ = 'cart'

    id          = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    product_id  = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity    = db.Column(db.Integer, default=1)

    def subtotal(self):
        return float(self.product.price) * self.quantity

    def __repr__(self):
        return f'<Cart customer={self.customer_id} product={self.product_id}>'


class Order(db.Model):
    __tablename__ = 'orders'

    id             = db.Column(db.Integer, primary_key=True)
    customer_id    = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    total_price    = db.Column(db.Numeric(10, 2), nullable=False)
    status         = db.Column(db.String(50), default='pending')
    payment_method = db.Column(db.String(50), default='cod')
    payment_status = db.Column(db.String(30), default='unpaid')
    shipping_name  = db.Column(db.String(100), nullable=True)
    shipping_phone = db.Column(db.String(30), nullable=True)
    shipping_addr  = db.Column(db.String(300), nullable=True)
    note           = db.Column(db.Text, nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy=True,
                            cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Order {self.id} status={self.status}>'


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity   = db.Column(db.Integer, nullable=False)
    price      = db.Column(db.Numeric(10, 2), nullable=False)

    def subtotal(self):
        return float(self.price) * self.quantity

    def __repr__(self):
        return f'<OrderItem order={self.order_id} product={self.product_id}>'


class StockLog(db.Model):
    __tablename__ = 'stock_logs'

    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    change     = db.Column(db.Integer, nullable=False)
    reason     = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<StockLog product={self.product_id} change={self.change}>'
