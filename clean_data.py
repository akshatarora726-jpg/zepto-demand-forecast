"""A1: clean the raw daily sales by applying the five rules in order."""
import pandas as pd


def report(label, before, after):
    """Print row and distinct sku_id counts before and after a rule."""
    print(f"A1 {label}: rows {len(before)} -> {len(after)}, "
          f"distinct sku_id {before.sku_id.nunique()} -> {after.sku_id.nunique()}")


def main():
    """Read the raw file, clean it and save data/clean_daily_sales.csv."""
    df = pd.read_csv("data/raw_daily_sales.csv")

    # Rule 1: drop exact duplicate rows
    before = df
    df = df.drop_duplicates().copy()
    report("rule 1", before, df)

    # Rule 2: strip spaces from sku_id and make it uppercase
    before = df.copy()
    df["sku_id"] = df.sku_id.str.strip().str.upper()
    report("rule 2", before, df)

    # Rule 3: price text to whole number price_inr
    before = df.copy()
    text = df.selling_price.astype(str).str.replace(r"^(Rs\.|\u20b9)\s*", "", regex=True)
    df["price_inr"] = text.astype(int)
    df = df.drop(columns="selling_price")
    report("rule 3", before, df)

    # Rule 4: units_sold above 1,000 is an entry error, so blank it
    before = df.copy()
    errors = df.units_sold > 1000
    df.loc[errors, "units_sold"] = float("nan")
    report("rule 4", before, df)
    print(f"A1 rule 4: values blanked = {errors.sum()}")

    # Rule 5: other blanks stay blank (never filled with 0)
    report("rule 5", df, df)
    print(f"A1 rule 5: blank units_sold in total = {df.units_sold.isna().sum()}")

    df[["sale_date", "sku_id", "units_sold", "price_inr"]].to_csv(
        "data/clean_daily_sales.csv", index=False)


if __name__ == "__main__":
    main()