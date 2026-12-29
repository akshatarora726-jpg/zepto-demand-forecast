"""B1 and B2: festive-uplift forecast using reference definitions R2, R4 and R5."""
import os

import pandas as pd


def load_data():
    """Return the weekly table, the SKU master and one calendar row per week."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    skus = pd.read_csv("data/sku_master.csv")
    calendar = pd.read_csv("data/calendar.csv")
    weeks = calendar[["week_no", "week_start", "festival_label"]].drop_duplicates()
    return weekly, skus, weeks.set_index("week_no")


def baseline(weekly, week):
    """R2: mean weekly_units of non-festive weeks in week-12 to week-1, per SKU.

    Only SKUs with at least 4 such weeks are returned.
    """
    window = weekly[weekly.week_no.between(week - 12, week - 1)
                    & (weekly.is_festive_week == 0)]
    stats = window.groupby("sku_id").weekly_units.agg(["mean", "count"])
    return stats.loc[stats["count"] >= 4, "mean"]


def festive_multipliers(origin):
    """R3 and R4: mean festive ratio per (category, festival_label) up to origin."""
    weekly, skus, _ = load_data()
    history = weekly[weekly.week_no <= origin]
    parts = []
    for week, rows in history[history.is_festive_week == 1].groupby("week_no"):
        base = rows.sku_id.map(baseline(history, week))
        parts.append(rows.assign(ratio=rows.weekly_units / base))
    ratios = pd.concat(parts).dropna(subset=["ratio"])
    ratios = ratios.merge(skus[["sku_id", "category"]], on="sku_id")
    return ratios.groupby(["category", "festival_label"]).ratio.mean()


def make_forecast(origin):
    """R5: forecast weeks origin+1 to origin+4 using only weeks up to origin."""
    weekly, skus, weeks = load_data()
    history = weekly[weekly.week_no <= origin]
    base = baseline(history, origin + 1)
    multipliers = festive_multipliers(origin)
    category = skus.set_index("sku_id").category
    price = history.groupby("sku_id").price_inr.last()
    rows = []
    for sku_id, base_units in base.items():
        for week in range(origin + 1, origin + 5):
            label = weeks.festival_label[week]
            multiplier = 1.0 if pd.isna(label) else multipliers[(category[sku_id], label)]
            units = base_units * multiplier
            rows.append({
                "sku_id": sku_id, "week_no": week,
                "week_start": weeks.week_start[week], "festival_label": label,
                "baseline_units": base_units, "multiplier": multiplier,
                "forecast_units": units, "price_inr": price[sku_id],
                "value_inr": units * price[sku_id],
            })
    return pd.DataFrame(rows)


def cold_start_forecast(origin=144):
    """E3b: forecast cold-start SKUs from their own non-festive weeks."""
    weekly, skus, weeks = load_data()
    history = weekly[weekly.week_no <= origin]
    multipliers = festive_multipliers(origin)
    cold = skus[~skus.sku_id.isin(baseline(history, origin + 1).index)]
    rows = []
    for sku in cold.itertuples():
        own = history[(history.sku_id == sku.sku_id)
                      & history.week_no.between(origin - 11, origin)]
        normal = own[own.is_festive_week == 0].weekly_units
        for week in range(origin + 1, origin + 5):
            label = weeks.festival_label[week]
            multiplier = 1.0 if pd.isna(label) else multipliers[(sku.category, label)]
            units = normal.mean() * multiplier
            price = own.price_inr.iloc[-1]
            rows.append({
                "sku_id": sku.sku_id, "week_no": week, "festival_label": label,
                "n_weeks": len(normal), "baseline_units": normal.mean(),
                "multiplier": multiplier, "forecast_units": units,
                "price_inr": price, "value_inr": units * price,
            })
    return pd.DataFrame(rows)


def cold_start_checks(origin=144):
    """E3c and E3d: print the Navratri check and the baseline intervals."""
    weekly, skus, _ = load_data()
    multipliers = festive_multipliers(origin)
    category = skus.set_index("sku_id").category
    for sku_id in cold_start_forecast(origin).sku_id.unique():
        own = weekly[(weekly.sku_id == sku_id)
                     & weekly.week_no.between(origin - 11, origin)]
        normal = own[own.is_festive_week == 0].weekly_units
        mean, n = normal.mean(), len(normal)
        for row in own[own.week_no.isin([143, 144])].itertuples():
            predicted = mean * multipliers[(category[sku_id], "Navratri")]
            error = abs(row.weekly_units - predicted) / row.weekly_units * 100
            print(f"E3c {sku_id} week {row.week_no}: predicted {predicted:.0f}, "
                  f"actual {row.weekly_units:.0f}, ape {error:.1f}%")
        half = 1.96 * normal.std(ddof=1) / n ** 0.5
        print(f"E3d {sku_id}: n = {n}, baseline {mean:.1f}, "
              f"interval {mean - half:.1f} to {mean + half:.1f}")


def main():
    """B2: run the forecast at origin 144, save it and print the totals."""
    forecast = make_forecast(144)
    os.makedirs("outputs", exist_ok=True)
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    totals = forecast.groupby(["week_no", "week_start"])[["forecast_units", "value_inr"]].sum()
    print("B2 cluster totals per forecast week (units, INR)")
    print(totals.round(0).to_string())
    print(f"B2 4-week total: {forecast.forecast_units.sum():,.0f} units, "
          f"INR {forecast.value_inr.sum():,.0f}")
    skus = load_data()[1]
    cold = skus[~skus.sku_id.isin(forecast.sku_id)]
    print("B2 cold-start SKUs left out:",
          ", ".join(f"{s.sku_id} {s.sku_name}" for s in cold.itertuples()))
    print("B2 rows saved:", len(forecast))

    cold_forecast = cold_start_forecast(144)
    cold_forecast.to_csv("outputs/forecast_cold_start.csv", index=False)
    print(f"E3b rows saved: {len(cold_forecast)}, "
          f"units {cold_forecast.forecast_units.sum():,.0f}, "
          f"INR {cold_forecast.value_inr.sum():,.0f}")
    cold_start_checks(144)


if __name__ == "__main__":
    main()