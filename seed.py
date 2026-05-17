"""
seed.py – Populate the database with sample data.
Run: python seed.py
"""

import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app
from app.models import db, User, Customer, Category, Product
from flask_bcrypt import Bcrypt

app = create_app('development')
bcrypt = Bcrypt(app)

with app.app_context():

    print("🔄 Dropping existing tables...")
    db.drop_all()

    print("🔄 Creating tables...")
    db.create_all()

    print("✅ Tables created successfully!")

    # =========================
    # Categories
    # =========================
    electronics = Category(name='Electronics')
    fashion     = Category(name='Fashion')

    db.session.add_all([electronics, fashion])
    db.session.flush()

    # =========================
    # Admin User
    # =========================
    admin = User(
        name='Admin User',
        email='admin@shopkh.com',
        password_hash=bcrypt.generate_password_hash(
            'admin123'
        ).decode('utf-8'),
        role='admin'
    )

    db.session.add(admin)

    # =========================
    # Demo Customer
    # =========================
    customer = Customer(
        name='Tola San',
        email='tola@shopkh.com',
        phone='012 345 678',
        address='Phnom Penh, Cambodia',
        password_hash=bcrypt.generate_password_hash(
            'tola123'
        ).decode('utf-8'),
    )

    db.session.add(customer)
    db.session.flush()

    # =========================
    # Products
    # =========================
    products = [

        # ======================================
        # ELECTRONICS
        # ======================================

        Product(
            name='Sony WH-1000XM5 Headphones',
            description='Industry-leading noise cancelling headphones with 30-hour battery life.',
            price=299.99,
            stock=25,

            image_small='uploads/products/headphone.jpg',
            image_medium='uploads/products/headphone.jpg',
            image_original='uploads/products/headphone.jpg',

            category_id=electronics.id,
            is_active=True
        ),

        Product(
            name='Apple MacBook Air M2',
            description='Supercharged by M2 chip. 18-hour battery, strikingly thin design.',
            price=1099.00,
            stock=10,

            image_small='uploads/products/macbook.jpg',
            image_medium='uploads/products/macbook.jpg',
            image_original='uploads/products/macbook.jpg',

            category_id=electronics.id,
            is_active=True
        ),

        Product(
            name='Samsung 65" 4K QLED TV',
            description='Quantum Dot technology, over a billion shades of color. Smart TV.',
            price=799.00,
            stock=8,

            image_small='uploads/products/tv.jpg',
            image_medium='uploads/products/tv.jpg',
            image_original='uploads/products/tv.jpg',

            category_id=electronics.id,
            is_active=True
        ),

        Product(
            name='Canon EOS R50 Camera',
            description='Compact mirrorless camera with 4K recording and fast autofocus.',
            price=899.99,
            stock=15,

            image_small='uploads/products/camera.jpg',
            image_medium='uploads/products/camera.jpg',
            image_original='uploads/products/camera.jpg',

            category_id=electronics.id,
            is_active=True
        ),

        Product(
            name='JBL Portable Bluetooth Speaker',
            description='Waterproof portable speaker with deep bass and 12-hour playtime.',
            price=129.99,
            stock=35,

            image_small='uploads/products/speaker.jpg',
            image_medium='uploads/products/speaker.jpg',
            image_original='uploads/products/speaker.jpg',

            category_id=electronics.id,
            is_active=True
        ),

        # ======================================
        # FASHION
        # ======================================

        Product(
            name='Classic Linen Shirt',
            description="Breathable premium linen shirt perfect for Cambodia's tropical climate.",
            price=49.99,
            stock=60,

            image_small='uploads/products/shirt.jpg',
            image_medium='uploads/products/shirt.jpg',
            image_original='uploads/products/shirt.jpg',

            category_id=fashion.id,
            is_active=True
        ),

        Product(
            name='Leather Crossbody Bag',
            description='Handcrafted genuine leather crossbody bag with adjustable strap.',
            price=89.99,
            stock=30,

            image_small='uploads/products/bag.jpg',
            image_medium='uploads/products/bag.jpg',
            image_original='uploads/products/bag.jpg',

            category_id=fashion.id,
            is_active=True
        ),

        Product(
            name='Classic White Sneakers',
            description='Minimalist everyday sneakers with comfortable cushioned sole.',
            price=69.99,
            stock=45,

            image_small='uploads/products/shoes.jpg',
            image_medium='uploads/products/shoes.jpg',
            image_original='uploads/products/shoes.jpg',

            category_id=fashion.id,
            is_active=True
        ),

        Product(
            name='Luxury Analog Watch',
            description='Elegant stainless steel watch with premium leather strap.',
            price=199.99,
            stock=20,

            image_small='uploads/products/watch.jpg',
            image_medium='uploads/products/watch.jpg',
            image_original='uploads/products/watch.jpg',

            category_id=fashion.id,
            is_active=True
        ),

        Product(
            name='Modern Black Hoodie',
            description='Soft fleece hoodie with modern oversized streetwear design.',
            price=59.99,
            stock=50,

            image_small='uploads/products/hoodie.jpg',
            image_medium='uploads/products/hoodie.jpg',
            image_original='uploads/products/hoodie.jpg',

            category_id=fashion.id,
            is_active=True
        ),
    ]

    db.session.add_all(products)

    db.session.commit()

    print("✅ Database seeded successfully!")

    print("─" * 50)
    print("Admin")
    print("Email: admin@shopkh.com")
    print("Password: admin123")
    print("Login: /admin/login")
    print("─" * 50)

    print("Customer")
    print("Email: tola@shopkh.com")
    print("Password: tola123")
    print("Login: /auth/login")
    print("─" * 50)