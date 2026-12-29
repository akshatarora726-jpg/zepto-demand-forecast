"""C1 to C3: backtest the forecast, report accuracy and add an accuracy band."""
import pandas as pd

from forecast import load_data, make_forecast


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(origins=(94, 113, 134)):
    """C1: forecast from each origin and attach actuals and errors."""
    weekly, skus, _ = load_data()
    results = pd.concat([make_forecast(o).assign(origin=o) for o in origins])
    results = results.merge(
        weekly[["sku_id", "week_no", "is_festive_week", "weekly_units"]],
        on=["sku_id", "week_no"]).rename(columns={"weekly_units": "actual_units"})
    results = results.merge(skus[["sku_id", "category"]], on="sku_id")
    results["no_uplift_units"] = results.baseline_units
    results["ape_model"] = ape(results.actual_units, results.forecast_units)
    results["ape_no_uplift"] = ape(results.actual_units, results.no_uplift_units)
    return results


def main():
    """Save the backtest, print C2 and C3 results and add the band to the forecast."""
    results = run_backtest()
    results.to_csv("outputs/backtest.csv", index=False)
    print("C1 rows saved:", len(results))

    columns = ["ape_model", "ape_no_uplift"]
    print("\nC2 MAPE (percent), overall")
    print(results[columns].mean().round(2).to_string())
    print("\nC2 MAPE by festive week (1) and non-festive week (0)")
    print(results.groupby("is_festive_week")[columns].mean().round(2).to_string())
    print("\nC2 MAPE by category")
    print(results.groupby("category")[columns].mean().round(2).to_string())

    error = (results.actual_units - results.forecast_units) / results.forecast_units
    mu, sd = error.mean(), error.std()
    low, high = 1 + mu - 1.96 * sd, 1 + mu + 1.96 * sd
    within_1 = error.between(mu - sd, mu + sd).mean() * 100
    within_2 = error.between(mu - 2 * sd, mu + 2 * sd).mean() * 100
    inside = results.actual_units.between(
        results.forecast_units * low, results.forecast_units * high).mean() * 100
    print(f"\nC3 mu = {mu:.4f}, s = {sd:.4f}")
    print(f"C3 within 1 s: {within_1:.1f}% (empirical rule 68%)")
    print(f"C3 within 2 s: {within_2:.1f}% (empirical rule 95%)")
    print(f"C3 actuals inside band: {inside:.1f}%")
    print(f"C3 band: forecast x {low:.4f} to forecast x {high:.4f}")

    forecast = pd.read_csv("outputs/forecast_next4w.csv")
    forecast["lower_units"] = forecast.forecast_units * low
    forecast["upper_units"] = forecast.forecast_units * high
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print("C3 lower_units and upper_units added to outputs/forecast_next4w.csv")


if __name__ == "__main__":
    main()