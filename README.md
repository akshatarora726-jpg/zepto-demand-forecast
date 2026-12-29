## Run order
## Run order

Needs Python 3 with pandas and NumPy. On Windows, use py instead of python.

```
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python run_sql.py sql/02_rank_forecast.sql
python backtest.py
python run_sql.py sql/03_cold_start.sql
```

## A3: Data-quality log

| A1 rule | Rows affected | Check that proves the fix |
|---|---|---|
| 1. Drop exact duplicates | 50 removed | Rows 30,374 to 30,324 |
| 2. Clean sku_id | IDs standardised | Distinct IDs 96 to 33 |
| 3. Price to price_inr | 30,324 converted | Whole-number conversion runs without error |
| 4. Blank values above 1,000 | 12 blanked | Script reports 12 |
| 5. Keep blanks blank | 254 blank, none filled | Blank count is 254 |

### Blank units_sold
- Do I need this column? Yes, weekly demand is calculated from it.
- What does a blank mean? Sales were not recorded, or the value was rejected as an entry error. It does not mean zero.
- Would filling it invent information? Yes, so R1 averages only the recorded days.
## B2: Forecast (origin week 144)

| Week | Starts | Units | Value (INR) |
|---|---|---|---|
| 145 | 2025-10-06 | 17,604 | 6,908,891 |
| 146 | 2025-10-13 | 23,751 | 9,592,995 |
| 147 (Diwali) | 2025-10-20 | 29,852 | 12,222,899 |
| 148 | 2025-10-27 | 16,501 | 6,245,979 |
| Total | | 87,707 | 34,970,763 |

Cold-start SKUs left out: SKU031 Dark Chocolate Gift Box, SKU032 Sugar-Free Mithai Box, SKU033 Eco Clay Diya Set.

## B3: Top 3 SKUs per category

```
category  rank_in_category sku_id             sku_name  value_inr  share_pct
    Beverages                 1 SKU025   Rose Sharbat 750ml  1009205.0       30.5
    Beverages                 2 SKU024  Coconut Water 200ml   860389.0       26.0
    Beverages                 3 SKU022   Filter Coffee 250g   760681.0       23.0
Diyas & Decor                 1 SKU012   Rangoli Colour Set  1070670.0       37.1
Diyas & Decor                 2 SKU011 Clay Diya Pack of 12   878183.0       30.4
Diyas & Decor                 3 SKU015  Torana Door Hanging   363876.0       12.6
   Dry Fruits                 1 SKU006         Almonds 500g  1938768.0       24.5
   Dry Fruits                 2 SKU007         Cashews 500g  1894293.0       23.9
   Dry Fruits                 3 SKU008         Raisins 500g  1609152.0       20.3
       Snacks                 1 SKU016     Namkeen Mix 400g  1119986.0       36.6
       Snacks                 2 SKU020  Masala Peanuts 200g   591581.0       19.4
       Snacks                 3 SKU018          Chakli 250g   475725.0       15.6
      Staples                 1 SKU029            Sugar 1kg  3449487.0       28.4
      Staples                 2 SKU026     Sunflower Oil 1L  2982038.0       24.6
      Staples                 3 SKU030           Ghee 500ml  2794611.0       23.0
       Sweets                 1 SKU005     Rasgulla Tin 1kg  1582579.0       27.9
       Sweets                 2 SKU004 Motichoor Ladoo 500g  1273620.0       22.5
       Sweets                 3 SKU002      Soan Papdi 500g  1254076.0       22.1
```
## C2: Accuracy (MAPE, lower is better)

| Group | Model | No uplift |
|---|---|---|
| Overall | 8.81% | 16.22% |
| Festive weeks | 10.39% | 28.17% |
| Non-festive weeks | 7.69% | 7.69% |
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

- Overall: the model's error is a little over half that of the no-uplift forecast.
- Festive vs non-festive: the gain comes entirely from festive weeks; non-festive forecasts are identical.
- By category: Sweets gain the most from uplift and Staples the least.

## C3: Accuracy band

- mu = 0.0192, s = 0.1115
- Within 1 s: 66.9% (empirical rule 68%)
- Within 2 s: 96.9% (empirical rule 95%)
- Backtest actuals inside the band: 96.7%
- Band: forecast x 0.8007 to forecast x 1.2377
- Verdict: the band covered the backtest well, but actual sales can be about 20% below or 24% above forecast.

## E3: Cold-start SKUs

| SKU | n | Baseline ± interval (units) | Navratri ape, weeks 143 / 144 |
|---|---|---|---|
| SKU031 | 2 | 530.7 to 695.3 (mean 613.0) | 13.7% / 6.5% |
| SKU032 | 2 | 388.9 to 622.1 (mean 505.5) | 21.6% / 20.3% |
| SKU033 | 2 | 244.7 to 364.3 (mean 304.5) | 17.5% / 8.8% |

### How far to trust these forecasts

Trust these three forecasts far less than the 30 main ones. Each rests on n = 2 weeks, against at least 4. Navratri errors were 6.5% to 21.6%, and that check is not independent, as the multipliers include those weeks for the 30 main SKUs. With n = 2, a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic. Treat orders as provisional and review weekly.
## Model card

**What is forecast:** weekly units and INR value for 30 SKUs in one Mumbai dark-store cluster, weeks 145 to 148 (6 October to 2 November 2025).

**Data:** synthetic daily sales, 2 January 2023 to 5 October 2025.

**Method**
1. Clean daily sales and build weekly demand (7 x average of recorded days).
2. Baseline: mean of non-festive weeks in the previous 12 (at least 4).
3. Ratio: festive-week units divided by baseline.
4. Multiplier: mean ratio per category and festival, using past weeks only.
5. Forecast: baseline x multiplier (x 1 if not festive).

**Accuracy (360 backtest rows)**
- MAPE: 8.81% (no uplift: 16.22%).
- Festive weeks: 10.39% (no uplift: 28.17%). Non-festive: 7.69%.
- By category: 7.92% (Sweets) to 10.10% (Dry Fruits).
- Band: forecast x 0.8007 to x 1.2377, holding 96.7% of actuals.

**Drift risks**

| Risk | Metric to watch | Re-fit trigger |
|---|---|---|
| Demand pattern changes | Average ape, latest 4 weeks | Above 13.2% (1.5 x 8.81%) |
| Festive response changes | Ape in a festive week | Above 15.6% (1.5 x 10.39%) |
| Demand level shifts | Actuals outside band, latest 4 weeks | More than 10% of SKU-weeks |

**Limitations**
- The data is synthetic, not Zepto's.
- Each festival has only two or three past occurrences.
- There is no stock, promotion, price-change or shelf-life data.
- SKU031 to SKU033 have too little history for this method.

## A1: Script output
```
A1 rule 1: rows 30374 -> 30324, distinct sku_id 96 -> 96
A1 rule 2: rows 30324 -> 30324, distinct sku_id 96 -> 33
A1 rule 3: rows 30324 -> 30324, distinct sku_id 33 -> 33
A1 rule 4: rows 30324 -> 30324, distinct sku_id 33 -> 33
A1 rule 4: values blanked = 12
A1 rule 5: rows 30324 -> 30324, distinct sku_id 33 -> 33
A1 rule 5: blank units_sold in total = 254
```
## B2 and E3 Script output:
```
B2 cluster totals per forecast week (units, INR)
                    forecast_units   value_inr
week_no week_start                            
145     2025-10-06         17604.0   6908891.0
146     2025-10-13         23751.0   9592995.0
147     2025-10-20         29852.0  12222899.0
148     2025-10-27         16501.0   6245979.0
B2 4-week total: 87,707 units, INR 34,970,763
B2 cold-start SKUs left out: SKU031 Dark Chocolate Gift Box, SKU032 Sugar-Free Mithai Box, SKU033 Eco Clay Diya Set
B2 rows saved: 120
E3b rows saved: 12, units 8,748, INR 4,043,766
E3c SKU031 week 143: predicted 765, actual 886, ape 13.7%
E3c SKU031 week 144: predicted 765, actual 718, ape 6.5%
E3d SKU031: n = 2, baseline 613.0, interval 530.7 to 695.3
E3c SKU032 week 143: predicted 631, actual 804, ape 21.6%
E3c SKU032 week 144: predicted 631, actual 791, ape 20.3%
E3d SKU032: n = 2, baseline 505.5, interval 388.9 to 622.1
E3c SKU033 week 143: predicted 337, actual 409, ape 17.5%
E3c SKU033 week 144: predicted 337, actual 370, ape 8.8%
E3d SKU033: n = 2, baseline 304.5, interval 244.7 to 364.3
```