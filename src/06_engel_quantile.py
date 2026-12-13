"""
Step 3: Engel curves with survey-weighted quantile regression.

Model (Working-Leser Engel curve, the standard form in the literature), fitted separately
for rural and urban households:
    share_i = a + b * ln(MPCE_i) + c * ln(household size_i)
  share = food / total spending              (classic Engel curve, Engel's law check)
          broad essentials / total spending  (central case for the EMI question, decision 9)
          main essentials / total spending   (sensitivity)
Quantiles tau = 0.10, 0.25, 0.50, 0.75, 0.90, plus weighted least squares (the "average" line).
Weights: MoSPI multiplier / 100 (decision 4). Solver: src/wqr.py (numpy only, checked against
an exact linear-programming solver). Uncertainty: cluster bootstrap over first-stage units (FSUs,
the villages/blocks the survey samples), re-drawing FSUs separately for rural and urban.
Usage: python3 src/06_engel_quantile.py [ROOT]   (bootstrap ranges: src/06b_bootstrap.py)
"""
import sys, pathlib, time, json
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wqr import rq, wls
OUT = ROOT / "outputs"
TAUS = [0.10, 0.25, 0.50, 0.75, 0.90]
SHARES = {"food_share": "food", "ess_broad_share": "essentials_broad", "ess_main_share": "essentials_main"}

hh = pd.read_csv(ROOT / "data/hh_free_cash.csv", dtype={"FSU_Serial_No": str, "Sector": str, "State": str},
                 usecols=["FSU_Serial_No", "Sector", "Area", "State", "w", "P_F", "MPCE", "TE",
                          "food", "essentials_main", "essentials_broad", "free_cash_broad", "durables"])
n0 = len(hh)
hh = hh[(hh.TE > 0) & (hh.P_F > 0)].copy()
print(f"households: {n0}, used: {len(hh)} (dropped {n0-len(hh)} with zero spending or size)")
for k, v in SHARES.items():
    hh[k] = hh[v] / hh.TE
hh["lnM"] = np.log(hh.MPCE); hh["lnN"] = np.log(hh.P_F)
# robustness: budget without durables (durables are lumpy one-off purchases that inflate total spending)
hh["TE_nd"] = hh.TE - hh.durables
for k, v in SHARES.items():
    hh[k + "_nd"] = hh[v] / hh.TE_nd
hh["lnM_nd"] = np.log(hh.TE_nd / hh.P_F)

def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = (np.cumsum(w) - 0.5 * w) / w.sum()
    return np.interp(q, c, x)

def design(d, extra=None):
    cols = [np.ones(len(d)), d.lnM.values, d.lnN.values]
    if extra == "quad":
        cols.append(d.lnM.values ** 2)
    X = np.column_stack(cols)
    if extra == "state":
        X = np.column_stack([X, pd.get_dummies(d.State, drop_first=True, dtype=float).values])
    return X

rows, refs, checks, robust, boot = [], {}, [], [], []
t0 = time.time()
for area in ["Rural", "Urban"]:
    d = hh[hh.Area == area]
    X, w = design(d), d.w.values
    ref_M, ref_N = wq(d.MPCE, d.w * d.P_F, 0.5), wq(d.P_F, d.w, 0.5)   # median person's MPCE, median hh size
    refs[area] = {"median_MPCE": round(float(ref_M), 1), "median_hh_size": float(ref_N),
                  "households": int(len(d)), "households_crore": round(float(w.sum() / 1e7), 2)}
    xref = np.array([1, np.log(ref_M), np.log(ref_N)])
    for y in SHARES:
        yv = d[y].values
        for tau in TAUS + ["OLS"]:
            b = wls(X, yv, w) if tau == "OLS" else rq(X, yv, tau, w)
            s_ref = float(xref @ b)
            rows.append({"area": area, "share": y, "tau": tau, "a_const": b[0], "b_lnMPCE": b[1],
                         "c_lnHHsize": b[2], "pred_share_at_median_hh": s_ref,
                         "budget_elasticity_at_median_hh": 1 + b[1] / s_ref})
            if tau != "OLS":   # check: weighted share of households below the fitted line should be ~ tau
                below = np.sum(w * (yv < X @ b)) / w.sum()
                checks.append({"area": area, "share": y, "tau": tau, "share_of_households_below_line": below})
        # robustness, median only
        for spec in ["quad", "state", "nondur"]:
            if spec == "nondur":
                Xs = np.column_stack([np.ones(len(d)), d.lnM_nd.values, d.lnN.values])
                b = rq(Xs, d[y + "_nd"].values, 0.5, w)
            else:
                Xs = design(d, spec); b = rq(Xs, yv, 0.5, w)
            slope = b[1] + (2 * b[3] * np.log(ref_M) if spec == "quad" else 0)
            robust.append({"area": area, "share": y, "spec": {"quad": "+ ln(MPCE) squared",
                           "state": "+ state fixed effects",
                           "nondur": "budget excludes durables"}[spec], "slope_at_median_MPCE": slope})
    print(area, "fits done", round(time.time() - t0), "s")

coef = pd.DataFrame(rows)
base = coef[coef.tau == 0.5].set_index(["area", "share"]).b_lnMPCE
rob = pd.DataFrame(robust); rob["baseline_slope"] = [base[(r.area, r.share)] for r in rob.itertuples()]
coef.to_csv(OUT / "step3_engel_coefficients.csv", index=False)
pd.DataFrame(checks).to_csv(OUT / "step3_check_share_below_line.csv", index=False)
rob.to_csv(OUT / "step3_robustness_median_slope.csv", index=False)
json.dump(refs, open(OUT / "step3_reference_household.json", "w"), indent=1)

# ---- fit check: 20 spending bins, observed weighted quantile vs model prediction -------------
fit = []
for area in ["Rural", "Urban"]:
    d = hh[hh.Area == area].copy()
    edges = wq(d.MPCE, d.w * d.P_F, np.linspace(0, 1, 21)); edges[0], edges[-1] = -np.inf, np.inf
    d["bin"] = pd.cut(d.MPCE, edges, labels=range(1, 21))
    for bn, g in d.groupby("bin", observed=True):
        m, nsz = wq(g.MPCE, g.w * g.P_F, 0.5), wq(g.P_F, g.w, 0.5)
        for y in SHARES:
            for tau in TAUS:
                b = coef[(coef.area == area) & (coef.share == y) & (coef.tau == tau)].iloc[0]
                fit.append({"area": area, "share": y, "bin": int(bn), "median_MPCE": m, "median_size": nsz,
                            "tau": tau, "observed": wq(g[y], g.w, tau),
                            "predicted": b.a_const + b.b_lnMPCE * np.log(m) + b.c_lnHHsize * np.log(nsz)})
fit = pd.DataFrame(fit); fit["gap_pp"] = 100 * (fit.predicted - fit.observed)
fit.to_csv(OUT / "step3_fit_check_by_bin.csv", index=False)

# ---- bridge to Step 5: free cash by spending level at each quantile (broad central, main sensitivity)
# spending levels = actual percentiles of people's MPCE in each area (no made-up round numbers,
# and no extrapolation beyond where the data are)
PCTS = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]
br = []
for area in ["Rural", "Urban"]:
    N = refs[area]["median_hh_size"]
    d = hh[hh.Area == area]
    g = [round(float(v)) for v in wq(d.MPCE, d.w * d.P_F, PCTS)]
    for y, basket in [("ess_broad_share", "broad (central)"), ("ess_main_share", "main (sensitivity)")]:
        for pc, M in zip(PCTS, g):
            r = {"area": area, "basket": basket, "MPCE_percentile": f"p{int(pc*100)}", "MPCE": M, "hh_size": N, "hh_monthly_spending": M * N}
            for tau in TAUS:
                b = coef[(coef.area == area) & (coef.share == y) & (coef.tau == tau)].iloc[0]
                s = min(b.a_const + b.b_lnMPCE * np.log(M) + b.c_lnHHsize * np.log(N), 1.0)
                # high essentials-share quantile = low free cash: tau 0.90 -> 10th percentile of free cash
                r[f"free_cash_if_essentials_at_p{int(tau*100)}"] = round(M * N * (1 - s))
            br.append(r)
pd.DataFrame(br).to_csv(OUT / "step3_free_cash_by_spending_level.csv", index=False)
print("done in", round(time.time() - t0), "s")
