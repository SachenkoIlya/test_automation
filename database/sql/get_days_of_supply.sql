WITH count_orders_daily AS (
    SELECT
        o.supplier_article,
        DATE(o.date) AS order_date,
        COUNT(*) AS count_orders
    FROM orders o
    WHERE o.is_cancel = false
        AND o.date BETWEEN :start_date AND :end_date
    GROUP BY o.supplier_article, DATE(o.date)
  
),
average_daily_orders AS (
    SELECT 
        co.supplier_article,
        SUM(co.count_orders) AS orders_total,
        ROUND(SUM(co.count_orders) / 7.0, 2) AS avg_daily_orders
    FROM count_orders_daily co
   
    GROUP BY co.supplier_article
),
avg_stocks AS (
    SELECT
        s.quantity,
        s.supplier_article,
        SUM(s.quantity) as total_stocks
    FROM stocks s
    GROUP BY 
        s.supplier_article,
        s.quantity
)
SELECT 
    st.quantity,
    st.supplier_article,
    ROUND((st.total_stocks / ado.avg_daily_orders), 2) AS stock_in_days
FROM avg_stocks st
LEFT JOIN average_daily_orders ado
    ON st.supplier_article = ado.supplier_article
GROUP BY st.supplier_article
ORDER BY stock_in_days;