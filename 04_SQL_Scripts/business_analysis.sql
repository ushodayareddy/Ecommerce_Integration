USE ShopSphere_Ecommerce_DB;

CREATE OR REPLACE VIEW vw_order_summary AS
SELECT
    o.order_id,
    o.customer_id,
    o.order_date,
    o.order_status,
    o.source_system,
    COALESCE(SUM(oi.quantity), 0) AS total_quantity,
    COALESCE(
        SUM(oi.quantity * oi.unit_price), 0
    ) AS order_amount
FROM Orders o
LEFT JOIN Order_Items oi
    ON o.order_id = oi.order_id
GROUP BY
    o.order_id,
    o.customer_id,
    o.order_date,
    o.order_status,
    o.source_system;

SELECT * FROM vw_order_summary;

-- Q25: Total orders by source system

SELECT
    source_system,
    COUNT(*) AS total_orders
FROM Orders
GROUP BY source_system;


-- Q26(a): Sales by product category

SELECT
    p.category,
    SUM(oi.quantity) AS units_sold,
    SUM(oi.quantity * oi.unit_price) AS total_sales
FROM Order_Items oi
JOIN Products p ON oi.product_id = p.product_id
JOIN Orders o ON oi.order_id = o.order_id
WHERE LOWER(o.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY p.category
ORDER BY total_sales DESC;


-- Q26(b): Top 10 selling products

SELECT
    p.product_id,
    p.product_name,
    SUM(oi.quantity) AS units_sold,
    SUM(oi.quantity * oi.unit_price) AS total_sales
FROM Order_Items oi
JOIN Products p ON oi.product_id = p.product_id
JOIN Orders o ON oi.order_id = o.order_id
WHERE LOWER(o.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY p.product_id, p.product_name
ORDER BY units_sold DESC
LIMIT 10;


-- Q27: Top 10 customers by purchase value

SELECT
    c.customer_id,
    c.customer_name,
    COUNT(*) AS total_orders,
    SUM(v.order_amount) AS purchase_value
FROM Customers c
JOIN vw_order_summary v
    ON c.customer_id = v.customer_id
WHERE LOWER(v.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY c.customer_id, c.customer_name
ORDER BY purchase_value DESC
LIMIT 10;


-- Q28(a): Daily sales value

SELECT
    order_date,
    SUM(order_amount) AS daily_sales
FROM vw_order_summary
WHERE LOWER(order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY order_date
ORDER BY order_date;


-- Q28(b): Monthly sales value

SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS sales_month,
    SUM(order_amount) AS monthly_sales
FROM vw_order_summary
WHERE LOWER(order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY sales_month;

-- Q29(a): Payment method summary

SELECT
    payment_method,
    COUNT(*) AS total_payments,
    SUM(payment_amount) AS total_amount
FROM Payments
GROUP BY payment_method;


-- Q29(b): Failed payment report

SELECT *
FROM Payments
WHERE LOWER(payment_status) = 'failed';


-- Q30(a): Cancelled orders

SELECT *
FROM Orders
WHERE LOWER(order_status)
    IN ('cancelled', 'canceled');


-- Q30(b): Orders pending delivery

SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    d.delivery_status
FROM Orders o
LEFT JOIN Deliveries d
    ON o.order_id = d.order_id
WHERE LOWER(o.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
AND NOT EXISTS (
    SELECT 1
    FROM Deliveries d2
    WHERE d2.order_id = o.order_id
    AND LOWER(d2.delivery_status)
        IN ('delivered', 'returned')
);


-- Q31: Delivered versus returned orders

SELECT
    LOWER(delivery_status) AS delivery_status,
    COUNT(DISTINCT order_id) AS total_orders
FROM Deliveries
WHERE LOWER(delivery_status)
    IN ('delivered', 'returned')
GROUP BY LOWER(delivery_status);


-- Q32: City-wise customer and sales summary

SELECT
    c.city,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(v.order_id) AS total_orders,
    COALESCE(SUM(v.order_amount), 0) AS total_sales
FROM Customers c
LEFT JOIN vw_order_summary v
    ON c.customer_id = v.customer_id
    AND LOWER(v.order_status)
        NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY c.city
ORDER BY total_sales DESC;


-- Q33: Low-stock, high-selling products

SELECT
    p.product_id,
    p.product_name,
    p.stock_quantity,
    SUM(oi.quantity) AS units_sold
FROM Products p
JOIN Order_Items oi
    ON p.product_id = oi.product_id
JOIN Orders o
    ON oi.order_id = o.order_id
WHERE p.stock_quantity < 10
AND LOWER(o.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY
    p.product_id,
    p.product_name,
    p.stock_quantity
HAVING SUM(oi.quantity) >= 20
ORDER BY units_sold DESC;


-- Q34: Repeat customers

SELECT
    c.customer_id,
    c.customer_name,
    COUNT(*) AS total_orders,
    SUM(v.order_amount) AS total_purchase_value
FROM Customers c
JOIN vw_order_summary v
    ON c.customer_id = v.customer_id
WHERE LOWER(v.order_status)
    NOT IN ('cancelled', 'canceled', 'returned')
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(*) > 1
ORDER BY total_orders DESC;


-- Q35: Payment amount mismatch

SELECT
    v.order_id,
    v.order_amount,
    p.total_paid,
    v.order_amount - p.total_paid AS difference_amount
FROM vw_order_summary v
JOIN (
    SELECT
        order_id,
        SUM(payment_amount) AS total_paid
    FROM Payments
    WHERE LOWER(TRIM(payment_status))
        IN ('success', 'successful', 'paid', 'completed')
    GROUP BY order_id
) p ON v.order_id = p.order_id
WHERE v.order_amount <> p.total_paid;