"""
seed.py – Populate the database with sample data.
Run: python seed.py
"""
import os
from dotenv import load_dotenv

# Load environment variables before importing the app
load_dotenv()

from app import create_app
from app.models import db, User, Customer, Category, Product
from flask_bcrypt import Bcrypt

app    = create_app('development')
bcrypt = Bcrypt(app)

with app.app_context():
    # This will now use the encoded password from your config logic
    print("🔄 Connecting to database and dropping existing tables...")
    db.drop_all()
    db.create_all()
    print("✅ Tables created (with new columns like image_small).")

    # Categories
    electronics = Category(name='Electronics')
    fashion     = Category(name='Fashion')
    db.session.add_all([electronics, fashion])
    db.session.flush()

    # Admin user
    admin = User(
        name          = 'Admin User',
        email         = 'admin@shopkh.com',
        password_hash = bcrypt.generate_password_hash('admin123').decode('utf-8'),
        role          = 'admin'
    )
    db.session.add(admin)

    # Demo customer
    customer = Customer(
        name          = 'Tola San',
        email         = 'tola@shopkh.com',
        phone         = '012 345 678',
        address       = 'Phnom Penh, Cambodia',
        password_hash = bcrypt.generate_password_hash('tola123').decode('utf-8'),
    )
    db.session.add(customer)
    db.session.flush()

    # Products (Matching your updated model columns)
    products = [
        Product(
            name        = 'Sony WH-1000XM5 Headphones',
            description = 'Industry-leading noise cancelling headphones with 30-hour battery life.',
            price       = 299.99, stock=25,
            image_small = None, image_medium=None, image_original=None,
            category_id = electronics.id,
            is_active   = True
        ),
        Product(
            name        = 'Apple MacBook Air M2',
            description = 'Supercharged by M2 chip. 18-hour battery, strikingly thin design.',
            price       = 1099.00, stock=10,
            image_small = None, image_medium=None, image_original=None,
            category_id = electronics.id,
            is_active   = True
        ),
        Product(
            name        = 'Samsung 65" 4K QLED TV',
            description = 'Quantum Dot technology, over a billion shades of color. Smart TV.',
            price       = 799.00, stock=8,
            image_small = None, image_medium=None, image_original=None,
            category_id = electronics.id,
            is_active   = True
        ),
        Product(
            name        = 'Classic Linen Shirt',
            description = "Breathable premium linen shirt perfect for Cambodia's tropical climate.",
            price       = 49.99, stock=60,
            image_small = None, image_medium=None, image_original=None,
            category_id = fashion.id,
            is_active   = True
        ),
        Product(
            name        = 'Leather Crossbody Bag',
            description = 'Handcrafted genuine leather crossbody bag with adjustable strap.',
            price       = 89.99, stock=30,
            image_small = None, image_medium=None, image_original=None,
            category_id = fashion.id,
            is_active   = True
        ),
    ]
    db.session.add_all(products)
    db.session.commit()
    print("✅ Seeded successfully!")
    print("─" * 45)
    print("Admin  → admin@shopkh.com  / admin123  (go to /admin/login)")
    print("Customer → tola@shopkh.com / tola123   (go to /auth/login)")
    print("─" * 45)