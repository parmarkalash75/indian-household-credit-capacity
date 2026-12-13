# Step 1: Proving we read the data correctly

Every number here was computed from the raw files or copied from MoSPI's press note (27 Dec 2024). Nothing is estimated by hand.

## Result: PASS on every published figure

| Figure | Rural: ours | Rural: MoSPI | Gap | Urban: ours | Urban: MoSPI | Gap |
|---|---|---|---|---|---|---|
| Average MPCE (without free items) | ₹4,121.78 | ₹4,122 | -0.005% | ₹6,996.25 | ₹6,996 | +0.004% |
| Average MPCE (with imputed free items) | ₹4,238.9 | ₹4,247 | -0.19% | ₹7,072.9 | ₹7,078 | -0.07% |
| Bottom 5% MPCE | ₹1,676.72 | ₹1,677 | -0.02% | ₹2,375.79 | ₹2,376 | -0.01% |
| Top 5% MPCE | ₹10,136.51 | ₹10,137 | -0.005% | ₹20,308.85 | ₹20,310 | -0.01% |
| Gini coefficient | 0.237 | 0.237 | ~0% | 0.2845 | 0.284 | +0.17% |
| Non-food share | 53.0% | 53% | match | 60.3% | 60% | rounds to 60% |

States (without free items):

| State | Rural: ours | Rural: MoSPI | Urban: ours | Urban: MoSPI |
|---|---|---|---|---|
| Sikkim (highest) | ₹9,377.2 | ₹9,377 | ₹13,926.7 | ₹13,927 |
| Chhattisgarh (lowest) | ₹2,738.8 | ₹2,739 | ₹4,927.3 | ₹4,927 |

Pass rule was ±1%. The largest gap on any average is 0.19%.

Households represented (sum of weights): rural 19.38 crore and urban 9.79 crore.

## What we did
1. **Found the right pieces.** MoSPI's files have no ready-made "MPCE" column, so we built it the way MoSPI's methodology document (para 3.5) says:
   - Each household was visited three times, once for each questionnaire: food (FDQ), consumables and services (CSQ), and durables like clothes, phones and furniture (DGQ).
   - Level 14 holds each household's subtotal for every section (cereals, vegetables, fuel, rent, clothing and so on).
   - The questions cover different time windows: food like milk and vegetables over the last **7 days**, cereals, fuel and rent over the last **30 days**, and education, hospital bills and all durables over the last **365 days**. We turned every one into a 30-day amount: ×30/7, ×1, or ×30/365. The time window for each section comes from the summary pages (Sections A1, B1, C1) of the questionnaire PDF.
   - Household size can change between visits, so MoSPI rescales the second and third visits to the household size at the food visit. We did the same: Total = Food + CSQ × (size at food visit ÷ size at CSQ visit) + DGQ × (size at food visit ÷ size at DGQ visit).
   - MPCE = Total ÷ household size at the food visit.
2. **Applied the weights.** Each household's weight is its Multiplier ÷ 100 (from MoSPI's Readme). Average MPCE = Σ(weight × household total) ÷ Σ(weight × household size). In words: total spending of all the people represented, divided by the number of those people.
3. **Bottom 5% / top 5%.** We ranked people (not households) by MPCE and took the weighted average of the poorest 5% and the richest 5%.
4. **Free items.** For "with imputed free items", we valued free government ration grains, pulses, sugar and salt, plus free laptops, bicycles, phones, school uniforms and shoes, at MoSPI's own rates from the Imputation Rate file. We then added those values to spending.
5. **Excel check file.** `outputs/step1_excel_check.xlsx` (built locally from the household data; not shared) has all 261,953 households and a "Check" sheet that recomputes the rural and urban averages with SUMPRODUCT formulas. Both show PASS.

## Why this matters
If we can reproduce the government's own published numbers almost exactly, then our reading of the files, the weights and the time windows is correct. Every later number in the project (who can afford ₹X EMI) is built on this same MPCE. This is the strongest answer to the question "how do you know your numbers are right?"

Weights matter a lot. A simple, unweighted average of household MPCE would give about ₹4,696 rural and ₹8,027 urban: 14% to 15% too high. That's because the sample isn't spread exactly in proportion to India's population (for example, every state gets at least 40 villages or blocks, and the survey sorts households into separate groups by land or car ownership). So the unweighted sample comes out richer than the country it represents. The weights correct for that.

## Choices we made, and how we decided
| Choice | Options | What we did and why |
|---|---|---|
| Imputed rent for owner-occupied homes (item 539) | Include or exclude | **Excluded.** With it, the averages came out 4% rural and 15% urban too high. Without it, they match to 0.005%. So MoSPI's MPCE leaves out imputed rent. Actual rent paid is still included. |
| Imputation rate for free items | MoSPI gives two: "mode-based" and "25th-percentile-based" | **Mode-based.** Both pass the 1% rule. Mode gives -0.19% / -0.07%, and the 25th percentile gives -0.53% / -0.20%. Mode is closer, so we use it. |
| Gini method | Person-level Lorenz curve, or 12 fractile classes (0–5%, 5–10%, 10–20% … 95–100%) | **12 classes.** This matches MoSPI (0.237 / 0.2845). The person-level method gives 0.240 / 0.288, slightly higher because it captures inequality inside each class. MoSPI's report uses fractile classes, so we copy their method for validation. |

**Being honest about these choices:** two of them were settled by seeing which option reproduced the published figures. That is fair for a validation step, because we are trying to work out MoSPI's definition. But it should be said openly. For the rest of the project, MPCE means MoSPI's definition **without** imputed rent.

## Problems and fixes
- **No MPCE column in the data.** We rebuilt it from section subtotals using MoSPI's formula.
- **Mixed time windows (7 / 30 / 365 days).** We converted everything to 30 days using the windows printed in the questionnaire.
- **First script crash.** The state code was read as a number, so "01" turned into 1. Fixed by reading codes as text. Codes like "01" must stay text, or they lose their leading zero.
- **State codes.** The data uses MoSPI's original state codes (for example Sikkim = 11, Chhattisgarh = 22). `tabulation_state_code.xlsx` maps them to names.
- **Small leftover gap on "with free items" (0.07% to 0.19%).** This is probably the "Others" free-items category, which has no published rate, plus a few rows (18 of 32,761) with no rate found. It's well inside the 1% rule, so we note it and move on.

## Files created
- `src/01_build_mpce_and_validate.py`: builds MPCE for every household and compares with the press note.
- `src/02_impute_free_items.py`: adds the value of free items and checks the "with imputation" figures.
- `src/03_make_excel_check.py`: makes the Excel check file.
- `data/hh_mpce_excl_imputed_rent.csv`: **the main household file for the rest of the project.** One row per household with weight, household sizes, food spending, total spending and MPCE.
- `data/hh_mpce_with_imputation_mode.csv`: the same, plus the value of free items.
- `outputs/step1_validation_vs_press_note.csv` and `outputs/step1_all_stats.csv`: the comparison tables.
- `outputs/step1_excel_check.xlsx` (built locally from the household data; not shared): SUMPRODUCT check.
