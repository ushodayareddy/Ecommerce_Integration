USE ShopSphere_Ecommerce_DB;

-- 1. Customers
CREATE TABLE IF NOT EXISTS Customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150),
    mobile_number VARCHAR(20),
    city VARCHAR(100),
    registration_date DATE
);

-- 2. Products
CREATE TABLE IF NOT EXISTS Products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(100),
    brand VARCHAR(100),
    unit_price DECIMAL(12,2) NOT NULL,
    stock_quantity INT NOT NULL,
    CHECK (unit_price >= 0),
    CHECK (stock_quantity >= 0)
);

-- 3. Orders
CREATE TABLE IF NOT EXISTS Orders (
    order_id VARCHAR(70) PRIMARY KEY,
    source_order_id VARCHAR(50) NOT NULL,
    customer_id VARCHAR(50) NOT NULL,
    order_date DATE NOT NULL,
    order_status VARCHAR(30) NOT NULL,
    source_system VARCHAR(30) NOT NULL,
    UNIQUE (source_system, source_order_id),
    FOREIGN KEY (customer_id)
        REFERENCES Customers(customer_id)
);

-- 4. Order Items
CREATE TABLE IF NOT EXISTS Order_Items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(70) NOT NULL,
    line_number INT NOT NULL DEFAULT 1,
    product_id VARCHAR(50) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    UNIQUE (order_id, line_number),
    FOREIGN KEY (order_id)
        REFERENCES Orders(order_id),
    FOREIGN KEY (product_id)
        REFERENCES Products(product_id),
    CHECK (quantity > 0),
    CHECK (unit_price >= 0)
);

-- 5. Payments
CREATE TABLE IF NOT EXISTS Payments (
    payment_id VARCHAR(50) PRIMARY KEY,
    order_id VARCHAR(70),
    order_reference VARCHAR(70) NOT NULL,
    payment_date DATE,
    payment_method VARCHAR(50),
    payment_amount DECIMAL(12,2) NOT NULL,
    payment_status VARCHAR(30) NOT NULL,
    FOREIGN KEY (order_id)
        REFERENCES Orders(order_id)
);

-- 6. Deliveries
CREATE TABLE IF NOT EXISTS Deliveries (
    delivery_id VARCHAR(50) PRIMARY KEY,
    order_id VARCHAR(70),
    order_reference VARCHAR(70) NOT NULL,
    courier_partner VARCHAR(100),
    dispatch_date DATE,
    delivery_date DATE,
    delivery_status VARCHAR(30),
    FOREIGN KEY (order_id)
        REFERENCES Orders(order_id)
);

SHOW TABLES;