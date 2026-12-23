USE ShopSphere_Ecommerce_DB;

CREATE INDEX idx_order_date
ON Orders(order_date);

CREATE INDEX idx_order_status
ON Orders(order_status);

CREATE INDEX idx_product_category
ON Products(category);

CREATE INDEX idx_customer_city
ON Customers(city);

CREATE INDEX idx_payment_status
ON Payments(payment_status);

CREATE INDEX idx_delivery_status
ON Deliveries(delivery_status);

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = DATABASE()
AND REFERENCED_TABLE_NAME IS NOT NULL;