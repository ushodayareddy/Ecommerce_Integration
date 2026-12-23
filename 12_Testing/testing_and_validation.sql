USE shopsphere_ecommerce_db;

-- Test 1: Record counts
SELECT 'Customers' AS table_name, COUNT(*) AS total
FROM customers
UNION ALL
SELECT 'Products', COUNT(*) FROM products
UNION ALL
SELECT 'Orders', COUNT(*) FROM orders
UNION ALL
SELECT 'Order Items', COUNT(*) FROM order_items
UNION ALL
SELECT 'Payments', COUNT(*) FROM payments
UNION ALL
SELECT 'Deliveries', COUNT(*) FROM deliveries;

-- Test 2: Duplicate orders
SELECT source_system, source_order_id, COUNT(*) AS total
FROM orders
GROUP BY source_system, source_order_id
HAVING COUNT(*) > 1;

-- Test 3: Orders without valid customers
SELECT o.order_id
FROM orders o
LEFT JOIN customers c
ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

-- Test 4: Order items without valid products
SELECT oi.order_item_id
FROM order_items oi
LEFT JOIN products p
ON oi.product_id = p.product_id
WHERE p.product_id IS NULL;

-- Test 5: Orders without order items
SELECT o.order_id
FROM orders o
LEFT JOIN order_items oi
ON o.order_id = oi.order_id
WHERE oi.order_id IS NULL;