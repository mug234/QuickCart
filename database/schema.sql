-- ============================================
-- Quick Cart - Complete Database Schema
-- Grocery Management & Delivery System
-- ============================================

CREATE DATABASE IF NOT EXISTS quickcart
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE quickcart;


-- ============================================
-- TABLE 1: users
-- Stores registered user accounts
-- ============================================

CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(100) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    role        ENUM('admin', 'customer') DEFAULT 'customer',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- ============================================
-- TABLE 2: categories
-- Product categories for grouping items
-- ============================================

CREATE TABLE IF NOT EXISTS categories (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    icon        VARCHAR(10),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;


-- ============================================
-- TABLE 3: products
-- Grocery products linked to a category
-- ============================================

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
) ENGINE=InnoDB;


-- ============================================
-- TABLE 4: cart
-- Shopping cart items per user
-- ============================================

CREATE TABLE IF NOT EXISTS cart (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    product_id  INT NOT NULL,
    quantity    INT NOT NULL DEFAULT 1,
    added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) ENGINE=InnoDB;


-- ============================================
-- TABLE 5: orders
-- Customer orders with status tracking
-- ============================================

CREATE TABLE IF NOT EXISTS orders (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    status       ENUM('pending', 'processing', 'shipped', 'delivered', 'cancelled')
                 DEFAULT 'pending',
    order_date   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;


-- ============================================
-- SAMPLE DATA
-- ============================================

-- Users (3 records)
INSERT INTO users (username, email, password, role) VALUES
    ('admin',      'admin@quickcart.com', 'admin123',    'admin'),
    ('john_doe',   'john@example.com',    'password123', 'customer'),
    ('jane_smith', 'jane@example.com',    'password123', 'customer');

-- Categories (8 records)
INSERT INTO categories (name, description, icon) VALUES
    ('Fruits & Vegetables', 'Fresh farm produce and organic vegetables',  '🥬'),
    ('Dairy & Eggs',        'Milk, cheese, butter, and fresh eggs',       '🥛'),
    ('Bakery',              'Freshly baked bread, cakes, and pastries',   '🍞'),
    ('Beverages',           'Juices, soft drinks, tea, and coffee',       '🥤'),
    ('Snacks',              'Chips, nuts, cookies, and treats',           '🍿'),
    ('Meat & Seafood',      'Fresh meat, chicken, and seafood',           '🥩'),
    ('Frozen Foods',        'Frozen vegetables, ice cream, and meals',    '🧊'),
    ('Household',           'Cleaning supplies and household essentials', '🧹');

-- Products (16 records)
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
    ('Dish Soap (500ml)',             8,  2.99, 110, 'Antibacterial lemon-scented dish soap');

-- Cart items (3 records)
INSERT INTO cart (user_id, product_id, quantity) VALUES
    (2, 1, 2),
    (2, 7, 1),
    (3, 4, 3);

-- Orders (4 records)
INSERT INTO orders (user_id, total_amount, status) VALUES
    (2, 25.47, 'delivered'),
    (3, 18.76, 'processing'),
    (2, 42.95, 'pending'),
    (3, 15.28, 'shipped');
