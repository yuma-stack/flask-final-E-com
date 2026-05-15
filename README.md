# ShopKH – Flask E-Commerce

A full-featured Flask e-commerce application with a **separate Admin Dashboard** and **Customer Storefront**.

---

## Architecture

```
app/
├── blueprints/
│   ├── auth/       – Customer login, register, logout
│   ├── customer/   – Customer profile & edit
│   ├── products/   – Public product listing + admin CRUD
│   ├── cart/       – Shopping cart (customers only)
│   ├── orders/     – Checkout, order history, tracking
│   └── admin/      – Separate admin panel (Dashboard, Products, Customers, Orders, Categories, Stock)
├── templates/
│   ├── admin/      – Admin-only templates (sidebar layout, separate from frontend)
│   │   ├── auth/
│   │   ├── products/
│   │   ├── customers/
│   │   ├── orders/
│   │   ├── categories/
│   │   └── stock/
│   ├── auth/       – Customer login & register
│   ├── customer/   – Profile pages
│   ├── products/   – Product list & detail
│   ├── orders/     – Order tracking
│   └── errors/     – 404, 500
├── static/
│   ├── css/custom.css
│   ├── js/main.js
│   └── uploads/products/  ← auto-generated image variants
└── models.py       – User, Customer, Product, Category, Cart, Order, OrderItem, StockLog
```

---

## Key Features

### Frontend (Customers)
- **Register / Login** as a customer at `/auth/register` and `/auth/login`
- **Browse & search** products with category filters and pagination
- **Add to cart** – stays on the same page (no redirect to cart)
- **Checkout** – with Shipping details + 3 payment options:
  - 💵 Cash on Delivery (COD)
  - 💳 Credit / Debit Card
  - 📱 Bakong (KHQR)
- **Track Orders** – full status timeline (pending → processing → shipped → delivered)
- **My Profile** – view & edit name, phone, address, password
- **Contact Page** – sends message via Telegram Bot

### Admin Dashboard (`/admin/login`)
- **Separate session** from customer accounts
- **Products module** – create/edit with local image upload (auto-generates small/medium/original sizes), soft-delete
- **Customers module** – list, detail, activate/deactivate, with pagination
- **Orders module** – filter by status, update status, full order detail
- **Categories module** – create, activate/deactivate
- **Stock module** – view all stock, filter low stock, manual adjustments with audit log

---

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your database URL and secret key

# 3. Seed the database
python seed.py

# 4. Run
python run.py
```

## Access

| Role     | URL                  | Credentials                  |
|----------|----------------------|------------------------------|
| Customer | `/auth/login`        | tola@shopkh.com / tola123    |
| Admin    | `/admin/login`       | admin@shopkh.com / admin123  |

## Telegram Contact Bot Setup

In `templates/contact.html`, replace:
```js
const BOT_TOKEN = 'YOUR_BOT_TOKEN';
const CHAT_ID   = 'YOUR_CHAT_ID';
```

Get your bot token from [@BotFather](https://t.me/BotFather) and your chat ID by messaging your bot and visiting:
`https://api.telegram.org/bot<TOKEN>/getUpdates`

---

## Notes

- **Admins cannot add products to cart** – the cart is customer-only
- **Soft delete** – deleting a product/category just marks it `is_active=False`; it stays in the DB and can be restored
- **Product images** – uploaded via admin; auto-scaled to 3 sizes (150×150, 400×400, original)
- **Sessions** – `session['role']` tracks whether the logged-in user is `'customer'` or `'admin'`
