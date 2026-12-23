USE shopsphere_ecommerce_db;

SELECT
    COUNT(*) AS total_orders,
    SUM(order_amount) AS total_order_value,
    SUM(CASE
        WHEN source_system = 'Website' THEN 1
        ELSE 0
    END) AS website_orders,
    SUM(CASE
        WHEN source_system = 'Mobile' THEN 1
        ELSE 0
    END) AS mobile_orders,
    (
        SELECT SUM(payment_amount)
        FROM payments
        WHERE payment_status = 'Success'
    ) AS successful_payment_receipts
FROM vw_order_summary;

SELECT
    source_system,
    COUNT(*) AS total_orders,
    SUM(order_amount) AS total_order_value
FROM vw_order_summary
GROUP BY source_system;

SELECT
    p.product_name,
    SUM(oi.quantity) AS units_sold
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status NOT IN ('Cancelled', 'Returned')
GROUP BY p.product_id, p.product_name
ORDER BY units_sold DESC
LIMIT 5;

SELECT
    c.customer_id,
    c.customer_name,
    SUM(v.order_amount) AS total_order_value
FROM vw_order_summary v
JOIN customers c ON v.customer_id = c.customer_id
WHERE v.order_status NOT IN ('Cancelled', 'Returned')
GROUP BY c.customer_id, c.customer_name
ORDER BY total_order_value DESC
LIMIT 5;