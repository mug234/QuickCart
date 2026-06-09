# Quick Cart — Grocery Management & Delivery System

A full-stack grocery storefront and inventory management application built with **Python**, **Flask**, and **MySQL**. Quick Cart provides role-based functionality for customers (product browsing, shopping cart, checkout, order tracking) and administrators (dashboard analytics, full CRUD management for products, categories, and orders).

The application automatically detects a local MySQL connection, and falls back to a self-configuring SQLite database with pre-seeded sample data if MySQL is unavailable.

---

## Features

### Customer Storefront
- **Product Catalog** — Browse all products with search and category filtering
- **Product Details** — View detailed product information with stock availability and related items
- **Shopping Cart** — Add, update quantity, and remove items with real-time subtotal calculation
- **Checkout & Orders** — Place orders from cart and track order status history
- **Order Cancellation** — Cancel pending orders directly from the order history page

### Admin Control Panel
- **Dashboard Analytics** — Key metrics including total revenue, product count, active orders, and low stock alerts
- **Product CRUD** — Create, read, update, and delete products with category binding and stock management
- **Category CRUD** — Manage grocery categories with custom descriptions and emoji icons
- **Order Management** — View all orders and update dispatch status (Pending → Processing → Shipped → Delivered → Cancelled)
- **Low Stock Monitoring** — Prioritized warnings for products below critical inventory thresholds

### Authentication & Authorization
- **User Registration & Login** — Session-based authentication with role assignment
- **Role-Based Access Control** — Admin and customer roles with route-level protection
- **Secure Logout** — Full session cleanup on sign out

---

## Technology Stack

| Layer        | Technology                                  |
|--------------|---------------------------------------------|
| Backend      | Python 3.8+, Flask 3.0                      |
| Database     | MySQL 8.0+ (primary), SQLite 3 (fallback)   |
| Frontend     | HTML5, CSS3, Tailwind CSS (CDN)              |
| Typography   | Inter (Google Fonts)                         |
| JavaScript   | Vanilla JS (navigation, notifications)      |

---

## Database Schema

The application uses 5 relational tables with foreign key constraints:

```
┌──────────┐       ┌────────────┐       ┌──────────┐
│  users   │       │ categories │       │ products │
├──────────┤       ├────────────┤       ├──────────┤
│ id (PK)  │       │ id (PK)    │       │ id (PK)  │
│ username │       │ name       │──────>│ cat_id   │
│ email    │       │ description│       │ name     │
│ password │       │ icon       │       │ price    │
│ role     │       │ created_at │       │ quantity │
│ created  │       └────────────┘       │ desc     │
└──────────┘                            │ image    │
     │                                  │ created  │
     │                                  │ updated  │
     │                                  └──────────┘
     │                                       │
     ├──────────────┐         ┌──────────────┘
     │              │         │
     v              v         v
┌──────────┐    ┌──────────┐
│  orders  │    │   cart   │
├──────────┤    ├──────────┤
│ id (PK)  │    │ id (PK)  │
│ user_id  │    │ user_id  │
│ total    │    │ prod_id  │
│ status   │    │ quantity │
│ order_dt │    │ added_at │
│ updated  │    └──────────┘
└──────────┘
```

**Relationships:**
- `products.category_id` → `categories.id` (Many-to-One)
- `cart.user_id` → `users.id` (Many-to-One)
- `cart.product_id` → `products.id` (Many-to-One)
- `orders.user_id` → `users.id` (Many-to-One)

All foreign keys use `ON DELETE CASCADE` for referential integrity.

---

## Project Structure

```
QuickCart/
├── app.py                         # Flask application entry point and route definitions
├── requirements.txt               # Python package dependencies
├── .gitignore                     # Files excluded from version control
├── README.md                      # Project documentation
│
├── database/
│   └── schema.sql                 # MySQL schema with table definitions and sample data
│
├── static/
│   ├── css/
│   │   └── style.css              # Custom CSS overrides
│   └── js/
│       └── main.js                # Client-side JavaScript
│
├── templates/
│   ├── base.html                  # Base layout with navbar and footer
│   ├── dashboard.html             # Public homepage with hero, stats, and categories
│   ├── products.html              # Product catalog with search and filters
│   ├── product_detail.html        # Single product detail page
│   ├── categories_public.html     # Public category listing
│   ├── cart.html                  # Shopping cart page
│   ├── orders.html                # Customer order history
│   ├── login.html                 # User login form
│   ├── register.html              # User registration form
│   │
│   └── admin/
│       ├── dashboard.html         # Admin analytics dashboard
│       ├── products.html          # Admin product CRUD management
│       ├── categories.html        # Admin category CRUD management
│       └── orders.html            # Admin order management
│
└── docs/                          # Documentation and project notes
```

---

## Setup & Installation

### Prerequisites
- Python 3.8 or higher
- MySQL 8.0+ (optional — SQLite fallback is automatic)
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/mug234/QuickCart.git
cd QuickCart
```

### Step 2: Create a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL (Optional)
If you want to use MySQL instead of the default SQLite fallback:

1. Ensure MySQL server is running on `localhost:3306`
2. Update the `DB_CONFIG` dictionary in `app.py`:
   ```python
   DB_CONFIG = {
       'host': 'localhost',
       'user': 'root',
       'password': 'YOUR_PASSWORD',
       'database': 'quickcart'
   }
   ```
3. The application will auto-create the database and tables on first run

### Step 5: Run the Application
```bash
python app.py
```

### Step 6: Open in Browser
Navigate to: [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## Demo Credentials

| Role     | Username   | Password      |
|----------|------------|---------------|
| Admin    | `admin`    | `admin123`    |
| Customer | `john_doe` | `password123` |
| Customer | `jane_smith` | `password123` |

---

## CRUD Operations

This project demonstrates full **Create, Read, Update, Delete** operations across multiple entities:

| Entity     | Create | Read | Update | Delete |
|------------|--------|------|--------|--------|
| Products   | ✅     | ✅   | ✅     | ✅     |
| Categories | ✅     | ✅   | ✅     | ✅     |
| Cart Items | ✅     | ✅   | ✅     | ✅     |
| Orders     | ✅     | ✅   | ✅     | ✅     |
| Users      | ✅     | ✅   | —      | —      |

---

## API Routes

### Public Routes
| Method | Route                 | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/`                   | Homepage                 |
| GET    | `/products`           | Product catalog          |
| GET    | `/product/<id>`       | Product detail           |
| GET    | `/categories`         | Category listing         |
| GET/POST | `/login`            | User authentication      |
| GET/POST | `/register`         | User registration        |
| GET    | `/logout`             | End session              |

### Customer Routes (Login Required)
| Method | Route                 | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/cart`               | View shopping cart       |
| POST/GET | `/cart/add/<id>`    | Add product to cart      |
| POST   | `/cart/update/<id>`   | Update cart quantity     |
| POST/GET | `/cart/remove/<id>` | Remove cart item         |
| POST   | `/checkout`           | Place order              |
| GET    | `/orders`             | View order history       |
| POST/GET | `/orders/cancel/<id>` | Cancel pending order   |

### Admin Routes (Admin Role Required)
| Method | Route                        | Description              |
|--------|------------------------------|--------------------------|
| GET    | `/admin/dashboard`           | Analytics dashboard      |
| GET    | `/admin/products`            | Manage products          |
| POST   | `/admin/products/add`        | Add product              |
| POST   | `/admin/products/edit/<id>`  | Edit product             |
| POST/GET | `/admin/products/delete/<id>` | Delete product        |
| GET    | `/admin/categories`          | Manage categories        |
| POST   | `/admin/categories/add`      | Add category             |
| POST   | `/admin/categories/edit/<id>` | Edit category           |
| POST/GET | `/admin/categories/delete/<id>` | Delete category     |
| GET    | `/admin/orders`              | Manage orders            |
| POST   | `/admin/orders/update/<id>`  | Update order status      |

---

## License

This project is developed for educational and portfolio demonstration purposes.
