"""
Step 4b: how many segments? Tries k = 2..10 and records, for each k:
  - weighted cost (total distance of households to their segment centre): the "elbow"
  - average silhouette on a 5,000-household sample drawn in proportion to survey weight
    (how much closer a household is to its own segment than to the next one; -1 to 1)
  - stability: re-draw whole villages/urban blocks (FSUs) with replacement 10 times, re-fit,
    assign every household to the new centres and compare with the full-data segments
    (adjusted Rand index: 1 = identical grouping, 0 = no better than chance)
  - size of the smallest segment (share of households)
Then, at every k, sensitivity of the grouping to gamma (0.25 / 1.0 vs 0.5) and to using the
main essentials list instead of the broad one.
Slow (about 30-40 minutes), so it runs as a separate batch job, like the Step 3 bootstrap.
Fixed seeds, so a re-run gives the same numbers.
"""
import sys, pathlib, json
from multiprocessing import Pool
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import kproto as kp

NUM = ["ln_mpce", "ess_share_broad", "ln_hhsize", "internet_share"]
CAT = ["sector_label", "livelihood", "two_wheeler"]
GAMMA = 0.5
KS = range(2, 11)
B = 10

df = pd.read_csv(ROOT / "data/hh_segment_features.csv", dtype={"FSU_Serial_No": str},
                 usecols=["FSU_Serial_No", "w", "ess_share_main"] + NUM + CAT)
w = df.w.values
Xn, _, _ = kp.wstandardise(df[NUM].values, w)
Xc = np.stack([pd.Categorical(df[c]).codes for c in CAT], 1).astype(int)
Xn_main, _, _ = kp.wstandardise(df[["ln_mpce", "ess_share_main", "ln_hhsize", "internet_share"]].values, w)
fsu_codes, fsu = np.unique(df.FSU_Serial_No.values, return_inverse=True)
members = [np.flatnonzero(fsu == f) for f in range(len(fsu_codes))]
rs = np.random.default_rng(7)
sil_idx = rs.choice(len(w), 5000, replace=False, p=w / w.sum())


def full(k):
    r = kp.fit(Xn, Xc, w, k, GAMMA, n_init=5, seed=100 + k)
    sil = kp.silhouette(Xn[sil_idx], Xc[sil_idx], r["labels"][sil_idx], GAMMA)
    sizes = np.bincount(r["labels"], weights=w, minlength=k) / w.sum()
    sens = {}
    for g in (0.25, 1.0):
        rg = kp.fit(Xn, Xc, w, k, g, n_init=5, seed=100 + k)
        sens[f"ari_gamma_{g}"] = kp.adjusted_rand(r["labels"], rg["labels"], w)
    rm = kp.fit(Xn_main, Xc, w, k, GAMMA, n_init=5, seed=100 + k)
    sens["ari_main_basket"] = kp.adjusted_rand(r["labels"], rm["labels"], w)
    return k, r, sil, sizes, sens


def boot(args):
    k, b, Cn, Cc, lab = args
    rng = np.random.default_rng(1000 * k + b)
    pick = rng.integers(0, len(members), len(members))
    idx = np.concatenate([members[i] for i in pick])
    rb = kp.fit(Xn[idx], Xc[idx], w[idx], k, GAMMA, n_init=3, seed=b)
    lb = kp.assign(Xn, Xc, rb["Cn"], rb["Cc"], GAMMA)
    return k, b, kp.adjusted_rand(lab, lb, w)


if __name__ == "__main__":
    with Pool(4) as pool:
        res = pool.map(full, KS)
        rows, jobs, labs = [], [], {}
        for k, r, sil, sizes, sens in res:
            labs[k] = r["labels"]
            rows.append(dict(k=k, weighted_cost=r["cost"], silhouette=sil, smallest_segment_share=sizes.min(),
                             largest_segment_share=sizes.max(), **sens))
            jobs += [(k, b, r["Cn"], r["Cc"], r["labels"]) for b in range(B)]
        bt = pool.map(boot, jobs)
    bt = pd.DataFrame(bt, columns=["k", "draw", "ari_vs_full"])
    out = pd.DataFrame(rows).merge(bt.groupby("k").ari_vs_full.agg(stability_mean="mean", stability_min="min").reset_index())
    out["cost_drop_vs_previous_k"] = -out.weighted_cost.pct_change()
    out.to_csv(ROOT / "outputs/step4_choose_k.csv", index=False)
    bt.to_csv(ROOT / "outputs/step4_stability_draws.csv", index=False)
    pd.set_option("display.width", 250)
    print(out.round(4).to_string(index=False))
