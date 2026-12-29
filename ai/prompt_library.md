# Prompt library

## D1: Prompt for the multiplier step (R2, R3, R4)

**Task**
Write Python (pandas) that computes festive multipliers for a given origin week.

**Context**
- weekly_demand: sku_id (text), week_no (integer), week_start (text date), is_festive_week (0 or 1), festival_label (text, NaN if not festive), weekly_units (float), price_inr (integer)
- sku_master: sku_id (text), sku_name (text), category (text), launch_date (text date)

**Constraints**
- Baseline (R2): for week W, the mean weekly_units of the SKU's non-festive weeks in W-12 to W-1; it needs at least 4 such weeks.
- Festive ratio (R3): weekly_units of festive week W divided by the baseline for W.
- Multiplier (R4): mean ratio per (category, festival_label) over qualifying SKUs and festive weeks with week_no <= origin. Use nothing after the origin.
- Use only the columns listed.
- List assumptions instead of guessing.

**Format**
One function, festive_multipliers(origin), with a docstring, returning category, festival_label and multiplier.

## D3: Library entry

**Name:** Festive uplift query check

**Use When:** asking an assistant for festival uplift from daily or weekly sales.

**Inputs:** {table_names_and_columns}, {festival_label}, {year}, {baseline_weeks}

**Prompt:**
Using only {table_names_and_columns}, calculate the {festival_label} {year} uplift by category: that week's units divided by the average weekly units of the non-festive weeks among the {baseline_weeks} weeks before it. Find the week number from the calendar table by label and date. List assumptions instead of guessing. Return category, festival-week units, base units and uplift.

**Check Before Sending:**
- [ ] Exact duplicate rows are removed
- [ ] sku_id is stripped and uppercased before joining
- [ ] Entry errors (units_sold above 1,000) are blanked
- [ ] The week number matches the festival label in the calendar
- [ ] The baseline excludes festive weeks
- [ ] Blank sales are not counted as zero

**Last Updated:** 2026-12-28