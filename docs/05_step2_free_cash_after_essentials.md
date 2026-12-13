# Step 2: Each household's "free cash" after essentials

Every number here was computed from the HCES 2023-24 files or copied from a MoSPI or RBI document named below. Nothing was estimated by hand, and no outside "essentials threshold" was invented.

## Result in three lines
- **Free cash** = what a household spends in a month in total, minus what that same household spent on essentials. We did it for all 2,61,953 households, weighted to 29.17 crore households in India.
- With the narrow essentials list (food, fuel and light, rent paid, education, medical), the typical (median) household has **₹6,384 a month** left. With a stricter, broader list that also counts travel, phone, toiletries and clothes as essentials, the median is **₹1,713**.
- We recommend the **broad** basket as the headline for later steps and the main basket as the generous upper bound. Reason below.

## What "free cash" means here (and what it doesn't)
HCES records **spending**, not income. So free cash here is "money the household currently spends on non-essential things" (durables like phones, furniture, two-wheelers and jewellery; pan, tobacco and alcohol; entertainment; bedding). That money could, in principle, be redirected to an EMI.
- It is **not savings**. Any money a household saves is invisible in this survey, so true room for an EMI is probably larger for households that save. That makes our numbers cautious.
- It is **not a lender's income test**. Lenders look at income (see the RBI rule below). We don't have income, so we use spending as the stand-in, as noted in Step 1.

## What we did, step by step
1. **Split each household's spending into 14 groups.** Level 14 of the data has a subtotal for each section of the questionnaire (cereals, milk, fuel, rent, education and so on). Section names and codes come from the questionnaire PDF (`raw/documentation/HCES2023-24_Vol_II-2.pdf`, summary pages A1, B1, C1).
2. **Put every group on the same monthly footing**, exactly as in Step 1: 7-day, 30-day and 365-day items all turned into 30-day amounts, and the second and third visits rescaled to the household size at the food visit.
3. **Checked the groups add back up.** For every household, the 14 groups add up to the Step 1 total spending to the paisa (largest gap ₹0.000000). Our food column also matches Step 1's food column.
4. **Checked our group shares against MoSPI.** MoSPI's report press note (30 Jan 2025) prints the share of spending for the biggest item groups. Ours match every one to two decimals:

| Item group | Rural: ours | Rural: MoSPI | Urban: ours | Urban: MoSPI |
|---|---|---|---|---|
| Beverages and processed food | 9.84% | 9.84% | 11.09% | 11.09% |
| Milk and milk products | 8.44% | 8.44% | 7.20% | 7.19% |
| Conveyance (travel) | 7.59% | 7.59% | 8.46% | 8.46% |
| Medical | 6.83% | 6.83% | — | — |
| Clothing, bedding and footwear | 6.63% | 6.63% | — | — |
| Durable goods | 6.48% | 6.48% | 6.87% | 6.87% |
| Vegetables | 6.03% | 6.03% | 4.12% | 4.12% |
| Cereals and cereal substitutes | 4.99% | 4.99% | — | — |
| Rent | — | — | 6.57% | 6.58% |

   ("—" means MoSPI's text doesn't print that figure.) This shows each essentials category is read correctly, not just the total.
5. **Defined two essentials baskets** and subtracted each from total spending:

| Basket | What counts as essential | Share of all spending (Rural / Urban) |
|---|---|---|
| **Main** (narrow) | Food (all 14 food groups), fuel and light (includes electricity), rent actually paid, education, medical | 63.8% / 63.7% |
| **Broad** (stricter) | Main + toiletries and household consumables, conveyance, consumer services (includes phone and internet), consumer taxes, clothing and footwear | 88.2% / 88.6% |

6. **Summarised the results** by rural/urban, by spending decile (10 equal groups from poorest to richest) and by state, always using survey weights.

## The numbers
Household free cash per month, weighted (p25 = a quarter of households have less than this; p75 = three quarters have less):

| Area | Basket | Average | p25 | Median | p75 | Households |
|---|---|---|---|---|---|---|
| Rural | Main | ₹6,586 | ₹3,776 | ₹5,791 | ₹8,377 | 19.38 crore |
| Rural | Broad | ₹2,138 | ₹885 | ₹1,596 | ₹2,703 | 19.38 crore |
| Urban | Main | ₹9,424 | ₹5,045 | ₹7,927 | ₹11,753 | 9.79 crore |
| Urban | Broad | ₹2,948 | ₹1,018 | ₹2,012 | ₹3,581 | 9.79 crore |
| All India | Main | ₹7,538 | ₹4,083 | ₹6,384 | ₹9,450 | 29.17 crore |
| All India | Broad | ₹2,410 | ₹924 | ₹1,713 | ₹2,969 | 29.17 crore |

Share of households whose free cash is at least a given amount (the EMI range studied). **This is a preview, not the market size.** Step 5 decides what share of free cash a household can safely put into an EMI.

| | ₹500 | ₹1,000 | ₹2,000 | ₹3,000 | ₹5,000 |
|---|---|---|---|---|---|
| All India, main | 99.3% | 98.1% | 93.4% | 85.6% | 65.0% |
| All India, broad | 89.0% | 72.4% | 42.8% | 24.6% | 8.7% |
| Rural, broad | 88.7% | 70.8% | 39.0% | 20.7% | 6.2% |
| Urban, broad | 89.7% | 75.6% | 50.3% | 32.2% | 13.6% |

Other things we found:
- **Richer households have more free cash, but the essentials share barely moves.** Under the main basket, essentials are 67% of spending in the poorest rural decile and 61% in the richest. (Step 3's Engel curves will look at this properly.)
- **Durables are more than half of broad free cash** (55% rural, 60% urban, counting totals). That is a useful point for the memo: much of the "spare" money already goes on phones, two-wheelers, appliances and jewellery, the very things small-ticket loans often pay for. An EMI may replace a cash purchase rather than add to spending.
- **States.** Lowest median broad free cash: rural West Bengal ₹1,071, Odisha ₹1,081, Jharkhand ₹1,135. Highest: rural Sikkim ₹6,350, urban Sikkim ₹5,115, urban Mizoram ₹4,900. Small states have small samples (e.g. Chandigarh urban 359 households), so treat them with care.
- **Very few households spend more on essentials than in total**: 9 households (main) and 82 (broad) have negative free cash, about 0.05% weighted. We keep them; they simply can't pay any EMI.

## Why
- **Using each household's own spending means no invented threshold.** The project rule is "never invent numbers". An outside "minimum needs" line would need a source, a base year and an inflation update, each a place to go wrong.
- **Two baskets, not one.** The narrow list (main) leaves out travel to work, phone bills, soap and clothes, which almost nobody can cut. That leaves 36% of spending looking "free", and 93% of households would seem to afford ₹2,000 a month. That doesn't look realistic for India, so we added the broad basket. Showing both gives a range, which is more honest than a single number.
- **Household, not per person.** An EMI is paid by the household, so free cash is per household. (A per-person column is in the data file too.)

## Alternatives considered
| Option | Why we didn't use it (or not yet) |
|---|---|
| An official minimum-needs line (for example the Rangarajan poverty line) as "essentials" | Its last official values are for 2011-12. Using it needs an inflation update, and it measures poverty, not budget room. It could be a cross-check later, with a sourced update. |
| A lender's income rule, for example RBI's cap that all loan repayments must stay within **50% of monthly household income** for microfinance borrowers (households earning up to ₹3,00,000 a year) | We have spending, not income. This rule belongs in Step 5, where we decide what share of free cash can go to an EMI. Source: RBI Master Direction, Regulatory Framework for Microfinance Loans, 2022, paras 3.1, 5.1 and 5.2. |
| Count only part of food as essential (leave out restaurant meals and soft drinks) | Food habits differ a lot by region, and tea and snacks are everyday items in India. Taking food out would be a judgement we can't source. Keeping all food is cautious. |
| Treat durables as essentials | They are mostly one-off purchases, and they're what small loans often fund. Leaving them in free cash fits our question. |

## Problems and fixes
- **Overlapping column name.** The Step 1 file already had a "food" column, so the first run stopped. We checked that the two food columns were equal and kept the new one.
- **Different time windows and visits.** We reused Step 1's exact conversion and rescaling code (we import it rather than copying), so both steps always agree.
- **"Rent" in MoSPI's text.** Their urban rent share (6.58%) matches our "rent actually paid" (6.57%). This confirms again that imputed rent is excluded (decision 5).
- **Lumpy durables.** A household that bought a motorbike that year gets one-twelfth of it in its monthly free cash. Averages are pulled up by this, so we report medians as the headline.

## Files created
- `src/04_free_cash.py`: splits spending into groups, checks they add up, builds free cash and all summary tables.
- `src/05_make_step2_excel_check.py`: makes the Excel check.
- `data/hh_free_cash.csv`: **main household file from now on.** Step 1 columns plus the 14 spending groups, both essentials totals and both free-cash figures.
- `outputs/step2_category_shares_vs_mospi.csv`: the validation table above.
- `outputs/step2_spending_shares_all_groups.csv`: share of every group.
- `outputs/step2_free_cash_distribution.csv`, `outputs/step2_households_by_free_cash_level.csv`, `outputs/step2_free_cash_by_mpce_decile.csv`, `outputs/step2_free_cash_by_state.csv`: the results.
- `outputs/step2_excel_check.xlsx` (built locally from the household data; not shared): Excel check (about 25 MB).

## Sources
- MoSPI, HCES 2023-24 report press note, 30 Jan 2025: https://mospi.gov.in/sites/default/files/press_release/HCES_Report202324_Press_Note_30012025.pdf
- RBI, Master Direction: Regulatory Framework for Microfinance Loans, 2022: https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12256&Mode=0
- Questionnaire: raw/documentation/HCES2023-24_Vol_II-2.pdf
