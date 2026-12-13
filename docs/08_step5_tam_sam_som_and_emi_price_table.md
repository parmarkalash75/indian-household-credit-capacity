# Step 5: TAM, SAM, SOM and the EMI price table

Every household number here was computed from `data/hh_segment_features.csv` and `data/hh_segments.csv` (HCES 2023-24, all 2,61,953 households, survey-weighted) by `src/14_tam_sam_som.py`. The few outside numbers (RBI's 50% rule, lender sizes) are quoted from the documents named under **Sources**, and each one is flagged as an assumption where we use it. Nothing was estimated by hand.

## Result in four lines
- **TAM:** at a **₹1,000** monthly EMI, **21.1 crore households (72% of India)** have enough broad free cash to cover it. At **₹2,000** it's **12.5 crore (43%)**, and at ₹5,000 only 2.5 crore (9%).
- **SAM:** if we keep only households that already buy or pay online and have an earning activity, the ₹1,000 market is **10.5 crore households (36%)**, and the ₹2,000 market is **7.3 crore (25%)**. Two segments, urban salaried families (S5) and rural farm and business families (S4), make up 68% of the ₹1,000 SAM.
- **SOM:** one lender the size of today's large digital lenders reaches about **1.2 crore** borrowers. That's **11% of the ₹1,000 SAM** and 16% of the ₹2,000 SAM. At mid-size scale (0.29 crore) it's 3% and 4%.
- **Sampling error is tiny; the assumptions are what matter.** The 95% bootstrap range on the ₹1,000 TAM is only ±1.3% (20.8 to 21.4 crore). But changing the essentials list or the safety buffer moves the same number from 12.5 to 28.6 crore. So the memo should show **scenarios**, not just error bars.

## The three terms
- **TAM (total addressable market):** everyone who *could* pay. Here, a household is "in" if its monthly free cash (Step 2: total spending minus essentials) is at least the EMI.
- **SAM (serviceable available market):** the part of TAM a **digital** lender can actually serve. Our filters come from the survey itself, not from outside guesses: (1) the household bought or paid for something online in the last year, and (2) it has an earning activity (its household type isn't "no earning activity"). We also show an in-between level, "someone in the household is online", so you can see each filter's effect.
- **SOM (serviceable obtainable market):** the part of SAM **one lender** can realistically win. We don't invent a market-share percentage. Instead we cap SAM at the size real digital lenders have actually reached, from their own disclosures (see the assumptions table).

## The EMI price table (central case)
Broad essentials list, the EMI must fit inside free cash. Households in crore, with the 95% bootstrap range in brackets. "%" = share of all 29.17 crore households.

| Monthly EMI | TAM | TAM % | …someone online | SAM | SAM % | SOM, large lender (% of SAM) | SOM, mid-size (% of SAM) | Yearly repayment pool if all SAM paid (₹ crore) |
|---|---|---|---|---|---|---|---|---|
| ₹500 | 25.97 (25.65–26.26) | 89.0% | 22.60 | 11.79 (11.57–12.00) | 40.4% | 1.19 (10%) | 0.29 (2%) | 70,763 |
| ₹750 | 23.60 (23.30–23.89) | 80.9% | 20.89 | 11.24 (11.03–11.45) | 38.5% | 1.19 (11%) | 0.29 (3%) | 1,01,194 |
| **₹1,000** | **21.11 (20.83–21.38)** | **72.4%** | 18.95 | **10.50 (10.30–10.69)** | **36.0%** | 1.19 (11%) | 0.29 (3%) | 1,26,036 |
| ₹1,500 | 16.36 (16.11–16.58) | 56.1% | 15.02 | 8.89 (8.71–9.07) | 30.5% | 1.19 (13%) | 0.29 (3%) | 1,60,070 |
| **₹2,000** | **12.49 (12.27–12.69)** | **42.8%** | 11.67 | **7.34 (7.18–7.49)** | **25.2%** | 1.19 (16%) | 0.29 (4%) | 1,76,090 |
| ₹2,500 | 9.45 (9.27–9.63) | 32.4% | 8.96 | 5.94 (5.81–6.09) | 20.4% | 1.19 (20%) | 0.29 (5%) | 1,78,319 |
| ₹3,000 | 7.17 (7.01–7.32) | 24.6% | 6.87 | 4.77 (4.64–4.89) | 16.3% | 1.19 (25%) | 0.29 (6%) | 1,71,673 |
| ₹4,000 | 4.17 (4.05–4.28) | 14.3% | 4.04 | 2.99 (2.89–3.08) | 10.3% | 1.19 (40%) | 0.29 (10%) | 1,43,599 |
| ₹5,000 | 2.54 (2.46–2.63) | 8.7% | 2.48 | 1.92 (1.84–1.99) | 6.6% | 1.19 (62%) | 0.29 (15%) | 1,15,073 |

How to read the last column: it's simply SAM households × EMI × 12. It's the most money per year the SAM could put into one EMI of that size. It is **not** a loan book or a lender's revenue (that would need loan tenure and interest rates). It peaks around **₹2,500**: below that the EMI is small, above it too few households can pay. That's the "sweet spot" pricing point for the memo.

**A built-in check:** the TAM percentages at ₹500, ₹1,000, ₹2,000, ₹3,000 and ₹5,000 (89.0%, 72.4%, 42.8%, 24.6%, 8.7%) are exactly Step 2's preview table. Step 5 used a different file and different code, so the match shows both steps read the data the same way.

## SAM by segment (central case, crore households and % of the segment)

| Segment | ₹1,000 SAM | % of segment | ₹2,000 SAM | % of segment | ₹5,000 SAM | % of segment |
|---|---|---|---|---|---|---|
| S1 Small, older, mostly offline | 0.10 | 2.9% | 0.03 | 0.9% | 0.00 | 0.0% |
| S2 Young urban singles | 0.56 | 30.7% | 0.38 | 20.5% | 0.09 | 4.8% |
| S3 Rural labour families | 0.85 | 13.9% | 0.39 | 6.3% | 0.02 | 0.2% |
| S4 Rural farm and business families | 3.09 | 38.6% | 1.91 | 23.9% | 0.21 | 2.7% |
| S5 Urban salaried families | 4.08 | 62.2% | 2.83 | 43.2% | 0.61 | 9.3% |
| S6 Light essentials, big purchases | 1.83 | 53.3% | 1.80 | 52.5% | 0.99 | 28.9% |
| **All India** | **10.50** | **36.0%** | **7.34** | **25.2%** | **1.92** | **6.6%** |

What it says:
- **S5 + S4 are the market** at ₹1,000 to ₹2,000 (7.2 of 10.5 crore at ₹1,000).
- **S6 dominates above ₹3,000.** But recall Step 4: much of S6's "room" is a durable it already bought this year. So the ₹4,000 to ₹5,000 market is partly an artefact of lumpy purchases, and the memo should say so.
- **S3 (rural labour) has room but isn't online-paying:** 64% of S3 can cover ₹1,000, but only 14% are in SAM. That's the "next" market if digital payments keep spreading.
- **S1 is essentially out** at any price.

Full tables: `outputs/step5_price_table_by_segment_crore_hh.csv` and `..._pct.csv`.

## Scenarios: what moves the answer (crore households)

| Scenario | TAM ₹1,000 | SAM ₹1,000 | TAM ₹2,000 | SAM ₹2,000 |
|---|---|---|---|---|
| Broad essentials, EMI ≤ 100% of free cash (**central**) | 21.11 | 10.50 | 12.49 | 7.34 |
| Broad essentials, EMI ≤ 50% of free cash (**stress**) | 12.49 | 7.34 | 4.17 | 2.99 |
| Main essentials, EMI ≤ 100% of free cash (**upper bound**) | 28.62 | 12.20 | 27.24 | 12.14 |
| Main essentials, EMI ≤ 50% of free cash | 27.24 | 12.14 | 22.13 | 11.39 |

Bootstrap ranges are just as narrow for every scenario (about ±1.5%); see `outputs/step5_funnel_all_scenarios.csv`. Note how the main list hits a ceiling of about 12.2 crore in SAM: under that generous list almost every online-paying, earning household can pay, so the digital filter is what limits the market, not money.

**Recommended framing for the memo:** "At a ₹1,000 EMI, 7.3 to 12.2 crore digitally active, earning households can afford it, with 10.5 crore in our central case."

## Every outside assumption, flagged

| # | Assumption | Value | Where it comes from | Type |
|---|---|---|---|---|
| A1 | Central rule: the EMI must fit inside broad free cash | 100% of free cash | No outside number. It means the household would stop all non-essential spending (mostly durables, Step 2) to pay. | **Our definition** |
| A2 | Stress rule: the EMI may use only half of free cash | 50% | Borrowed **by analogy** from RBI's rule that a microfinance household's total loan repayments must stay within 50% of its monthly income (RBI Master Direction on Microfinance Loans, 2022, para 5.1). RBI applies 50% to **income**, not to free cash. Using it on free cash is our choice. | **Assumption by analogy** |
| A3 | RBI's actual 50% rule, using total spending as a stand-in for income | 50% of total spending | Same RBI direction. We tested it: it never binds in our TAM (0.000% to 0.005% of TAM households at ₹1,000 to ₹5,000), because free cash is already far below half of spending. So it's reported, not applied. | **Check** |
| A4 | SAM filters: buys or pays online, and has an earning activity | from HCES | Survey answers (Step 4 features). Not yet checked against a MoSPI publication (Step 4 said the same). | **Survey data** |
| A5 | SOM cap, large lender: 1.19 crore | 11.90 million | Moneyview: "monetized users" (cumulative users who ever took a revenue product), 30 Jun 2026, from the KPI certificate approved for its IPO papers (Moneyview, 20 Sep 2026). It's cumulative, so it overstates borrowers active at one time. That makes it a **ceiling**. | **Sourced benchmark** |
| A6 | SOM cap, mid-size lender: 0.287 crore | 2.87 million | Kissht (OnEMI Technology): "over 2.87 million active customers" at 31 Dec 2025, from its Abridged Prospectus (RHP dated 25 Apr 2026), p.2; first found quoted by MoneyFlow India (see docs/09). | **Sourced benchmark** |
| A7 | One borrower = one household | — | Lenders count people; HCES counts households. If two members of a household borrow, the lender's 1.19 crore borrowers cover fewer households, so the household SOM would be a little smaller. We can't measure this. | **Simplification** |

Context number (not used in the maths): in FY25, digital-first NBFCs sanctioned **10.9 crore** personal loans worth ₹1,06,548 crore, an average of **₹9,786** a loan; they did 74% of all personal loans by count but only 12% by value (FACE, from CRIF High Mark bureau data). That's the same order of size as our 10.5 crore ₹1,000 SAM. It counts loans, not households (one household can take several loans a year), so it's a sense check, not a validation. A ₹9,786 loan over 12 months is roughly a ₹1,000 EMI, which is why ₹1,000 is our headline price point. (Tenure and interest rate aren't in the FACE report; this sentence is illustrative only.)

## What we did, step by step
1. **Joined the two input files** (household features and segments) on the three household ID columns. All 2,61,953 households matched one-to-one. We also checked that free cash in this file equals free cash in `data/hh_free_cash.csv` for every household.
2. **For every EMI** (₹500, ₹750, ₹1,000, ₹1,500, ₹2,000, ₹2,500, ₹3,000, ₹4,000, ₹5,000), **every scenario** (2 essentials lists × 2 buffers) and **every segment**, we marked each household in or out of TAM, "online" and SAM. That's 763 yes/no columns.
3. **Weighted counts.** Each "yes" counts as the household's weight (Multiplier ÷ 100), so the total is real Indian households.
4. **Bootstrap, 1,000 re-draws.** As in Step 3, we re-drew whole villages and urban blocks (14,827 of them: 8,684 rural, 6,143 urban) with replacement, separately for rural and urban, and recounted everything each time. The middle 95% of the 1,000 answers is the range. A shortcut made this take 5 seconds instead of 30 minutes: we first added up each village's weighted counts once, so each re-draw is just a sum of village totals. 
5. **SOM** = the smaller of SAM and the lender benchmark.
6. **Charts and Excel check** (`src/15_step5_charts.py`, `src/16_make_step5_excel_check.py`). Every Excel formula was recalculated in a separate spreadsheet program, and all rows say YES.

## Why it was done this way
- **Thresholds from the household's own budget, not a rule of thumb.** "EMI ≤ free cash" needs no outside number, which follows the project rule "never invent numbers". The 50% stress case is the only borrowed number, and it's labelled.
- **SAM from survey answers, not industry penetration rates.** Using "% of Indians who use digital lending" from a report would mix someone else's survey with ours. HCES asks every household about internet use and online purchases, so we filter the same households we sized.
- **SOM as a cap, not a made-up share.** A typical deck says "we'll capture 5%". That 5% is invented. We use what real lenders have achieved, which anyone can check.
- **Households, not loans.** An EMI is paid from the household budget (Step 2), so the market is counted in households.

## Alternatives considered
| Option | Why not (or not as the main method) |
|---|---|
| Size the market in rupees of loans (loan book) | Needs a loan tenure and interest rate for each EMI. The sources we found give only averages (FACE: ₹9,786 average ticket) and no tenure. We report the yearly repayment pool instead, which needs no assumption. Could be added with a sourced tenure. |
| A fixed SOM share (e.g. 5% of SAM) | It would be invented. Benchmarks from real lenders are checkable. |
| Use industry digital-lending penetration for SAM | Different survey and different unit (loans, not households). HCES answers are for the same households. |
| Exclude households by age (e.g. lenders' 21 to 60 rule) | Age rules differ by lender, and we found no single sourced rule. Possible extension. |
| Re-cluster segments in every bootstrap re-draw | Step 4 already tested segment stability (0.92 agreement). Holding segments fixed keeps segment-level numbers comparable across re-draws. |
| Bootstrap only within rural/urban vs within state × rural/urban | We matched Step 3's design (rural/urban) for consistency. Stratifying by state would make the ranges slightly narrower, so ours are the cautious version. |

## Problems and fixes
- **Memory.** The first version built one giant table of 2.6 lakh households × 763 columns (about 1–2 GB) before the bootstrap. We fixed it by adding up each village's counts column by column, which needs only a small 14,827-row table. Runtime: 5 seconds for 1,000 re-draws.
- **Excel's IF inside SUMPRODUCT.** Older Excel versions need IF inside SUMPRODUCT to be entered as an array formula. The Calculator switches between lists with multiplication instead (`main×(B4="main") + broad×(B4<>"main")`), which works in every version.
- **SOM looks flat on the chart.** That's expected: the benchmark lender's size (1.19 crore) is below SAM at every price up to ₹5,000. So SOM is limited by the lender's scale, not by affordability. The interesting number is **SOM as a % of SAM**, which climbs from 10% to 62% as the EMI rises.
- **Lender data are counts of people over time.** Moneyview's figure is cumulative. We call it a ceiling, not a typical active book.
- **Kissht figure first found in a secondary source.** It was then confirmed in Kissht's Abridged Prospectus (docs/09).

## Files created
- `src/14_tam_sam_som.py` (about 5 seconds): all funnels, scenarios, segments and the bootstrap.
- `outputs/step5_emi_price_table_central.csv`: **the price table above (headline file for the memo)**.
- `outputs/step5_funnel_all_scenarios.csv`: every level × EMI × scenario × segment, with ranges.
- `outputs/step5_scenario_grid_crore_hh.csv`, `outputs/step5_price_table_by_segment_pct.csv`, `outputs/step5_price_table_by_segment_crore_hh.csv`, `outputs/step5_bootstrap_draws_central.csv`, `outputs/step5_run_log.txt`.
- `src/15_step5_charts.py` → `step5_chart1_demand_curve.png`, `step5_chart2_funnel.png`, `step5_chart3_scenarios.png`, `step5_chart4_sam_by_segment.png`.
- `src/16_make_step5_excel_check.py` → `outputs/step5_excel_check.xlsx` (built locally from the household data; not shared) (about 11 MB).

## Sources
- Data: MoSPI HCES 2023-24 unit-level data (docs/02); features and segments from Step 4 (docs/07).
- RBI, Master Direction: Regulatory Framework for Microfinance Loans, 2022 (para 5.1, 50% of monthly household income): https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12256&Mode=0
- Moneyview Limited, Audit Committee resolution approving KPIs for the RHP, 20 Sep 2026 (monetized users 11.90 million at 30 Jun 2026): https://moneyview.in/images/AC-Resolution-Approving-the-KPIs-Disclosed-in-RHP.pdf
- MoneyFlow India, "Kissht (OnEMI Technology Solutions)", quoting the DRHP (2.87 million active customers, 9M FY26): https://moneyflowindia.substack.com/p/moneyflow-india-deep-dive-2-kissht
- FACE, "FinTech Personal Loans Apr 18 to Mar 25" (CRIF High Mark data; FY25 10.9 crore loans, ₹1,06,548 crore, average ₹9,786; 74% of volume): https://faceofindia.org/wp-content/uploads/2025/07/Fintech-Personal-Loans_Mar-2025.pdf
- CRIF High Mark, "How India Lends", Feb 2026 (context only: 1,303 lakh active personal loans, Dec 2025): https://www.crifscore.com/media/6260/how-india-lends-feb-2026.pdf
