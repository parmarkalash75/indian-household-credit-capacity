# Step 3: Engel curves with quantile regression

Every number here was computed from `data/hh_free_cash.csv` (HCES 2023-24, all 2,61,953 households, survey-weighted) by the scripts named below. Nothing was estimated by hand. Following the Step 2 decision, the **broad** essentials list is the central case and the **main** list is the sensitivity.

## Result in four lines
- **Engel's law holds everywhere.** For the typical household, food is 49.2% of spending in rural India and 42.6% in urban India. Each time spending per person doubles, the food share falls by about 6.8 percentage points (rural) and 8.0 points (urban), and it falls at every point of the distribution, not just on average.
- **Essentials barely give way as households get richer.** Under the broad list the typical household spends 90.2% (rural) and 91.0% (urban) of its budget on essentials. Doubling spending per person lowers that share by only 2.2 points (rural) and 1.5 points (urban).
- **The households with the heaviest essentials load gain almost nothing from higher income.** For them (the 90th percentile of the essentials share) doubling spending lowers the share by just 0.8 points (rural) and 0.5 points (urban). For the households with the lightest load it falls 4.1 and 3.9 points.
- **Almost all of the "extra room" richer households have is durables.** When durables are taken out of the budget, the broad essentials share is flat across incomes (slope about zero). This repeats Step 2's finding from a different angle: small-ticket loans compete for money that already goes on phones, two-wheelers and appliances.

## What an Engel curve is
Ernst Engel noticed in 1857 that poorer families spend a bigger share of their budget on food. An **Engel curve** draws that relationship: the share of the budget going to something (here food, or essentials) against how well off the household is (here MPCE, monthly spending per person).

We use the standard textbook form, called **Working-Leser**:

  share = a + b × ln(MPCE) + c × ln(household size)

- **b** is the key number. It says how many points the share moves when MPCE rises. Because it's on a log scale, b × 0.693 is the change when MPCE **doubles**. A negative b means the item is a "necessity": its share falls as people get richer.
- **c** adjusts for household size, because a family of 6 and a family of 2 with the same spending per person don't live the same way.
- We fit rural and urban separately because prices and habits differ.

## Why quantile regression (and not just an average line)
An ordinary regression (OLS) draws **one** line through the **average** household. But the question for a lender isn't "what does the average household do?". It's "what about the household that is stretched?".

**Quantile regression** draws a separate line for each point of the distribution:
- **p10 line**: at each spending level, 10% of households have an essentials share below this line. These households have a light load.
- **p50 line**: the median, the typical household at that spending level.
- **p90 line**: only 10% of households are above it. These households have the **heaviest** load, the ones a lender should worry about.

So for essentials, the p90 line is the cautious, lender's-eye view. Its mirror image is the 10th percentile of free cash.

Quantile regression is also less pulled around by extreme values (a household that bought a car that year), which matters with lumpy durables.

## What we did, step by step
1. **Computed three shares per household**: food ÷ total spending, broad essentials ÷ total spending, main essentials ÷ total spending. No household was dropped (none had zero spending or zero size).
2. **Fitted the Engel curve at five quantiles** (p10, p25, p50, p75, p90) plus an OLS "average" line, for rural and urban, for each share. That's 36 fitted lines. Each household counts with its survey weight (decision 4).
3. **Wrote our own solver** (`src/wqr.py`, about 90 lines). To keep the project dependency-light (numpy and pandas only), we translated the standard algorithm (Koenker and Portnoy's "Frisch-Newton" method, the one R's quantreg package uses) into plain numpy. Survey weights enter through a simple maths property: weighting a row is the same as multiplying that row's numbers by its weight.
4. **Checked the solver three ways**:
   - Against an exact linear-programming solver on test data: same answers to 6 decimals.
   - Against the standard Python package (statsmodels, run in a separate Python environment) on our real data: the slope b matches to 4 decimals in all 12 lines tested (largest gap 0.00007).
   - **Below-the-line check**: by construction, the share of (weighted) households below the p10 line should be 10%, below p50 should be 50%, and so on. All 30 lines come out at exactly 10.0%, 25.0%, 50.0%, 75.0%, 90.0% (`outputs/step3_check_share_below_line.csv`). This proves the solver did its job. It doesn't by itself prove the straight-line shape is right; the next check does that.
5. **Fit check against the raw data.** We split households into 20 equal-population spending groups and, in each group, worked out the actual p10 … p90 share directly. Then we compared with the model's prediction. Broad essentials: the model is within 1 point of the data in 95% (rural) and 96% (urban) of comparisons, with an average gap of 0.25 and 0.27 points. Food: within 1 point in 92% and 86%. The only gaps above 2 points are in the poorest and richest 5% (groups 1 and 20), where the straight line bends away a little. (`outputs/step3_fit_check_by_bin.csv`)
6. **Robustness checks** on the median slope (`outputs/step3_robustness_median_slope.csv`):

| Median slope b | Baseline | + curve term (ln MPCE squared) | + state fixed effects | Budget without durables |
|---|---|---|---|---|
| Food, rural | -0.098 | -0.091 | -0.105 | -0.080 |
| Food, urban | -0.115 | -0.112 | -0.122 | -0.111 |
| Broad essentials, rural | -0.032 | -0.032 | -0.035 | +0.001 |
| Broad essentials, urban | -0.021 | -0.022 | -0.022 | +0.002 |
| Main essentials, rural | -0.053 | -0.055 | -0.046 | -0.024 |
| Main essentials, urban | -0.024 | -0.030 | -0.022 | +0.006 |

   Adding a curve term or comparing households only within the same state hardly changes the slopes. Taking durables out of the budget changes the essentials slopes a lot, which is the finding in line four of the result.
7. **Uncertainty ranges (bootstrap).** The survey samples villages and urban blocks (first-stage units, FSUs), then households inside them. Households in the same village are alike, so we re-drew whole FSUs with replacement, 100 times, and re-fitted every line each time (`src/06b_bootstrap.py`). The spread of the 100 answers gives a 95% range for each slope.

   Change in share, in percentage points, when spending per person **doubles** (point estimate, with 95% bootstrap range in brackets):

| Share | Area | p10 | p25 | p50 | p75 | p90 | OLS (average) |
|---|---|---|---|---|---|---|---|
| Food | Rural | -7.5 (-7.8 to -7.1) | -7.2 (-7.6 to -6.9) | -6.8 (-7.1 to -6.5) | -6.1 (-6.5 to -5.7) | -5.4 (-6.0 to -4.9) | -6.2 (-6.6 to -5.8) |
| Food | Urban | -7.4 (-7.9 to -6.9) | -7.8 (-8.2 to -7.4) | -8.0 (-8.4 to -7.6) | -8.1 (-8.8 to -7.6) | -8.2 (-9.3 to -7.2) | -7.7 (-8.4 to -7.1) |
| Broad essentials (central) | Rural | -4.1 (-4.4 to -3.8) | -3.1 (-3.3 to -2.9) | -2.2 (-2.5 to -2.1) | -1.3 (-1.5 to -1.2) | -0.8 (-0.9 to -0.7) | -2.6 (-2.8 to -2.4) |
| Broad essentials (central) | Urban | -3.9 (-4.1 to -3.5) | -2.4 (-2.6 to -1.9) | -1.5 (-1.6 to -1.2) | -0.9 (-1.0 to -0.8) | -0.5 (-0.6 to -0.4) | -2.2 (-2.4 to -1.9) |
| Main essentials (sensitivity) | Rural | -4.4 (-4.9 to -3.9) | -4.2 (-4.5 to -3.8) | -3.7 (-4.1 to -3.4) | -2.5 (-3.0 to -2.2) | -1.3 (-1.9 to -0.9) | -3.1 (-3.5 to -2.8) |
| Main essentials (sensitivity) | Urban | -4.5 (-5.2 to -3.4) | -2.9 (-3.4 to -2.2) | -1.7 (-2.2 to -1.1) | -0.7 (-1.2 to -0.2) | -0.5 (-1.5 to 0.2) | -2.1 (-2.6 to -1.5) |

   Every range is narrow and, except one, stays below zero. The exception is the p90 line for the **main** list in urban areas (-0.5, range -1.5 to +0.2): for the heaviest-load urban households, we can't tell the main-essentials slope apart from zero. Read the broad-essentials rows from left to right: the slope shrinks steadily from p10 to p90 and the p10 and p90 ranges are far apart, so the gap between light-load and heavy-load households is real, not noise.

8. **Bridge to Step 5**: for a household of 4 (the median size in both areas) at real spending levels (the 5th to 95th percentile of people's MPCE), the model gives free cash at each point of the essentials distribution (`outputs/step3_free_cash_by_spending_level.csv`). Broad list, central case:

| Rural MPCE (percentile) | Light load (p10) | Typical (p50) | Heavy load (p90) |
|---|---|---|---|
| ₹1,968 (p5) | ₹1,204 | ₹614 | ₹246 |
| ₹2,834 (p25) | ₹1,977 | ₹1,016 | ₹400 |
| ₹3,674 (p50) | ₹2,787 | ₹1,439 | ₹560 |
| ₹4,876 (p75) | ₹4,023 | ₹2,086 | ₹804 |
| ₹7,607 (p95) | ₹7,072 | ₹3,687 | ₹1,402 |

| Urban MPCE (percentile) | Light load (p10) | Typical (p50) | Heavy load (p90) |
|---|---|---|---|
| ₹2,834 (p5) | ₹1,665 | ₹846 | ₹317 |
| ₹4,352 (p25) | ₹2,974 | ₹1,455 | ₹545 |
| ₹5,956 (p50) | ₹4,487 | ₹2,148 | ₹804 |
| ₹8,330 (p75) | ₹6,900 | ₹3,238 | ₹1,211 |
| ₹14,521 (p95) | ₹13,832 | ₹6,320 | ₹2,363 |

   How to read it: a typical rural household of 4 at the median spending level has about ₹1,439 a month of broad free cash, but one in ten such households has less than ₹560. These are **before** deciding what share of free cash can safely go to an EMI; that's Step 5.

## What this means for the EMI question
- **Income growth won't create much EMI room for stretched households.** At the p90 line, essentials take 96% of the budget (rural median household) and the share barely moves with income. For these households, free cash grows only because the whole budget grows.
- **Spending level alone is a weak screen.** At the same MPCE, free cash for the p10 household is about 5 times that of the p90 household (₹2,787 vs ₹560 at the rural median). Two households a lender would score the same on income can have very different room for an EMI. This supports the segmentation in Step 4 (location, occupation, household size).
- **The "free" money is mostly durables money.** With durables taken out, essentials are a near-constant share of the rest of the budget. So a ₹X EMI for a phone or two-wheeler mostly **replaces** a cash purchase the household would have made anyway. For a lender, that's a pitch about convenience and smoothing, not about new spending.
- **Food is a necessity with an elasticity of about 0.8 (rural) and 0.7 (urban)**: when the budget rises 10%, food spending rises about 8% and 7%.

## Alternatives considered
| Option | Why not (or not as the main method) |
|---|---|
| Only OLS (one average line) | Hides exactly the households a lender cares about. We still report it for comparison: it sits close to the p50 line. |
| Binned averages only (deciles) | Step 2 already did this. A model lets us read off any spending level and household size, and gives slopes we can test. |
| QUAIDS (an Engel curve with a curve term, from Banks, Blundell and Lewbel, 1997) | Tested as a robustness check ("+ ln MPCE squared"). Slopes change by at most 0.006, so the simpler straight-line form is enough. |
| Instrumental variables for total spending (income as the instrument) | Total spending is on both sides of the equation (see problems). The textbook fix is to instrument it with income, but HCES has no income question. We used the "budget without durables" check instead. |
| Statistical significance from formulas | With 1–1.5 lakh households per area every slope is "significant". The bootstrap range, which respects the village-level sampling, is the more honest measure. |
| Installing statsmodels | A small, tested solver keeps the project runnable with numpy and pandas only. |

## Problems and fixes
- **No statistics package in the project's environment.** Fixed by writing `src/wqr.py` and testing it against an exact solver and against statsmodels (results above).
- **The bootstrap takes about 30 minutes.** Fixed by moving the bootstrap into its own script (`src/06b_bootstrap.py`), running the same script on the same data file in a separate Python environment, and copying the results back. It can be re-run any time (`python3 src/06b_bootstrap.py`); the random seed is fixed, so it gives the same numbers.
- **"Division bias".** Total spending appears in the denominator of the share and in MPCE. If a household's total is inflated by a one-off purchase (a bike), its share drops and its MPCE rises at the same time, which can make the slope look more negative than it really is. The "budget without durables" check addresses this: the food slope survives (still clearly negative), while the essentials slope goes to zero. So we read the essentials slope as "richer households buy more durables", not "richer households need fewer essentials".
- **First spending-level table extrapolated.** Our first draft used round numbers up to ₹15,000 per person. In rural India that's far above the 95th percentile (₹7,607), so the model would be guessing. We switched to the real percentiles of MPCE in each area.
- **Household size effect looks backwards.** At the same spending per person, bigger households have a slightly **lower** food share (c is negative). Economic theory says bigger households save on shared costs (housing, fuel), so they should feel richer and spend more of the saving on food... but the data show the reverse. This is a well-known result called the **Deaton–Paxson puzzle** (Deaton and Paxson, 1998), and our data repeat it. We just control for size; we don't need to resolve it.

## Files created
- `src/wqr.py`: the quantile-regression solver (numpy only).
- `src/06_engel_quantile.py`: fits all lines, robustness, fit check, below-the-line check, spending-level table (about 20 seconds).
- `src/06b_bootstrap.py`: the 100-round bootstrap (about 30 minutes).
- `src/07_step3_charts.py`, `src/08_make_step3_excel_check.py`: charts and the Excel check.
- `outputs/step3_engel_coefficients.csv`: every line's a, b, c, the predicted share and budget elasticity at the median household.
- `outputs/step3_bootstrap_ci.csv`, `outputs/step3_bootstrap_draws.csv`: uncertainty ranges.
- `outputs/step3_robustness_median_slope.csv`, `outputs/step3_fit_check_by_bin.csv`, `outputs/step3_check_share_below_line.csv`: the checks.
- `outputs/step3_free_cash_by_spending_level.csv`: the bridge table for Step 5.
- `outputs/step3_reference_household.json`: median MPCE and household size used for "the typical household".
- Charts: `step3_chart1_food_engel_curves.png`, `step3_chart2_essentials_broad_engel_curves.png` (central), `step3_chart2b_essentials_main_engel_curves.png` (sensitivity), `step3_chart3_slopes_by_quantile.png`, `step3_chart4_free_cash_by_spending_level.png`.
- `outputs/step3_excel_check.xlsx`: Excel check (small).

## Sources
- Data: MoSPI HCES 2023-24 unit-level data (see docs/02).
- Method: Koenker, R. and Bassett, G. (1978), "Regression Quantiles", *Econometrica*; Koenker, R. and Portnoy, S. (1997), "The Gaussian Hare and the Laplacian Tortoise", *Statistical Science* (the Frisch-Newton algorithm); Working (1943) and Leser (1963) for the Engel-curve form; Banks, Blundell and Lewbel (1997), *Review of Economics and Statistics* (QUAIDS); Deaton, A. and Paxson, C. (1998), "Economies of Scale, Household Size, and the Demand for Food", *Journal of Political Economy*.
