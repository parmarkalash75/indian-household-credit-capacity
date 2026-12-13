"""
Step 5: TAM / SAM / SOM for a monthly EMI of Rs X, with cluster-bootstrap ranges,
plus the EMI price-sensitivity table (overall and by segment).

Definitions (all household-level, survey-weighted, weight = MULTIPLIER/100, decision 4):
  TAM(X): households whose monthly free cash x cap >= X.
          free cash = total spending - essentials (Step 2). Basket: broad (central) or main (upper bound).
          cap = share of free cash the EMI may use: 100% (central: the EMI fits inside free cash, no
          outside number needed) or 50% (stress scenario, by analogy with RBI's 50%-of-income cap on
          total repayments for microfinance borrowers; RBI Master Direction 2022, para 5.1. NOT an RBI rule
          about free cash: flagged as an assumption).
  SAM_online(X): TAM(X) and at least one member used the internet in the last 30 days (HCES Q, Step 4).
  SAM(X): TAM(X) and the household bought or paid for something online in the last year (HCES) and has
          an earning activity (livelihood is not "No earning activity", HCES household type).
  SOM(X): min(SAM(X), B). B = scale of one established digital lender, from a public disclosure:
          B_high = 11.90 million cumulative monetised users of Moneyview at 30 Jun 2026 (company KPI
          certificate for its RHP), B_low = 2.87 million active customers of Kissht in 9M FY26 (OnEMI DRHP as
          quoted by MoneyFlow India; secondary source). Both are borrower counts, not households.
Bootstrap: re-draw FSUs (villages / urban blocks) with replacement, separately for rural and urban, as in
  Step 3 (src/06b_bootstrap.py). Segments are held fixed (re-clustering is Step 4's stability test).
Usage: python3 src/14_tam_sam_som.py [ROOT] [B=1000]   (about 1 minute)
"""
import sys, pathlib, json, time
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
NB = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
OUT = ROOT / "outputs"
EMIS = [500, 750, 1000, 1500, 2000, 2500, 3000, 4000, 5000]
BASKETS = {"broad": "free_cash_broad", "main": "free_cash_main"}
CAPS = {"100pct": 1.0, "50pct": 0.5}
SOM_BENCH = {"high": 11.90e6, "low": 2.87e6}
KEYS = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
t0 = time.time()

f = pd.read_csv(ROOT / "data/hh_segment_features.csv", dtype={"FSU_Serial_No": str, "Sample_Household_No": str},
                usecols=KEYS + ["Area", "w", "TE", "livelihood", "any_internet", "any_online_purchase",
                                "free_cash_broad", "free_cash_main"])
s = pd.read_csv(ROOT / "data/hh_segments.csv", dtype={"FSU_Serial_No": str, "Sample_Household_No": str})
hh = f.merge(s, on=KEYS, how="left", validate="1:1")
assert hh.segment.notna().all() and len(hh) == 261953
# cross-check free cash against the Step 2 main file
fc = pd.read_csv(ROOT / "data/hh_free_cash.csv", dtype={"FSU_Serial_No": str, "Sample_Household_No": str},
                 usecols=KEYS + ["free_cash_broad", "free_cash_main"])
chk = hh[KEYS + ["free_cash_broad"]].merge(fc, on=KEYS, suffixes=("", "_s2"))
assert len(chk) == len(hh) and np.allclose(chk.free_cash_broad, chk.free_cash_broad_s2)
print("households:", len(hh), " weighted (crore):", round(hh.w.sum() / 1e7, 3))

online = hh.any_internet.values == 1
sam_ok = (hh.any_online_purchase.values == 1) & (hh.livelihood.values != "No earning activity")
segs = sorted(hh.segment.unique())

# Build indicator columns: one per (basket, cap, level, X) overall, and per segment for every scenario
cols, names = [], []
for bk, col in BASKETS.items():
    for ck, cap in CAPS.items():
        room = hh[col].values * cap
        for X in EMIS:
            tam = room >= X
            for lvl, m in [("TAM", tam), ("SAM_online", tam & online), ("SAM", tam & sam_ok)]:
                cols.append(m); names.append((bk, ck, lvl, X, "All"))
                for sg in segs:
                    cols.append(m & (hh.segment.values == sg)); names.append((bk, ck, lvl, X, sg))
cols.append(np.ones(len(hh), bool)); names.append(("all", "-", "Households", 0, "All"))
for sg in segs:
    cols.append(hh.segment.values == sg); names.append(("all", "-", "Households", 0, sg))
print("indicator columns:", len(cols))

# Collapse to FSU totals per area (weighted counts); each bootstrap draw is then counts x FSU totals
w = hh.w.values.astype(np.float64)
point = np.array([w[c].sum() for c in cols])
rng = np.random.default_rng(20261207)
area_tot = []
for area in ["Rural", "Urban"]:
    m = hh.Area.values == area
    codes, idx = np.unique(hh.FSU_Serial_No.values[m], return_inverse=True)
    wm = w[m]
    T = np.column_stack([np.bincount(idx, weights=wm * c[m], minlength=len(codes)) for c in cols])
    area_tot.append((len(codes), T))
assert np.allclose(area_tot[0][1].sum(0) + area_tot[1][1].sum(0), point)
B = np.zeros((NB, len(cols)))
for nf, T in area_tot:
    C = np.stack([np.bincount(rng.integers(0, nf, nf), minlength=nf) for _ in range(NB)]).astype(np.float64)
    B += C @ T
print("bootstrap", NB, "draws in", round(time.time() - t0), "s")

idx = pd.MultiIndex.from_tuples(names, names=["basket", "cap", "level", "emi", "segment"])
lo, hi = np.percentile(B, 2.5, axis=0), np.percentile(B, 97.5, axis=0)
res = pd.DataFrame({"households": point, "lo95": lo, "hi95": hi}, index=idx).reset_index()
tot = res[res.level == "Households"].set_index("segment").households
res["share_of_households"] = res.apply(lambda r: r.households / tot[r.segment], axis=1)
# bootstrap range of the share too
shareB = B / np.column_stack([B[:, names.index(("all", "-", "Households", 0, n[4]))] for n in names])
res["share_lo95"], res["share_hi95"] = np.percentile(shareB, 2.5, 0), np.percentile(shareB, 97.5, 0)
res = res[res.level != "Households"].copy()
# SOM
sam = res[res.level == "SAM"].copy()
for bn, bv in SOM_BENCH.items():
    x = sam.copy(); x["level"] = f"SOM_{bn}"
    for c in ["households", "lo95", "hi95"]:
        x[c] = np.minimum(sam[c], bv)
    x.loc[x.segment != "All", ["households", "lo95", "hi95"]] = np.nan  # SOM is a lender-level number
    x["share_of_households"] = x.households / tot["All"]; x["share_lo95"] = x.lo95 / tot["All"]; x["share_hi95"] = x.hi95 / tot["All"]
    res = pd.concat([res, x[x.segment == "All"]])
res["annual_emi_capacity_rs_crore"] = res.households * res.emi * 12 / 1e7
res.to_csv(OUT / "step5_funnel_all_scenarios.csv", index=False)

# ---------- headline tables ----------
def fmt(r):  # crore households with range
    return f"{r.households/1e7:.2f} ({r.lo95/1e7:.2f}-{r.hi95/1e7:.2f})"
cen = res[(res.basket == "broad") & (res.cap == "100pct") & (res.segment == "All")]
pt = cen.pivot_table(index="emi", columns="level", values=["households", "lo95", "hi95", "share_of_households"])
price = pd.DataFrame({"emi_rs": EMIS})
for lvl in ["TAM", "SAM_online", "SAM", "SOM_high", "SOM_low"]:
    d = cen[cen.level == lvl].set_index("emi")
    price[f"{lvl}_crore_hh"] = (d.households / 1e7).round(3).values
    price[f"{lvl}_lo95"] = (d.lo95 / 1e7).round(3).values
    price[f"{lvl}_hi95"] = (d.hi95 / 1e7).round(3).values
    price[f"{lvl}_pct_of_all_hh"] = (100 * d.share_of_households).round(1).values
price["SAM_annual_emi_capacity_rs_crore"] = (cen[cen.level == "SAM"].set_index("emi").annual_emi_capacity_rs_crore).round(0).values
price["SOM_high_pct_of_SAM"] = (100 * price.SOM_high_crore_hh / price.SAM_crore_hh).round(1)
price["SOM_low_pct_of_SAM"] = (100 * price.SOM_low_crore_hh / price.SAM_crore_hh).round(1)
price.to_csv(OUT / "step5_emi_price_table_central.csv", index=False)

# scenario grid at each EMI (TAM and SAM, % of all households)
grid = res[(res.segment == "All") & res.level.isin(["TAM", "SAM"])].copy()
grid["scenario"] = grid.basket + " basket, EMI <= " + grid.cap.str.replace("pct", "%") + " of free cash"
g = grid.pivot_table(index=["level", "scenario"], columns="emi", values="households") / 1e7
g.round(2).to_csv(OUT / "step5_scenario_grid_crore_hh.csv")

# by segment (central)
sg = res[(res.basket == "broad") & (res.cap == "100pct") & (res.segment != "All") & res.level.isin(["TAM", "SAM"])]
seg_tab = sg.pivot_table(index=["segment", "level"], columns="emi", values="share_of_households")
(100 * seg_tab).round(1).to_csv(OUT / "step5_price_table_by_segment_pct.csv")
seg_n = sg.pivot_table(index=["segment", "level"], columns="emi", values="households") / 1e7
seg_n.round(3).to_csv(OUT / "step5_price_table_by_segment_crore_hh.csv")

# RBI 50%-of-income check, with total spending as the income proxy (spending <= income for most households)
for X in [1000, 2000, 5000]:
    m = (hh.free_cash_broad.values >= X)
    bind = m & (X > 0.5 * hh.TE.values)
    print(f"EMI {X}: TAM households where 50% of total spending < EMI (RBI cap would bind): {w[bind].sum()/w[m].sum():.4%}")

pd.DataFrame(B[:, [names.index(n) for n in names if n[4] == "All" and n[0] in ("broad", "all") and n[1] in ("100pct", "-")]],
             columns=["|".join(map(str, n)) for n in names if n[4] == "All" and n[0] in ("broad", "all") and n[1] in ("100pct", "-")]
             ).round(0).to_csv(OUT / "step5_bootstrap_draws_central.csv", index=False)
print(price[["emi_rs", "TAM_crore_hh", "TAM_lo95", "TAM_hi95", "TAM_pct_of_all_hh", "SAM_online_crore_hh",
             "SAM_crore_hh", "SAM_lo95", "SAM_hi95", "SAM_pct_of_all_hh", "SOM_high_crore_hh", "SOM_high_pct_of_SAM",
             "SOM_low_pct_of_SAM", "SAM_annual_emi_capacity_rs_crore"]].to_string(index=False))
print(g.round(2).to_string())
print((100 * seg_tab).round(1).to_string())
print("done in", round(time.time() - t0), "s")
