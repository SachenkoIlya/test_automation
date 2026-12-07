WITH supplier_article_agg AS (
    SELECT 
        supplier_article,
        SUM(quantity) AS total_stocks  
        FROM stocks
        GROUP BY supplier_article
),
order_agg AS (
    SELECT 
        o.supplier_article,
        COUNT(o.srid) FILTER (WHERE o.is_cancel = 0) AS non_cancelled_order,
        COUNT(o.srid) FILTER (WHERE o.is_cancel = 1) AS cancelled_order  
    FROM orders o
    WHERE o.date BETWEEN :start_date AND :end_date
    GROUP BY supplier_article
),
sales_agg AS (
    SELECT
        s.supplier_article,
        COUNT(s.sale_id) FILTER (WHERE s.sale_id LIKE 'S%') AS ransom,
        COUNT(s.sale_id) FILTER (WHERE s.sale_id LIKE 'R%') AS sale_return,
        ROUND(
            COUNT(s.sale_id) FILTER (WHERE s.sale_id LIKE 'S%') * 100.0
            / NULLIF(
                COUNT(s.sale_id) FILTER (WHERE s.sale_id LIKE 'S%')
                + COUNT(s.sale_id) FILTER (WHERE s.sale_id LIKE 'R%'),
                0
            ),
            1
        ) AS percent_ransom,
        ROUND(SUM(s.for_pay), 2) AS for_pay
    FROM sales s 
    WHERE s.date BETWEEN :start_date AND :end_date
    GROUP BY s.supplier_article
)
SELECT 
    sa_agg.supplier_article,
    sa_agg.total_stocks,
    o_agg.non_cancelled_order,
    o_agg.cancelled_order,
    s_agg.ransom,
    s_agg.sale_return,
    s_agg.percent_ransom,
    s_agg.for_pay
FROM supplier_article_agg as sa_agg
LEFT JOIN order_agg as o_agg
    ON sa_agg.supplier_article = o_agg.supplier_article
LEFT JOIN sales_agg AS s_agg
    ON sa_agg.supplier_article = s_agg.supplier_article
ORDER BY s_agg.for_pay DESC;