-- B3: top 3 SKUs per category by 4-week INR value, with share of category value
WITH sku_value AS (
    SELECT s.category, f.sku_id, s.sku_name, SUM(f.value_inr) AS value_inr
    FROM forecast_next4w AS f
    INNER JOIN sku_master AS s ON f.sku_id = s.sku_id
    GROUP BY s.category, f.sku_id, s.sku_name
),
ranked AS (
    SELECT category, sku_id, sku_name, value_inr,
           RANK() OVER (PARTITION BY category ORDER BY value_inr DESC) AS rank_in_category,
           100.0 * value_inr / SUM(value_inr) OVER (PARTITION BY category) AS share_pct
    FROM sku_value
)
SELECT category, rank_in_category, sku_id, sku_name,
       ROUND(value_inr, 0) AS value_inr, ROUND(share_pct, 1) AS share_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;