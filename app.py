"""
Quick Cart - Grocery Management & Delivery System
Main Application Entry Point
"""

import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from mysql.connector import Error


# ============================================
# Application Configuration
# ============================================

app = Flask(__name__)
app.secret_key = 'quickcart_flask_secret_key'

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',           # Update with your MySQL password
    'database': 'quickcart'
}

# Database type global variable ('mysql' or 'sqlite')
DB_TYPE = 'mysql'


# ============================================
# Database Utilities
# ============================================

def check_db_type():
    """Detect whether MySQL is available; fallback to SQLite otherwise."""
    global DB_TYPE
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        if connection.is_connected():
            connection.close()
            DB_TYPE = 'mysql'
            print("Successfully verified MySQL connectivity. Using MySQL.")
            return
    except Exception as e:
        print(f"MySQL connection check failed ({e}). Falling back to SQLite database.")
    
    DB_TYPE = 'sqlite'


def get_db_connection():
    """Create and return a database connection based on active DB_TYPE."""
    global DB_TYPE
    if DB_TYPE == 'mysql':
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            if connection.is_connected():
                return connection
        except Error as e:
            print(f"Runtime error connecting to MySQL: {e}. Switching to SQLite fallback.")
            DB_TYPE = 'sqlite'
            
    if DB_TYPE == 'sqlite':
        try:
            os.makedirs('database', exist_ok=True)
            connection = sqlite3.connect('database/quickcart.db')
            connection.execute("PRAGMA foreign_keys = ON;")
            connection.row_factory = sqlite3.Row
            return connection
        except Exception as e:
            print(f"Error connecting to SQLite database: {e}")
            
    return None


def close_db_connection(connection, cursor=None):
    """Safely close a database cursor and connection."""
    if cursor:
        cursor.close()
    if connection:
        if DB_TYPE == 'mysql' and hasattr(connection, 'is_connected') and connection.is_connected():
            connection.close()
        elif DB_TYPE == 'sqlite':
            connection.close()


def db_query(query, params=None, fetch='all', commit=False):
    """
    Execute a database query on the active database engine.
    Handles syntax translation (%s to ? for SQLite) and returns clean dictionaries.
    """
    connection = get_db_connection()
    if not connection:
        return None

    cursor = None
    result = None
    try:
        if DB_TYPE == 'mysql':
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            if commit:
                connection.commit()
                result = cursor.lastrowid
            else:
                if fetch == 'all':
                    result = cursor.fetchall()
                elif fetch == 'one':
                    result = cursor.fetchone()
        else:  # sqlite
            translated_query = query.replace('%s', '?')
            cursor = connection.cursor()
            cursor.execute(translated_query, params or ())
            if commit:
                connection.commit()
                result = cursor.lastrowid
            else:
                if fetch == 'all':
                    rows = cursor.fetchall()
                    result = [dict(row) for row in rows]
                elif fetch == 'one':
                    row = cursor.fetchone()
                    result = dict(row) if row else None
    except Exception as e:
        print(f"Database error executing query: {query}. Error: {e}")
        if commit:
            connection.rollback()
    finally:
        close_db_connection(connection, cursor)

    return result


def initialize_database():
    """Create the quickcart database if it does not exist (MySQL only)."""
    if DB_TYPE == 'mysql':
        try:
            connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password']
            )
            cursor = connection.cursor()
            cursor.execute(
                "CREATE DATABASE IF NOT EXISTS quickcart "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            close_db_connection(connection, cursor)
            print("MySQL database 'quickcart' is ready.")
        except Error as e:
            print(f"Error initializing MySQL database: {e}")
    else:
        os.makedirs('database', exist_ok=True)
        print("SQLite database folder initialized.")


def create_tables():
    """Create all database tables if they do not exist."""
    if DB_TYPE == 'mysql':
        connection = get_db_connection()
        if not connection:
            return
        cursor = connection.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    username    VARCHAR(50)  NOT NULL UNIQUE,
                    email       VARCHAR(100) NOT NULL UNIQUE,
                    password    VARCHAR(255) NOT NULL,
                    role        ENUM('admin', 'customer') DEFAULT 'customer',
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    name        VARCHAR(100) NOT NULL UNIQUE,
                    description TEXT,
                    icon        VARCHAR(10),
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    name        VARCHAR(150) NOT NULL,
                    category_id INT NOT NULL,
                    price       DECIMAL(10, 2) NOT NULL,
                    quantity    INT NOT NULL DEFAULT 0,
                    description TEXT,
                    image_url   VARCHAR(255),
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cart (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    user_id     INT NOT NULL,
                    product_id  INT NOT NULL,
                    quantity    INT NOT NULL DEFAULT 1,
                    added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id           INT AUTO_INCREMENT PRIMARY KEY,
                    user_id      INT NOT NULL,
                    total_amount DECIMAL(10, 2) NOT NULL,
                    status       ENUM('pending', 'processing', 'shipped', 'delivered', 'cancelled')
                                 DEFAULT 'pending',
                    order_date   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB
            """)
            connection.commit()
            print("All MySQL tables verified/created.")
        except Error as e:
            print(f"Error creating MySQL tables: {e}")
        finally:
            close_db_connection(connection, cursor)
    else:  # SQLite
        connection = get_db_connection()
        if not connection:
            return
        cursor = connection.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    username    TEXT NOT NULL UNIQUE,
                    email       TEXT NOT NULL UNIQUE,
                    password    TEXT NOT NULL,
                    role        TEXT DEFAULT 'customer',
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    name        TEXT NOT NULL UNIQUE,
                    description TEXT,
                    icon        TEXT,
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    name        TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    price       REAL NOT NULL,
                    quantity    INTEGER NOT NULL DEFAULT 0,
                    description TEXT,
                    image_url   TEXT,
                    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cart (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL,
                    product_id  INTEGER NOT NULL,
                    quantity    INTEGER NOT NULL DEFAULT 1,
                    added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id      INTEGER NOT NULL,
                    total_amount REAL NOT NULL,
                    status       TEXT DEFAULT 'pending',
                    order_date   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            """)
            connection.commit()
            print("All SQLite tables verified/created.")
        except Exception as e:
            print(f"Error creating SQLite tables: {e}")
        finally:
            connection.close()


def insert_sample_data():
    """Insert sample records if the users table is empty."""
    user_count = db_query("SELECT COUNT(*) as count FROM users", fetch='one')
    if user_count and user_count['count'] > 0:
        print("Sample data already exists. Skipping insertion.")
        return

    # Seed Users
    db_query("""
        INSERT INTO users (username, email, password, role) VALUES
            ('admin',      'admin@quickcart.com', 'admin123',    'admin'),
            ('john_doe',   'john@example.com',    'password123', 'customer'),
            ('jane_smith', 'jane@example.com',    'password123', 'customer')
    """, commit=True)

    # Seed Categories
    db_query("""
        INSERT INTO categories (name, description, icon) VALUES
            ('Fruits & Vegetables', 'Fresh farm produce and organic vegetables',  '🥬'),
            ('Dairy & Eggs',        'Milk, cheese, butter, and fresh eggs',       '🥛'),
            ('Bakery',              'Freshly baked bread, cakes, and pastries',   '🍞'),
            ('Beverages',           'Juices, soft drinks, tea, and coffee',       '🥤'),
            ('Snacks',              'Chips, nuts, cookies, and treats',           '🍿'),
            ('Meat & Seafood',      'Fresh meat, chicken, and seafood',           '🥩'),
            ('Frozen Foods',        'Frozen vegetables, ice cream, and meals',    '🧊'),
            ('Household',           'Cleaning supplies and household essentials', '🧹')
    """, commit=True)

    # Seed Products
    db_query("""
        INSERT INTO products (name, category_id, price, quantity, description) VALUES
            ('Fresh Apples (1 kg)',           1,  3.99, 150, 'Crisp and juicy red apples sourced from local farms'),
            ('Organic Bananas (1 dozen)',     1,  2.49, 200, 'Organic bananas, naturally ripened'),
            ('Baby Spinach (250g)',           1,  1.99,  80, 'Fresh baby spinach leaves, pre-washed and ready to eat'),
            ('Whole Milk (1L)',               2,  1.79, 120, 'Full cream whole milk, pasteurized and homogenized'),
            ('Free Range Eggs (12 pack)',     2,  4.99,  90, 'Farm fresh free range eggs from pasture-raised hens'),
            ('Cheddar Cheese (200g)',         2,  3.49,  60, 'Aged cheddar cheese block with rich flavor'),
            ('Sourdough Bread',              3,  4.29,  45, 'Artisan sourdough bread, freshly baked daily'),
            ('Croissants (4 pack)',           3,  5.99,  30, 'Buttery French croissants, flaky and golden'),
            ('Orange Juice (1L)',             4,  3.29, 100, '100% pure squeezed orange juice, no added sugar'),
            ('Green Tea (20 bags)',           4,  2.99,  75, 'Premium Japanese green tea bags'),
            ('Mixed Nuts (500g)',             5,  7.99,  55, 'Roasted almonds, cashews, and walnuts blend'),
            ('Potato Chips (150g)',           5,  2.49, 200, 'Classic salted potato chips, crispy and crunchy'),
            ('Chicken Breast (500g)',         6,  6.99,  40, 'Boneless skinless chicken breast, fresh cut'),
            ('Atlantic Salmon (300g)',        6,  9.99,  25, 'Fresh Atlantic salmon fillet, skin-on'),
            ('Frozen Mixed Vegetables (1kg)', 7,  3.49,  85, 'Peas, corn, carrots, and beans mix'),
            ('Dish Soap (500ml)',             8,  2.99, 110, 'Antibacterial lemon-scented dish soap')
    """, commit=True)

    # Seed Cart
    db_query("""
        INSERT INTO cart (user_id, product_id, quantity) VALUES
            (2, 1, 2),
            (2, 7, 1),
            (3, 4, 3)
    """, commit=True)

    # Seed Orders
    db_query("""
        INSERT INTO orders (user_id, total_amount, status) VALUES
            (2, 25.47, 'delivered'),
            (3, 18.76, 'processing'),
            (2, 42.95, 'pending'),
            (3, 15.28, 'shipped')
    """, commit=True)

    print("Pre-seeded sample data successfully.")


# ============================================
# Decorators for Authentication & Access Control
# ============================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "error")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Administrator privileges required.", "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


# ============================================
# Routes
# ============================================

@app.route('/')
def index():
    """Render the homepage with categories from the database."""
    categories = db_query("SELECT id, name, description, icon FROM categories ORDER BY id")
    
    # Fetch summary stats from database
    stats = {'products': 0, 'categories': 0, 'orders': 0, 'users': 0}
    
    p_cnt = db_query("SELECT COUNT(*) as count FROM products", fetch='one')
    if p_cnt:
        stats['products'] = p_cnt['count']
        
    c_cnt = db_query("SELECT COUNT(*) as count FROM categories", fetch='one')
    if c_cnt:
        stats['categories'] = c_cnt['count']
        
    o_cnt = db_query("SELECT COUNT(*) as count FROM orders", fetch='one')
    if o_cnt:
        stats['orders'] = o_cnt['count']
        
    u_cnt = db_query("SELECT COUNT(*) as count FROM users", fetch='one')
    if u_cnt:
        stats['users'] = u_cnt['count']

    db_connected = (DB_TYPE is not None)

    return render_template('dashboard.html', categories=categories, stats=stats,
                           db_connected=db_connected, db_type=DB_TYPE)


# ---- User Authentication Routes ----

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Log in page and user authentication handler."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        user = db_query(
            "SELECT * FROM users WHERE username = %s AND password = %s",
            (username, password),
            fetch='one'
        )
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f"Welcome back, {user['username']}!", "success")
            
            if user['role'] == 'admin':
                return redirect(url_for('index'))
            return redirect(url_for('index'))
        else:
            flash("Invalid username or password.", "error")
            
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new customer accounts."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not email or not password:
            flash("All fields are required.", "error")
            return render_template('register.html')
            
        # Check if username or email already exists
        exists = db_query(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username, email),
            fetch='one'
        )
        if exists:
            flash("Username or email already registered.", "error")
            return render_template('register.html')
            
        try:
            db_query(
                "INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, 'customer')",
                (username, email, password),
                commit=True
            )
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"Registration failed: {e}", "error")
            
    return render_template('register.html')


@app.route('/logout')
def logout():
    """Clear user session and log out."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))


@app.route('/dev-login-toggle/<role>')
def dev_login_toggle(role):
    """Developer helper shortcut to toggle between roles without full typing."""
    if role == 'admin':
        session['user_id'] = 1
        session['username'] = 'admin'
        session['role'] = 'admin'
        flash("Developer Mode: Logged in as Admin", "success")
    elif role == 'customer':
        session['user_id'] = 2
        session['username'] = 'john_doe'
        session['role'] = 'customer'
        flash("Developer Mode: Logged in as Customer (john_doe)", "success")
    else:
        session.clear()
        flash("Developer Mode: Logged out", "info")
        
    return redirect(request.referrer or url_for('index'))


# ---- Admin Category CRUD Routes ----

@app.route('/admin/categories')
@admin_required
def admin_categories():
    """List all categories for management."""
    categories = db_query("SELECT * FROM categories ORDER BY id DESC")
    return render_template('admin/categories.html', categories=categories)


@app.route('/admin/categories/add', methods=['POST'])
@admin_required
def admin_category_add():
    """Add a new category."""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    icon = request.form.get('icon', '📦').strip()
    
    if not name:
        flash("Category name is required.", "error")
        return redirect(url_for('admin_categories'))
        
    # Check duplicate
    exists = db_query("SELECT id FROM categories WHERE name = %s", (name,), fetch='one')
    if exists:
        flash("Category name already exists.", "error")
        return redirect(url_for('admin_categories'))
        
    db_query(
        "INSERT INTO categories (name, description, icon) VALUES (%s, %s, %s)",
        (name, description, icon),
        commit=True
    )
    flash(f"Category '{name}' added successfully.", "success")
    return redirect(url_for('admin_categories'))


@app.route('/admin/categories/edit/<int:id>', methods=['POST'])
@admin_required
def admin_category_edit(id):
    """Edit an existing category."""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    icon = request.form.get('icon', '📦').strip()
    
    if not name:
        flash("Category name is required.", "error")
        return redirect(url_for('admin_categories'))
        
    db_query(
        "UPDATE categories SET name = %s, description = %s, icon = %s WHERE id = %s",
        (name, description, icon, id),
        commit=True
    )
    flash("Category updated successfully.", "success")
    return redirect(url_for('admin_categories'))


@app.route('/admin/categories/delete/<int:id>', methods=['POST', 'GET'])
@admin_required
def admin_category_delete(id):
    """Delete a category."""
    category = db_query("SELECT name FROM categories WHERE id = %s", (id,), fetch='one')
    if category:
        db_query("DELETE FROM categories WHERE id = %s", (id,), commit=True)
        flash(f"Category '{category['name']}' deleted.", "success")
    else:
        flash("Category not found.", "error")
    return redirect(url_for('admin_categories'))


# ---- Admin Product CRUD Routes ----

@app.route('/admin/products')
@admin_required
def admin_products():
    """List all products for management."""
    products = db_query("""
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id 
        ORDER BY p.id DESC
    """)
    categories = db_query("SELECT id, name FROM categories ORDER BY name")
    return render_template('admin/products.html', products=products, categories=categories)


@app.route('/admin/products/add', methods=['POST'])
@admin_required
def admin_product_add():
    """Add a new product."""
    name = request.form.get('name', '').strip()
    category_id = request.form.get('category_id')
    price = request.form.get('price', '0.00').strip()
    quantity = request.form.get('quantity', '0').strip()
    description = request.form.get('description', '').strip()
    image_url = request.form.get('image_url', '').strip()
    
    if not name or not category_id:
        flash("Product name and category are required.", "error")
        return redirect(url_for('admin_products'))
        
    try:
        price_val = float(price)
        qty_val = int(quantity)
        if price_val < 0 or qty_val < 0:
            raise ValueError()
    except ValueError:
        flash("Price and quantity must be valid non-negative numbers.", "error")
        return redirect(url_for('admin_products'))
        
    db_query("""
        INSERT INTO products (name, category_id, price, quantity, description, image_url) 
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, category_id, price_val, qty_val, description, image_url), commit=True)
    
    flash(f"Product '{name}' added successfully.", "success")
    return redirect(url_for('admin_products'))


@app.route('/admin/products/edit/<int:id>', methods=['POST'])
@admin_required
def admin_product_edit(id):
    """Edit an existing product."""
    name = request.form.get('name', '').strip()
    category_id = request.form.get('category_id')
    price = request.form.get('price', '0.00').strip()
    quantity = request.form.get('quantity', '0').strip()
    description = request.form.get('description', '').strip()
    image_url = request.form.get('image_url', '').strip()
    
    if not name or not category_id:
        flash("Product name and category are required.", "error")
        return redirect(url_for('admin_products'))
        
    try:
        price_val = float(price)
        qty_val = int(quantity)
        if price_val < 0 or qty_val < 0:
            raise ValueError()
    except ValueError:
        flash("Price and quantity must be valid non-negative numbers.", "error")
        return redirect(url_for('admin_products'))
        
    db_query("""
        UPDATE products 
        SET name = %s, category_id = %s, price = %s, quantity = %s, description = %s, image_url = %s 
        WHERE id = %s
    """, (name, category_id, price_val, qty_val, description, image_url, id), commit=True)
    
    flash(f"Product '{name}' updated successfully.", "success")
    return redirect(url_for('admin_products'))


@app.route('/admin/products/delete/<int:id>', methods=['POST', 'GET'])
@admin_required
def admin_product_delete(id):
    """Delete a product."""
    product = db_query("SELECT name FROM products WHERE id = %s", (id,), fetch='one')
    if product:
        db_query("DELETE FROM products WHERE id = %s", (id,), commit=True)
        flash(f"Product '{product['name']}' deleted.", "success")
    else:
        flash("Product not found.", "error")
    return redirect(url_for('admin_products'))


# ---- Public Product & Category Routes ----

@app.route('/products')
def products():
    """Browse all products with optional search and category filter."""
    search_query = request.args.get('q', '').strip()
    category_id = request.args.get('category', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 12

    categories = db_query("SELECT id, name FROM categories ORDER BY name")

    if search_query and category_id:
        products_list = db_query("""
            SELECT p.*, c.name as category_name 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id
            WHERE (p.name LIKE %s OR p.description LIKE %s) AND p.category_id = %s
            ORDER BY p.id DESC
        """, (f'%{search_query}%', f'%{search_query}%', category_id))
    elif search_query:
        products_list = db_query("""
            SELECT p.*, c.name as category_name 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.name LIKE %s OR p.description LIKE %s
            ORDER BY p.id DESC
        """, (f'%{search_query}%', f'%{search_query}%'))
    elif category_id:
        products_list = db_query("""
            SELECT p.*, c.name as category_name 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.category_id = %s
            ORDER BY p.id DESC
        """, (category_id,))
    else:
        products_list = db_query("""
            SELECT p.*, c.name as category_name 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.id DESC
        """)

    total = len(products_list) if products_list else 0
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)
    start = (page - 1) * per_page
    paginated = products_list[start:start + per_page] if products_list else []

    return render_template('products.html', products=paginated, categories=categories,
                           search_query=search_query, category_id=category_id,
                           page=page, total_pages=total_pages, total=total)


@app.route('/categories')
def categories():
    """Browse all categories."""
    cats = db_query("""
        SELECT c.*, COUNT(p.id) as product_count 
        FROM categories c LEFT JOIN products p ON c.id = p.category_id
        GROUP BY c.id ORDER BY c.name
    """)
    return render_template('categories_public.html', categories=cats)


@app.route('/product/<int:id>')
def product_detail(id):
    """View a single product's details."""
    product = db_query("""
        SELECT p.*, c.name as category_name 
        FROM products p LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = %s
    """, (id,), fetch='one')
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for('products'))

    related = db_query("""
        SELECT p.*, c.name as category_name 
        FROM products p LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.category_id = %s AND p.id != %s LIMIT 4
    """, (product['category_id'], id))

    return render_template('product_detail.html', product=product, related=related)


# ---- Shopping Cart Routes ----

@app.route('/cart')
@login_required
def cart():
    """View the user's shopping cart."""
    user_id = session['user_id']
    cart_items = db_query("""
        SELECT c.id, c.quantity, c.product_id,
               p.name, p.price, p.quantity as stock, p.image_url
        FROM cart c JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s ORDER BY c.added_at DESC
    """, (user_id,))

    subtotal = sum(item['price'] * item['quantity'] for item in cart_items) if cart_items else 0
    return render_template('cart.html', cart_items=cart_items, subtotal=subtotal)


@app.route('/cart/add/<int:product_id>', methods=['POST', 'GET'])
@login_required
def cart_add(product_id):
    """Add a product to the cart or increment quantity."""
    user_id = session['user_id']
    qty = request.form.get('quantity', 1, type=int) if request.method == 'POST' else 1

    existing = db_query(
        "SELECT id, quantity FROM cart WHERE user_id = %s AND product_id = %s",
        (user_id, product_id), fetch='one'
    )
    if existing:
        db_query("UPDATE cart SET quantity = quantity + %s WHERE id = %s",
                 (qty, existing['id']), commit=True)
    else:
        db_query("INSERT INTO cart (user_id, product_id, quantity) VALUES (%s, %s, %s)",
                 (user_id, product_id, qty), commit=True)

    flash("Product added to cart.", "success")
    return redirect(request.referrer or url_for('products'))


@app.route('/cart/update/<int:cart_id>', methods=['POST'])
@login_required
def cart_update(cart_id):
    """Update quantity of a cart item."""
    qty = request.form.get('quantity', 1, type=int)
    if qty <= 0:
        db_query("DELETE FROM cart WHERE id = %s AND user_id = %s",
                 (cart_id, session['user_id']), commit=True)
        flash("Item removed from cart.", "info")
    else:
        db_query("UPDATE cart SET quantity = %s WHERE id = %s AND user_id = %s",
                 (qty, cart_id, session['user_id']), commit=True)
        flash("Cart updated.", "success")
    return redirect(url_for('cart'))


@app.route('/cart/remove/<int:cart_id>', methods=['POST', 'GET'])
@login_required
def cart_remove(cart_id):
    """Remove an item from the cart."""
    db_query("DELETE FROM cart WHERE id = %s AND user_id = %s",
             (cart_id, session['user_id']), commit=True)
    flash("Item removed from cart.", "success")
    return redirect(url_for('cart'))


# ---- Order Routes ----

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    """Place an order from the current cart contents."""
    user_id = session['user_id']
    cart_items = db_query("""
        SELECT c.id, c.quantity, p.price, p.quantity as stock, p.name
        FROM cart c JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    """, (user_id,))

    if not cart_items:
        flash("Your cart is empty.", "error")
        return redirect(url_for('cart'))

    total = sum(item['price'] * item['quantity'] for item in cart_items)

    # Check stock availability
    for item in cart_items:
        if item['quantity'] > item['stock']:
            flash(f"Insufficient stock for {item['name']}.", "error")
            return redirect(url_for('cart'))

    # Create order
    db_query("INSERT INTO orders (user_id, total_amount, status) VALUES (%s, %s, 'pending')",
             (user_id, total), commit=True)

    # Reduce product stock
    for item in cart_items:
        db_query("UPDATE products SET quantity = quantity - %s WHERE id = %s",
                 (item['quantity'], item['id']), commit=True)

    # Clear the cart
    db_query("DELETE FROM cart WHERE user_id = %s", (user_id,), commit=True)

    flash("Order placed successfully!", "success")
    return redirect(url_for('orders'))


@app.route('/orders')
@login_required
def orders():
    """View the user's order history."""
    user_id = session['user_id']
    if session.get('role') == 'admin':
        user_orders = db_query("""
            SELECT o.*, u.username 
            FROM orders o JOIN users u ON o.user_id = u.id
            ORDER BY o.order_date DESC
        """)
    else:
        user_orders = db_query("""
            SELECT * FROM orders WHERE user_id = %s ORDER BY order_date DESC
        """, (user_id,))
    return render_template('orders.html', orders=user_orders)


@app.route('/orders/cancel/<int:id>', methods=['POST', 'GET'])
@login_required
def order_cancel(id):
    """Cancel a pending order."""
    order = db_query("SELECT * FROM orders WHERE id = %s AND user_id = %s",
                     (id, session['user_id']), fetch='one')
    if order and order['status'] == 'pending':
        db_query("UPDATE orders SET status = 'cancelled' WHERE id = %s", (id,), commit=True)
        flash("Order cancelled.", "success")
    else:
        flash("Cannot cancel this order.", "error")
    return redirect(url_for('orders'))


# ---- Admin Dashboard & Order Management ----

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with statistics and analytics."""
    stats = {}

    p_cnt = db_query("SELECT COUNT(*) as count FROM products", fetch='one')
    stats['products'] = p_cnt['count'] if p_cnt else 0

    c_cnt = db_query("SELECT COUNT(*) as count FROM categories", fetch='one')
    stats['categories'] = c_cnt['count'] if c_cnt else 0

    o_cnt = db_query("SELECT COUNT(*) as count FROM orders", fetch='one')
    stats['orders'] = o_cnt['count'] if o_cnt else 0

    u_cnt = db_query("SELECT COUNT(*) as count FROM users", fetch='one')
    stats['users'] = u_cnt['count'] if u_cnt else 0

    rev = db_query("SELECT SUM(total_amount) as total FROM orders WHERE status != 'cancelled'", fetch='one')
    stats['revenue'] = float(rev['total']) if rev and rev['total'] else 0.0

    pending = db_query("SELECT COUNT(*) as count FROM orders WHERE status = 'pending'", fetch='one')
    stats['pending_orders'] = pending['count'] if pending else 0

    low_stock = db_query("SELECT COUNT(*) as count FROM products WHERE quantity < 20", fetch='one')
    stats['low_stock'] = low_stock['count'] if low_stock else 0

    recent_orders = db_query("""
        SELECT o.*, u.username 
        FROM orders o JOIN users u ON o.user_id = u.id
        ORDER BY o.order_date DESC LIMIT 10
    """)

    low_stock_products = db_query("""
        SELECT p.*, c.name as category_name 
        FROM products p LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.quantity < 20 ORDER BY p.quantity ASC LIMIT 10
    """)

    return render_template('admin/dashboard.html', stats=stats,
                           recent_orders=recent_orders,
                           low_stock_products=low_stock_products)


@app.route('/admin/orders')
@admin_required
def admin_orders():
    """Admin view of all orders."""
    status_filter = request.args.get('status', '')
    if status_filter:
        all_orders = db_query("""
            SELECT o.*, u.username 
            FROM orders o JOIN users u ON o.user_id = u.id
            WHERE o.status = %s
            ORDER BY o.order_date DESC
        """, (status_filter,))
    else:
        all_orders = db_query("""
            SELECT o.*, u.username 
            FROM orders o JOIN users u ON o.user_id = u.id
            ORDER BY o.order_date DESC
        """)
    return render_template('admin/orders.html', orders=all_orders, status_filter=status_filter)


@app.route('/admin/orders/update/<int:id>', methods=['POST'])
@admin_required
def admin_order_update(id):
    """Update order status."""
    new_status = request.form.get('status', '').strip()
    valid = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
    if new_status not in valid:
        flash("Invalid order status.", "error")
        return redirect(url_for('admin_orders'))

    db_query("UPDATE orders SET status = %s WHERE id = %s", (new_status, id), commit=True)
    flash(f"Order #{id} status updated to '{new_status}'.", "success")
    return redirect(url_for('admin_orders'))


# ============================================
# Application Entry Point
# ============================================

if __name__ == '__main__':
    check_db_type()
    initialize_database()
    create_tables()
    insert_sample_data()
    app.run(debug=True, port=5000)

