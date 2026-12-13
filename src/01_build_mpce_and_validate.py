"""
Step 1: Build each household's Monthly Per Capita Consumption Expenditure (MPCE)
from HCES 2023-24 unit-level data and compare weighted results with MoSPI's
published press-note figures (27 Dec 2024).

Method follows MoSPI's "Survey Methodology & Estimation Procedure", para 3.5:
  TE   = E1 + (E2/P2)*P1 + (E3/P3)*P1     E1=food (FDQ), E2=consumables&services (CSQ), E3=durables (DGQ)
  MPCE = TE / P1                           P1,P2,P3 = household size when FDQ, CSQ, DGQ were canvassed
Section subtotals come from Level 14 (sections A1, B1, C1 of the questionnaires), with each
section's reference period (7 / 30 / 365 days) converted to 30 days, as listed in the
questionnaire (HCES2023-24_Vol_II-2.pdf). Final weight = Multiplier / 100 (Readme).
"""
import sys, pathlib
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
CSV = ROOT / "raw/hces_2023_24/csv"
OUT = ROOT / "data"; OUT.mkdir(exist_ok=True)
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]

# Section -> (questionnaire, reference period in days), from Sections A1/B1/C1 of the questionnaire
PERIOD = {
 # FDQ
 "129":30,"139":30,"159":30,"179":30,
 "169":7,"219":7,"239":7,"249":7,"199":7,"189":7,"269":7,"279":7,"289":7,"299":7,
 # CSQ
 "349":30,"459":30,"479":30,"409":365,"419":365,"429":30,"519":30,"499":30,"439":30,
 "529":30,"539":30,"899":365,"309":7,"319":7,"329":7,
 # DGQ (all 365 days)
 "379":365,"399":365,"389":365,"629":365,"609":365,"099":365,"619":365,"599":365,
 "579":365,"559":365,"569":365,"639":365,"649":365,
}
FOOD_CODES = {"129","139","159","179","169","219","239","249","199","189","269","279","289","299"}
IMPUTED_RENT = "539"

def load_l14():
    d = pd.read_csv(CSV / "LEVEL - 14 (Section  A1,B1  C1).csv",
                    dtype={k: str for k in KEY + ["Questionnaire_No", "ITEM_CODE"]},
                    usecols=KEY + ["Questionnaire_No", "ITEM_CODE", "VALUE_RS"])
    d["ITEM_CODE"] = d.ITEM_CODE.str.zfill(3)
    unknown = set(d.ITEM_CODE) - set(PERIOD)
    assert not unknown, f"unexpected item codes {unknown}"
    d["monthly"] = d.VALUE_RS.fillna(0) * 30 / d.ITEM_CODE.map(PERIOD)
    return d

def build(include_imputed_rent: bool):
    d = L14 if include_imputed_rent else L14[L14.ITEM_CODE != IMPUTED_RENT]
    E = d.pivot_table(index=KEY, columns="Questionnaire_No", values="monthly", aggfunc="sum").fillna(0)
    food = d[d.ITEM_CODE.isin(FOOD_CODES)].groupby(KEY).monthly.sum()
    hh = HH.join(E, how="left").fillna({"F":0,"C":0,"D":0})
    hh["food"] = food.reindex(hh.index).fillna(0)
    P1, P2, P3 = hh.P_F, hh.P_C, hh.P_D
    hh["TE"] = hh.F + hh.C / P2 * P1 + hh.D / P3 * P1
    hh["MPCE"] = hh.TE / P1
    return hh

def wquantile_mean(x, w, lo, hi):
    o = np.argsort(x); x, w = x[o], w[o]
    c = np.cumsum(w) / w.sum()
    m = (c > lo) & (c <= hi)
    return np.average(x[m], weights=w[m])

def gini(x, w):
    o = np.argsort(x); x, w = x[o], w[o]
    cw = np.cumsum(w) / w.sum(); cx = np.cumsum(x * w) / (x * w).sum()
    cw = np.r_[0, cw]; cx = np.r_[0, cx]
    return 1 - np.sum((cw[1:] - cw[:-1]) * (cx[1:] + cx[:-1]))

def gini_grouped(x, w, cuts=(0, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, 1.0)):
    """Gini from a Lorenz curve with 12 fractile classes (the classes MoSPI reports).
    Using person-level points instead gives a slightly higher value (see docs/04_step1_validation_against_mospi.md)."""
    o = np.argsort(x); x, w = x[o], w[o]
    c = np.cumsum(w) / w.sum(); tot = (x * w).sum()
    P, L = [0.0], [0.0]
    for hi in cuts[1:]:
        m = c <= hi + 1e-12
        P.append(w[m].sum() / w.sum()); L.append((x[m] * w[m]).sum() / tot)
    P, L = np.array(P), np.array(L)
    return 1 - np.sum((P[1:] - P[:-1]) * (L[1:] + L[:-1]))

def stats(hh):
    rows = {}
    for s, name in [("1", "Rural"), ("2", "Urban")]:
        h = hh[hh.Sector == s]
        pw = (h.w * h.P_F).to_numpy()          # person weight = household weight x household size
        x = h.MPCE.to_numpy()
        rows[name] = {
            "Average MPCE": (h.w * h.TE).sum() / pw.sum(),
            "Bottom 5% MPCE": wquantile_mean(x, pw, 0, .05),
            "Top 5% MPCE": wquantile_mean(x, pw, .95, 1),
            "Gini": gini_grouped(x, pw),
            "Gini (person-level points)": gini(x, pw),
            "Non-food share": 1 - (h.w * h.food * h.P_F / h.P_F).sum() / (h.w * h.TE).sum(),
            "Households (crore)": h.w.sum() / 1e7,
            "Sample households": len(h),
        }
    return pd.DataFrame(rows)

if __name__ == "__main__":
    l15 = pd.read_csv(CSV / "LEVEL - 15 (Section 1_1, A2,B2  C2).csv",
                      dtype={k: str for k in KEY + ["Questionnaire_No", "SECTION", "Sector", "State"]})
    sizes = l15[l15.SECTION.isin(["A2", "B2", "C2"])].pivot_table(
        index=KEY, columns="Questionnaire_No", values="HOUSEHOLD_SIZE", aggfunc="first")
    sizes.columns = ["P_" + c for c in sizes.columns]
    base = l15[l15.SECTION == "11"].set_index(KEY)[["Sector", "State", "MULTIPLIER"]]
    HH = base.join(sizes)
    HH["w"] = HH.MULTIPLIER.astype(float) / 100
    HH["State"] = HH.State.str.zfill(2)
    print("households:", len(HH), " missing sizes:", HH[["P_F","P_C","P_D"]].isna().sum().to_dict(),
          " zero sizes:", (HH[["P_F","P_C","P_D"]] == 0).sum().to_dict())
    L14 = load_l14()

    pub = pd.DataFrame({
        "Rural": {"Average MPCE": 4122, "Bottom 5% MPCE": 1677, "Top 5% MPCE": 10137, "Gini": .237, "Non-food share": .53},
        "Urban": {"Average MPCE": 6996, "Bottom 5% MPCE": 2376, "Top 5% MPCE": 20310, "Gini": .284, "Non-food share": .60}})
    for label, flag in [("excl_imputed_rent", False), ("incl_imputed_rent", True)]:
        hh = build(flag); st = stats(hh)
        print(f"\n=== Version: {label}")
        cmp = pd.concat({"ours": st.loc[pub.index], "published": pub}, axis=1)
        for sec in ["Rural", "Urban"]:
            cmp[("gap_%", sec)] = (cmp[("ours", sec)] / cmp[("published", sec)] - 1) * 100
        print(cmp.round(3).to_string())
        print(st.loc[["Households (crore)", "Sample households"]].to_string())
        hh.reset_index().to_csv(OUT / f"hh_mpce_{label}.csv", index=False)
        if not flag:
            (ROOT / "outputs").mkdir(exist_ok=True)
            cmp.round(4).to_csv(ROOT / "outputs/step1_validation_vs_press_note.csv")
            st.round(4).to_csv(ROOT / "outputs/step1_all_stats.csv")
