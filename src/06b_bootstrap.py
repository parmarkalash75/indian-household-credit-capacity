"""
Step 3b: cluster bootstrap for the Engel-curve slopes (uncertainty ranges).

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
Usage: python3 src/06b_bootstrap.py [ROOT] [n_bootstrap, default 100]. Takes ~30 min.
"""
import sys, pathlib, time, json
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
B = int(sys.argv[2]) if len(sys.argv) > 2 else 100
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

boot = []
t0 = time.time()
if B:
    rng = np.random.default_rng(20261206)
    for area in ["Rural", "Urban"]:
        d = hh[hh.Area == area]
        fsu_codes, fsu_idx = np.unique(d.FSU_Serial_No.values, return_inverse=True)
        X0, w0 = design(d), d.w.values
        for rep in range(B):
            cnt = np.bincount(rng.integers(0, len(fsu_codes), len(fsu_codes)), minlength=len(fsu_codes))
            mult = cnt[fsu_idx]; keep = mult > 0
            X, w = X0[keep], (w0 * mult)[keep]
            for y in SHARES:
                yv = d[y].values[keep]
                for tau in TAUS + ["OLS"]:
                    b = wls(X, yv, w) if tau == "OLS" else rq(X, yv, tau, w)
                    boot.append({"area": area, "share": y, "tau": tau, "rep": rep, "b_lnMPCE": b[1], "c_lnHHsize": b[2]})
        print(area, "bootstrap done", round(time.time() - t0), "s")
    bt = pd.DataFrame(boot); bt.to_csv(OUT / "step3_bootstrap_draws.csv", index=False)
    bt["tau"] = bt.tau.astype(str)
    ci = bt.groupby(["area", "share", "tau"]).b_lnMPCE.agg(
        b_se="std", b_ci95_lo=lambda s: s.quantile(0.025), b_ci95_hi=lambda s: s.quantile(0.975)).reset_index()
    ci.to_csv(OUT / "step3_bootstrap_ci.csv", index=False)
print("done in", round(time.time() - t0), "s")
