# Indian Household Credit Capacity

**Who can afford a ₹X monthly EMI? Sizing India's market for small-ticket digital loans.**

A bottom-up market sizing built from **2,61,953 real household budgets** in MoSPI's Household Consumption Expenditure Survey (HCES) 2023-24. Instead of starting from a top-down industry number, it asks each surveyed household one question: after paying for essentials, is there enough left for a ₹X monthly EMI? It then scales the answer to India's 29.17 crore households with the survey's weights.

**One-page memo:** [`outputs/final/memo_one_page.pdf`](outputs/final/memo_one_page.pdf) (Markdown copy: [`memo_one_page.md`](outputs/final/memo_one_page.md))

![Who can afford each EMI](outputs/final/final_chart1_demand_curve.png)

## Headline results (central case)

| Monthly EMI | TAM: free cash covers it | SAM: also pays online and earns | SAM range across assumption scenarios | Yearly repayment pool of SAM |
|---|---|---|---|---|
| ₹1,000 | **21.1 crore households (72%)** | **10.5 crore (36%)** | 7.3 to 12.2 crore | ₹1.26 lakh crore |
| ₹2,000 | 12.5 crore (43%) | 7.3 crore (25%) | 3.0 to 12.1 crore | ₹1.76 lakh crore |
| ₹2,500 | 9.5 crore (32%) | 5.9 crore (20%) | | ₹1.78 lakh crore (peak) |

- **SOM:** one large digital lender's borrower base (Moneyview, 11.90 million cumulative) is 11% of the ₹1,000 SAM. It's a ceiling, not a forecast.
- **Sampling error is small** (95% range ±1.3% on the ₹1,000 TAM, from a 1,000-draw cluster bootstrap). **Assumptions matter far more:** which spending counts as essential, and how much of free cash a household would commit, move the ₹1,000 TAM from 12.5 to 28.6 crore. So results are shown as scenarios side by side.
- **Two segments are the core market:** urban salaried and rural farm and business families are 68% of the ₹1,000 SAM. Rural labour families are the next frontier: 64% can afford ₹1,000 but only 14% also pay online and earn.

## What this means for a digital lender

1. **Price the core product at ₹1,000 to ₹2,500 a month.** The yearly repayment pool is almost flat from ₹2,000 to ₹3,000 (₹1.76 to 1.78 lakh crore) and peaks at ₹2,500. ₹1,000 matches today's average fintech personal loan (₹9,786 in FY25) repaid over about a year.
2. **Digital reach limits growth more than money does.** Only half of the households that can afford ₹1,000 already pay online and earn. Under the generous essentials list, SAM stops growing at about 12.2 crore. Better onboarding and distribution add more borrowers than cheaper credit.
3. **Win urban salaried and rural farm and business families first.** Together they are 68% of the ₹1,000 SAM.
4. **Rural labour families are the next market to build.** 64% can afford ₹1,000 but only 14% also pay online and earn (about 20% buy or pay online at all). Reaching them is a distribution problem, such as assisted onboarding or UPI-first journeys, not an affordability problem.
5. **Treat demand above ₹3,000 with care.** It is mostly one segment (S6), and much of that segment's room is a large purchase it has already made.

Every number above is read from files in `outputs/` by code. `outputs/final/memo_number_trace.csv` lists each memo number with the file and column it came from.

## How it was built (six steps)

| Step | What | Method | Note |
|---|---|---|---|
| 0 | Download and check the data | Row and column counts of all 15 files against MoSPI's data dictionary | [docs/02](docs/02_step0_download_hces_data.md), [docs/03](docs/03_step0b_unpack_and_completeness_check.md) |
| 1 | Prove the data is read correctly | Rebuilt MPCE with survey weights; matches MoSPI's press note within 0.2% on every published average | [docs/04](docs/04_step1_validation_against_mospi.md) |
| 2 | Free cash after essentials | Each household's spending minus its own essentials, two essentials lists | [docs/05](docs/05_step2_free_cash_after_essentials.md) |
| 3 | Engel curves | Weighted quantile regression (p10 to p90), own solver tested against statsmodels; cluster bootstrap | [docs/06](docs/06_step3_engel_curves_quantile_regression.md) |
| 4 | Household segments | Weighted k-prototypes, k = 6, own solver tested against `kmodes`; stability 0.92 | [docs/07](docs/07_step4_household_segmentation_kprototypes.md) |
| 5 | TAM, SAM, SOM and EMI price table | Survey-weighted counts, 1,000-draw cluster bootstrap, four assumption scenarios, real lender benchmarks | [docs/08](docs/08_step5_tam_sam_som_and_emi_price_table.md) |
| 6 | Memo, README, final charts | Pitch-book industry page generated from the outputs, with a number trace and an Excel check | [docs/09](docs/09_step6_memo_readme_final_charts.md) |

A one-page summary of the method is in [`docs/methodology.md`](docs/methodology.md). Every choice, with the options considered and why, is in [`docs/decision_log.md`](docs/decision_log.md).

## Definitions

- **Free cash** = a household's monthly spending minus its own spending on essentials. Central ("broad") list: food, fuel and light, rent paid, education, medical, toiletries and household consumables, travel, phone and other services, consumer taxes, clothing and footwear. Upper bound ("main") list: the first five only.
- **TAM** = households whose free cash is at least the EMI.
- **SAM** = TAM households that bought or paid for something online in the last year and have an earning activity (both answered in the same survey).
- **SOM** = the smaller of SAM and a real lender's disclosed borrower count (Moneyview 11.90 million cumulative, Jun 2026; Kissht 2.87 million active, Dec 2025, from its IPO prospectus).

## Folder layout

```
indian-household-credit-capacity/
  raw/        MoSPI files exactly as downloaded (not shared: see "Reproduce it" below)
  data/       household-level files built by the scripts (not shared: unit-level data)
  src/        all scripts, numbered in run order
  outputs/    tables (.csv), charts (.png), Excel checks (.xlsx)
  outputs/final/  memo (PDF and Markdown), final charts, number trace
  docs/       methodology, a note for every step, decision log
  tests/      solver tests and output checks (run without the survey data)
```

## Reproduce it

1. **Data.** Register at [microdata.gov.in](https://microdata.gov.in/NADA/index.php/catalog/237), request HCES 2023-24 (catalog 237) and download the CSV zip and documentation into `raw/` as described in [docs/02](docs/02_step0_download_hces_data.md). The unit-level files are released under MoSPI's terms of use (see the rider for users of unit-level data in `raw/documentation/`), so they aren't included here.
2. **Python 3** with the packages in `requirements.txt` (`pip install -r requirements.txt`). No statistics or clustering package is needed: the quantile-regression (`src/wqr.py`) and k-prototypes (`src/kproto.py`) solvers are written in numpy and tested against the standard packages.
3. **Run the scripts in number order** from the project folder, for example `python3 src/01_build_mpce_and_validate.py`. Most take seconds. Two are long: `src/06b_bootstrap.py` (about 30 minutes) and `src/10_choose_k.py` (about 20 minutes). Random seeds are fixed, so a re-run gives the same numbers.
4. **Step 6 only** (memo, charts and checks from existing outputs, a few seconds):
   ```
   python3 src/17_step6_final_charts.py
   python3 src/18_step6_memo.py
   python3 src/19_make_step6_excel_check.py
   ```
5. **Tests** (no survey data needed, about a second): `python3 -m pytest`. They check both solvers on synthetic data, rebuild the memo from `outputs/` and confirm every number still traces, check the price table is internally consistent, and confirm no household-level file is in the repository.

## Checks you can do in Excel

`outputs/step6_excel_check.xlsx` recomputes all 22 headline numbers in the memo from the Step 4-5 output tables with SUMIFS and INDEX/MATCH formulas next to Python's answer, and `outputs/step3_excel_check.xlsx` rebuilds the Engel-curve calculator. The Step 1, 2, 4 and 5 checks recompute from all 2,61,953 household rows, so they contain unit-level survey data and are not included; scripts `03`, `05`, `13` and `16` rebuild them once you have downloaded the data.

## Limitations

- **Spending, not income.** HCES doesn't ask about income or savings, so free cash is a cautious stand-in for room to repay.
- **Existing loans aren't netted out.** HCES has no question on loan repayments, so free cash is before any EMI a household already pays.
- **Durables are lumpy.** A year's purchases (a phone, a bike) are spread across months, which inflates free cash for households that bought one; most visible in segment S6.
- **SOM benchmarks count people over time.** Treated as ceilings, with one borrower counted as one household.
- **SAM filters are survey answers** (online purchases, earning activity) that haven't been checked against a MoSPI table.
- **A 2023-24 snapshot.** Household counts are for the survey year and aren't projected forward, while the lender benchmarks are from 2025-26. Incomes and digital payments have grown since, so the SAM is probably larger today.
- **Loan book not estimated.** Converting EMIs to loan value needs tenure and interest rates with no single public source; the yearly repayment pool is reported instead.

## Tools

Python (numpy, pandas, matplotlib, openpyxl, reportlab, pytest) for the analysis, charts and tests; Excel for independent checks of the headline numbers.

## Sources

- MoSPI, HCES 2023-24 unit-level data (microdata.gov.in, catalog 237); press notes of 27 Dec 2024 and 30 Jan 2025.
- RBI, Master Direction: Regulatory Framework for Microfinance Loans, 2022 (50% repayment cap; used by analogy in the stress scenario).
- Moneyview Ltd, Audit Committee resolution approving KPIs for the RHP, 20 Sep 2026.
- OnEMI Technology Solutions Ltd (Kissht), Abridged Prospectus accompanying the RHP dated 25 Apr 2026.
- FACE, FinTech Personal Loans Apr 18 to Mar 25 (CRIF High Mark data).
- Full links in [docs/08](docs/08_step5_tam_sam_som_and_emi_price_table.md) and [docs/09](docs/09_step6_memo_readme_final_charts.md).

## Licence

Code and the author's own text and charts: MIT (see `LICENSE`). MoSPI's unit-level data is not included and remains under MoSPI's terms of use.
