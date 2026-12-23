USE ShopSphere_Ecommerce_DB;

CREATE OR REPLACE VIEW vw_reconciliation_report AS

-- R01: Orders without payment records
SELECT
    'R01' AS rule_code,
    'Missing Payment' AS issue_type,
    v.order_id,
    v.order_id AS reference_id,
    v.order_amount AS expected_amount,
    NULL AS actual_amount,
    NULL AS difference_amount
FROM vw_order_summary v
WHERE NOT EXISTS (
    SELECT 1
    FROM Payments p
    WHERE p.order_id = v.order_id
)

UNION ALL

-- R02: Payments without matching orders
SELECT
    'R02',
    'Unmatched Payment',
    p.order_reference,
    p.payment_id,
    NULL,
    p.payment_amount,
    NULL
FROM Payments p
LEFT JOIN Orders o
    ON p.order_id = o.order_id
WHERE o.order_id IS NULL

UNION ALL

-- R03: Payment amount mismatch
SELECT
    'R03',
    'Payment Amount Mismatch',
    v.order_id,
    v.order_id,
    v.order_amount,
    p.total_paid,
    v.order_amount - p.total_paid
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
WHERE v.order_amount <> p.total_paid

UNION ALL

-- R04: Cancelled orders with successful payments
SELECT
    'R04',
    'Cancelled Order with Successful Payment',
    o.order_id,
    p.payment_id,
    v.order_amount,
    p.payment_amount,
    NULL
FROM Orders o
JOIN Payments p
    ON o.order_id = p.order_id
JOIN vw_order_summary v
    ON o.order_id = v.order_id
WHERE LOWER(TRIM(o.order_status))
    IN ('cancelled', 'canceled')
AND LOWER(TRIM(p.payment_status))
    IN ('success', 'successful', 'paid', 'completed')

UNION ALL

-- R05: Successfully paid orders without delivery
SELECT
    'R05',
    'Paid Order without Delivery',
    v.order_id,
    v.order_id,
    v.order_amount,
    p.total_paid,
    NULL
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
WHERE NOT EXISTS (
    SELECT 1
    FROM Deliveries d
    WHERE d.order_id = v.order_id
)

UNION ALL

-- R06: Cancelled orders marked as delivered
SELECT
    'R06',
    'Cancelled Order Marked Delivered',
    o.order_id,
    d.delivery_id,
    NULL,
    NULL,
    NULL
FROM Orders o
JOIN Deliveries d
    ON o.order_id = d.order_id
WHERE LOWER(TRIM(o.order_status))
    IN ('cancelled', 'canceled')
AND LOWER(TRIM(d.delivery_status)) = 'delivered';


-- Detailed reconciliation report

SELECT *
FROM vw_reconciliation_report;


-- Reconciliation summary

SELECT
    rule_code,
    issue_type,
    COUNT(*) AS total_issues
FROM vw_reconciliation_report
GROUP BY rule_code, issue_type
ORDER BY rule_code;