"""
Step 2: each household's monthly "free cash" after essentials.

Free cash = household's total monthly spending (TE, MoSPI definition, imputed rent excluded)
            minus its own reported monthly spending on essentials.
Two essentials baskets (section codes from the questionnaire, HCES2023-24_Vol_II-2.pdf):
  MAIN  (narrow list): food (all 14 food groups) + fuel & light + actual rent paid
                             + education + medical (hospital + non-hospital)
  BROAD (stricter test)   : MAIN + toilet articles + other household consumables + conveyance
                             + consumer services (incl. phone, internet) + consumer taxes & cesses
                             + clothing + footwear
No outside threshold is used: every rupee subtracted is the household's own reported spending.
Each section is converted to 30 days and rescaled for household size exactly as in Step 1,
so the sections add back up to TE (checked below).
"""
import sys, pathlib
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
CSV = ROOT / "raw/hces_2023_24/csv"
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
import importlib; s1 = importlib.import_module("01_build_mpce_and_validate")
PERIOD = s1.PERIOD

GROUPS = {   # name -> section codes
 "food": ["129","139","159","179","169","219","239","249","199","189","269","279","289","299"],
 "fuel_light": ["349"], "rent_paid": ["529"], "education": ["409"], "medical": ["419","429"],
 "toilet_hh_consumables": ["459","479"], "conveyance": ["519"], "consumer_services": ["499"],
 "taxes_cesses": ["899"], "clothing_footwear": ["379","399"],
 "pan_tobacco_intoxicants": ["309","319","329"], "entertainment": ["439"],
 "bedding": ["389"],
 "durables": ["629","609","099","619","599","579","559","569","639","649"],
}
MAIN = ["food", "fuel_light", "rent_paid", "education", "medical"]
BROAD = MAIN + ["toilet_hh_consumables", "conveyance", "consumer_services", "taxes_cesses", "clothing_footwear"]
code2grp = {c: g for g, cs in GROUPS.items() for c in cs}

hh = pd.read_csv(ROOT / "data/hh_mpce_excl_imputed_rent.csv",
                 dtype={k: str for k in KEY + ["Sector", "State"]})
hh["State"] = hh.State.str.zfill(2)
hh = hh.set_index(KEY)

l14 = pd.read_csv(CSV / "LEVEL - 14 (Section  A1,B1  C1).csv",
                  dtype={k: str for k in KEY + ["Questionnaire_No", "ITEM_CODE"]},
                  usecols=KEY + ["Questionnaire_No", "ITEM_CODE", "VALUE_RS"])
l14["ITEM_CODE"] = l14.ITEM_CODE.str.zfill(3)
l14 = l14[l14.ITEM_CODE != "539"]                      # imputed rent excluded (decision 5)
assert set(l14.ITEM_CODE) <= set(code2grp), set(l14.ITEM_CODE) - set(code2grp)
l14["monthly"] = l14.VALUE_RS.fillna(0) * 30 / l14.ITEM_CODE.map(PERIOD)
# household-size rescaling, as in Step 1: CSQ x P_F/P_C, DGQ x P_F/P_D
j = l14.join(hh[["P_F", "P_C", "P_D"]], on=KEY)
scale = np.where(j.Questionnaire_No == "C", j.P_F / j.P_C, np.where(j.Questionnaire_No == "D", j.P_F / j.P_D, 1.0))
l14["monthly"] = j.monthly * scale
l14["grp"] = l14.ITEM_CODE.map(code2grp)
G = l14.pivot_table(index=KEY, columns="grp", values="monthly", aggfunc="sum").reindex(hh.index).fillna(0)
G = G[list(GROUPS)]
assert (G["food"] - hh["food"]).abs().max() < 0.01   # food matches Step 1
hh = hh.drop(columns="food").join(G)

gap = (G.sum(axis=1) - hh.TE).abs().max()
print(f"CHECK sections add up to total spending: max gap Rs {gap:.6f}")
assert gap < 0.01

hh["essentials_main"] = hh[MAIN].sum(axis=1)
hh["essentials_broad"] = hh[BROAD].sum(axis=1)
hh["free_cash_main"] = hh.TE - hh.essentials_main
hh["free_cash_broad"] = hh.TE - hh.essentials_broad
hh["free_cash_main_pc"] = hh.free_cash_main / hh.P_F
hh["essentials_share_main"] = hh.essentials_main / hh.TE
hh["Area"] = hh.Sector.map({"1": "Rural", "2": "Urban"})
codes = pd.read_excel(ROOT / "raw/documentation/tabulation_state_code.xlsx", dtype=str)
hh["State_name"] = hh.State.map(dict(zip(codes["st"].str.zfill(2), codes["astn"])))
print("zero/negative TE households:", int((hh.TE <= 0).sum()),
      " negative free cash (main):", int((hh.free_cash_main < 0).sum()))

def wq(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = (np.cumsum(w) - 0.5 * w) / w.sum()
    return np.interp(q, c, x)

areas = {"Rural": hh[hh.Area == "Rural"], "Urban": hh[hh.Area == "Urban"], "All India": hh}
OUT = ROOT / "outputs"

# 1) category shares vs MoSPI press note 30 Jan 2025 (shares of total spending, aggregate)
pub = {"food": (None, None), "milk 169": (8.44, 7.19), "vegetables 219": (6.03, 4.12),
       "cereals+substitutes 129,139": (4.99, None), "beverages & processed food 279,289,299": (9.84, 11.09),
       "conveyance": (7.59, 8.46), "medical": (6.83, None), "clothing, bedding & footwear 379,399,389": (6.63, None),
       "durables": (6.48, 6.87), "rent 529": (None, 6.58)}
def share(h, codes_or_grp):
    tot = (h.w * h.TE).sum()
    if codes_or_grp in GROUPS: v = h[codes_or_grp]
    else:
        cs = codes_or_grp.split()[-1].split(","); sub = l14[l14.ITEM_CODE.isin(cs)].groupby(KEY).monthly.sum()
        v = sub.reindex(h.index).fillna(0)
    return 100 * (h.w * v).sum() / tot
rows = []
for name, (pr, pu) in pub.items():
    key = name if name in GROUPS else name
    r = {"item group": name, "Rural ours %": round(share(areas["Rural"], key), 2), "Rural MoSPI %": pr,
         "Urban ours %": round(share(areas["Urban"], key), 2), "Urban MoSPI %": pu}
    rows.append(r)
sh = pd.DataFrame(rows); sh.to_csv(OUT / "step2_category_shares_vs_mospi.csv", index=False)
print("\n", sh.to_string(index=False))

# 1b) full share table of every group in our data
full = pd.DataFrame({a: {g: round(100 * (h.w * h[g]).sum() / (h.w * h.TE).sum(), 2) for g in GROUPS} for a, h in areas.items()})
full.loc["ESSENTIALS MAIN"] = [round(100 * (h.w * h.essentials_main).sum() / (h.w * h.TE).sum(), 2) for h in areas.values()]
full.loc["ESSENTIALS BROAD"] = [round(100 * (h.w * h.essentials_broad).sum() / (h.w * h.TE).sum(), 2) for h in areas.values()]
full.to_csv(OUT / "step2_spending_shares_all_groups.csv"); print("\n", full.to_string())

# 2) distribution of household free cash (households weighted by w)
Q = [.1, .25, .5, .75, .9]
dist = []
for a, h in areas.items():
    for basket in ["main", "broad"]:
        x = h[f"free_cash_{basket}"]
        d = {"area": a, "basket": basket, "households (crore)": round(h.w.sum() / 1e7, 2),
             "mean Rs": round(np.average(x, weights=h.w))}
        d.update({f"p{int(q*100)} Rs": round(v) for q, v in zip(Q, wq(x, h.w, Q))})
        d["median total spending Rs"] = round(wq(h.TE, h.w, .5))
        d["median essentials Rs"] = round(wq(h[f"essentials_{basket}"], h.w, .5))
        dist.append(d)
dist = pd.DataFrame(dist); dist.to_csv(OUT / "step2_free_cash_distribution.csv", index=False)
print("\n", dist.to_string(index=False))

# 3) households with free cash at or above each EMI level in the range studied (a preview, not the TAM)
TH = [500, 1000, 2000, 3000, 5000]
thr = []
for a, h in areas.items():
    for basket in ["main", "broad"]:
        x = h[f"free_cash_{basket}"]
        for t in TH:
            m = x >= t
            thr.append({"area": a, "basket": basket, "free cash at least Rs": t,
                        "households (crore)": round(h.w[m].sum() / 1e7, 2),
                        "% of households": round(100 * h.w[m].sum() / h.w.sum(), 1)})
thr = pd.DataFrame(thr); thr.to_csv(OUT / "step2_households_by_free_cash_level.csv", index=False)
print("\n", thr.pivot_table(index=["area", "basket"], columns="free cash at least Rs", values="% of households").to_string())

# 4) by MPCE decile (household-weighted deciles within each area)
dec = []
for a in ["Rural", "Urban"]:
    h = areas[a].copy()
    cuts = wq(h.MPCE, h.w, np.arange(.1, 1, .1))
    h["decile"] = np.searchsorted(cuts, h.MPCE, side="right") + 1
    for dcl, g in h.groupby("decile"):
        dec.append({"area": a, "MPCE decile": dcl, "MPCE range Rs": f"{g.MPCE.min():.0f}-{g.MPCE.max():.0f}",
                    "median household spending Rs": round(wq(g.TE, g.w, .5)),
                    "median free cash main Rs": round(wq(g.free_cash_main, g.w, .5)),
                    "median free cash broad Rs": round(wq(g.free_cash_broad, g.w, .5)),
                    "essentials share main %": round(100 * (g.w * g.essentials_main).sum() / (g.w * g.TE).sum(), 1),
                    "households (crore)": round(g.w.sum() / 1e7, 2)})
dec = pd.DataFrame(dec); dec.to_csv(OUT / "step2_free_cash_by_mpce_decile.csv", index=False)
print("\n", dec.to_string(index=False))

# 5) by state
st = []
for (s, a), g in hh.groupby(["State_name", "Area"]):
    st.append({"state": s, "area": a, "sample households": len(g),
               "median free cash main Rs": round(wq(g.free_cash_main, g.w, .5)),
               "median free cash broad Rs": round(wq(g.free_cash_broad, g.w, .5)),
               "% households free cash >= Rs 2000 (main)": round(100 * g.w[g.free_cash_main >= 2000].sum() / g.w.sum(), 1),
               "% households free cash >= Rs 2000 (broad)": round(100 * g.w[g.free_cash_broad >= 2000].sum() / g.w.sum(), 1)})
st = pd.DataFrame(st); st.to_csv(OUT / "step2_free_cash_by_state.csv", index=False)

for a, h in areas.items():
    print(a, "durables as % of broad free cash (weighted totals):", round(100 * (h.w * h.durables).sum() / (h.w * h.free_cash_broad).sum(), 1))
keep = ["Sector", "Area", "State", "State_name", "MULTIPLIER", "w", "P_F", "P_C", "P_D", "MPCE", "TE"] + list(GROUPS) + \
       ["essentials_main", "essentials_broad", "free_cash_main", "free_cash_broad", "free_cash_main_pc", "essentials_share_main"]
hh[keep].reset_index().to_csv(ROOT / "data/hh_free_cash.csv", index=False)
print("\nsaved data/hh_free_cash.csv", len(hh))
