# D2: Audit of the AI draft

## The draft (run on the raw tables)

```sql
WITH wk AS (
    SELECT s.category, c.week_no, SUM(d.units_sold) AS units
    FROM raw_daily_sales d
    INNER JOIN sku_master s ON d.sku_id = s.sku_id
    INNER JOIN calendar c ON d.sale_date = c.date
    GROUP BY s.category, c.week_no
),
base AS (
    SELECT category, AVG(units) AS base_units FROM wk
    WHERE week_no BETWEEN 83 AND 94 GROUP BY category
)
SELECT w.category, w.units AS diwali_week_units, ROUND(b.base_units,0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 95 ORDER BY w.category
```

## Defects

| # | Defect | Proof query | Result | Fix |
|---|---|---|---|---|
| 1 | Duplicate rows counted | P1 | 50 extra rows | Use the cleaned data |
| 2 | Messy sku_id values drop out of the join | P2 | 2,149 rows unmatched | Strip and uppercase sku_id |
| 3 | Entry errors included | P3 | 12 rows, 55,364 units | Blank values above 1,000 |
| 4 | Wrong Diwali week | P4 | Week 95 is the Diwali run-up; Diwali is week 96 | Use week 96 and the 12 weeks 84 to 95 |
| 5 | Festive weeks in the baseline | P4 | Weeks 86, 88, 92 and 93 fall in 83 to 94 | Keep is_festive_week = 0 only |
| 6 | Blank sales treated as zero by SUM | P5 | 23 blank values in weeks 83 to 95 | Use weekly_units (R1) |

## Proof queries

P1
```sql
SELECT SUM(n - 1) AS extra_rows FROM (
    SELECT COUNT(*) AS n FROM raw_daily_sales
    GROUP BY sale_date, sku_id, units_sold, selling_price HAVING COUNT(*) > 1);
```

P2
```sql
SELECT COUNT(*) AS unmatched FROM raw_daily_sales
WHERE sku_id NOT IN (SELECT sku_id FROM sku_master);
```

P3
```sql
SELECT COUNT(*) AS error_rows, SUM(units_sold) AS units
FROM raw_daily_sales WHERE units_sold > 1000;
```

P4
```sql
SELECT DISTINCT week_no, week_start, festival_label FROM calendar
WHERE week_no BETWEEN 83 AND 96 AND is_festive_week = 1;
```

P5
```sql
SELECT COUNT(*) AS blanks FROM clean_daily_sales d
INNER JOIN calendar c ON d.sale_date = c.date
WHERE d.units_sold IS NULL AND c.week_no BETWEEN 83 AND 95;
```

## Corrected query (on weekly_demand)

```sql
WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units FROM wk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category, ROUND(w.units,0) AS diwali_week_units, ROUND(b.base_units,0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 96 ORDER BY w.category
```

## Before and after: Diwali 2024 uplift

| Category | Draft | Corrected |
|---|---|---|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The corrected values are higher mainly because the draft measured the run-up week instead of Diwali week, and its baseline was inflated by festive weeks. Cleaning the data and handling blank values also changed the totals.