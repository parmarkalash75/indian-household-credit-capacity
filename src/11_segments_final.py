"""
Step 4c: final segmentation and segment profiles (under a minute).

Fits weighted k-prototypes with K segments (chosen in 10_choose_k.py) on:
  numbers   : ln(MPCE), broad essentials share, ln(household size), share of members online
  categories: rural/urban, livelihood, owns a two-wheeler
Then describes each segment with survey weights (nothing in the profile is used to build it
unless listed above), compares how well segments vs. spending groups separate free cash,
and previews the share of each segment whose broad free cash clears ₹500-₹5,000.
Outputs: data/hh_segments.csv, outputs/step4_*.csv, outputs/step4_segment_centres.json
"""
import sys, pathlib, json
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import kproto as kp

K, GAMMA, N_INIT, SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 6, 0.5, 10, 2026
NUM = ["ln_mpce", "ess_share_broad", "ln_hhsize", "internet_share"]
CAT = ["sector_label", "livelihood", "two_wheeler"]
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
EMI = [500, 1000, 2000, 3000, 5000]
# Names given after reading the profiles (outputs/step4_segment_profiles.csv); used only for labels.
NAMES = {6: {"S1": "Small, older, mostly offline", "S2": "Young urban singles", "S3": "Rural labour families",
             "S4": "Rural farm and business families", "S5": "Urban salaried families", "S6": "Light essentials, big purchases"}}

df = pd.read_csv(ROOT / "data/hh_segment_features.csv", dtype={k: str for k in KEY + ["Sector", "State"]})
w = df.w.values
Xn, mu, sd = kp.wstandardise(df[NUM].values, w)
cats = {c: pd.Categorical(df[c]) for c in CAT}
Xc = np.stack([cats[c].codes for c in CAT], 1).astype(int)
r = kp.fit(Xn, Xc, w, K, GAMMA, n_init=N_INIT, seed=SEED)
lab = r["labels"]

def wq(x, ww, q):
    o = np.argsort(x); x, ww = x[o], ww[o]; c = np.cumsum(ww) / ww.sum()
    return x[np.searchsorted(c, q)]

# order segments from lowest to highest median broad free cash, number them S1..SK
med_fc = [wq(df.free_cash_broad.values[lab == j], w[lab == j], 0.5) for j in range(K)]
order = np.argsort(med_fc); remap = np.empty(K, int); remap[order] = np.arange(K)
lab = remap[lab]; Cn = r["Cn"][order]; Cc = r["Cc"][order]
df["segment"] = [f"S{j+1}" for j in lab]
print("weighted cost:", round(r["cost"]), " iterations:", r["n_iter"])

# ---- centres in plain units ----
centres = []
for j in range(K):
    raw = Cn[j] * sd + mu
    centres.append({"segment": f"S{j+1}", "name": NAMES.get(K, {}).get(f"S{j+1}", f"S{j+1}"), "MPCE_rs": float(np.exp(raw[0])), "ess_share_broad": float(raw[1]),
                    "household_size": float(np.exp(raw[2])), "internet_share": float(raw[3]),
                    **{c: str(cats[c].categories[Cc[j, i]]) for i, c in enumerate(CAT)},
                    "standardised_numbers": [float(v) for v in Cn[j]], "category_codes": [int(v) for v in Cc[j]]})
json.dump({"K": K, "gamma": GAMMA, "numbers": NUM, "categories": CAT,
           "category_levels": {c: list(map(str, cats[c].categories)) for c in CAT},
           "weighted_mean": list(map(float, mu)), "weighted_sd": list(map(float, sd)), "centres": centres},
          open(ROOT / "outputs/step4_segment_centres.json", "w"), indent=1)

# ---- profiles ----
def prof(g):
    ww = g.w.values; tot = ww.sum()
    share = lambda m: (ww * m).sum() / tot
    out = {
        "households_crore": tot / 1e7, "share_of_households": tot / w.sum(), "sample_households": len(g),
        "rural_share": share(g.Sector.values == "1"),
        "median_MPCE": wq(g.MPCE.values, ww * g.P_F.values, 0.5),       # person-weighted, as MoSPI
        "median_household_size": wq(g.P_F.values, ww, 0.5),
        "median_monthly_spending_TE": wq(g.TE.values, ww, 0.5),
        "median_ess_share_broad": wq(g.ess_share_broad.values, ww, 0.5),
        "median_ess_share_main": wq(g.ess_share_main.values, ww, 0.5),
        "fc_broad_p10": wq(g.free_cash_broad.values, ww, 0.10), "fc_broad_p25": wq(g.free_cash_broad.values, ww, 0.25),
        "fc_broad_median": wq(g.free_cash_broad.values, ww, 0.5), "fc_broad_p75": wq(g.free_cash_broad.values, ww, 0.75),
        "fc_broad_p90": wq(g.free_cash_broad.values, ww, 0.90),
        "fc_main_median": wq(g.free_cash_main.values, ww, 0.5),
        "median_durables_share_of_spending": wq(g.durables_share.values, ww, 0.5),
        "bought_durables_worth_over_10pct_of_spending": share(g.durables_share.values > 0.10),
        "durables_share_of_broad_free_cash": (ww * g.durables).sum() / (ww * g.free_cash_broad).sum(),
        "any_internet_user": share(g.any_internet.values), "median_internet_share": wq(g.internet_share.values, ww, 0.5),
        "any_online_purchase": share(g.any_online_purchase.values), "online_payment_for_services": share(g.online_services.values),
        "owns_mobile": share(g.owns_mobile.values), "owns_two_wheeler": share(g.owns_two_wheeler.values),
        "owns_fridge": share(g.owns_fridge.values), "owns_car": share(g.owns_car.values),
        "owns_land": share(g.owns_land.fillna(0).values), "dwelling_rented": share(g.dwelling.values == "Rented"),
        "ration_card_AAY_BPL_PHH": share(g.ration_card.isin(["AAY", "BPL", "PHH"]).values),
        "head_graduate_or_above": share((g.head_education == "Graduate or above").values),
        "head_female": share(g.head_female.values), "median_head_age": wq(g.head_age.values, ww, 0.5),
    }
    for c in ["livelihood"]:
        for v in sorted(df[c].unique()):
            out[f"{c}: {v}"] = share(g[c].values == v)
    return pd.Series(out)

P = df.groupby("segment").apply(prof, include_groups=False)
P.loc["All India"] = prof(df)
P.insert(0, "name", [NAMES.get(K, {}).get(i, i) for i in P.index])
P.T.to_csv(ROOT / "outputs/step4_segment_profiles.csv")

# top states per segment (share of the segment's households)
st = (df.groupby(["segment", "State_name"]).w.sum() / df.groupby("segment").w.sum()).rename("share").reset_index()
st = st.sort_values(["segment", "share"], ascending=[True, False]).groupby("segment").head(5)
st.to_csv(ROOT / "outputs/step4_segment_top_states.csv", index=False)

# EMI preview: share of households whose free cash is at least ₹X (not the market size: Step 5)
rows = []
for seg, g in list(df.groupby("segment")) + [("All India", df)]:
    for basket in ["broad", "main"]:
        fc = g[f"free_cash_{basket}"].values
        rows.append({"segment": seg, "basket": basket, **{f"≥₹{x:,}": (g.w.values * (fc >= x)).sum() / g.w.sum() for x in EMI}})
pd.DataFrame(rows).to_csv(ROOT / "outputs/step4_emi_preview_by_segment.csv", index=False)

# ---- does segmenting beat spending alone? weighted R^2 of free cash ----
def r2(y, grp, ww):
    m = np.average(y, weights=ww); tot = (ww * (y - m) ** 2).sum()
    gm = pd.Series(ww * y).groupby(grp).sum() / pd.Series(ww).groupby(grp).sum()
    return 1 - (ww * (y - gm.reindex(grp).values) ** 2).sum() / tot
o = np.argsort(df.MPCE.values); cw = np.cumsum(w[o]) / w.sum()
spend_groups = np.empty(len(w), int); spend_groups[o] = np.minimum((cw * K).astype(int), K - 1)  # K equal-weight groups
y = df.free_cash_broad.values
pos = y > 0
cmp = pd.DataFrame([
    {"measure": "free cash (₹, broad)", "spending groups": r2(y, spend_groups, w), "segments": r2(y, lab, w)},
    {"measure": "log free cash (broad, households with free cash > 0)", "spending groups": r2(np.log(y[pos]), spend_groups[pos], w[pos]),
     "segments": r2(np.log(y[pos]), lab[pos], w[pos])},
    {"measure": "free cash per person (₹, broad)", "spending groups": r2(y / df.P_F.values, spend_groups, w),
     "segments": r2(y / df.P_F.values, lab, w)},
])
cmp.to_csv(ROOT / "outputs/step4_segments_vs_spending_groups.csv", index=False)

# household file with segment (for Step 5)
df[KEY + ["segment"]].to_csv(ROOT / "data/hh_segments.csv", index=False)

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(pd.DataFrame(centres).drop(columns=["standardised_numbers", "category_codes"]).round(3).to_string(index=False))
print(P.drop(columns="name").T.round(3).to_string())
print(st.round(3).to_string(index=False))
print(pd.DataFrame(rows).round(3).to_string(index=False))
print(cmp.round(3).to_string(index=False))
print("households with zero or negative broad free cash (left out of the log row only):", int((~pos).sum()))
