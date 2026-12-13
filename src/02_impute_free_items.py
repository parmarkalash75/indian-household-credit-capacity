"""
Step 1b: Add the imputed value of items received free of cost (PDS food grains etc. and
free durables like laptops, bicycles, school uniforms) to reproduce MoSPI's
"MPCE with imputation" figures (Rural 4,247 / Urban 7,078).

Rates come from MoSPI's HCES_2023_24_Imputation_Rate.xlsx: a state x sector rate where one
exists, otherwise the all-India sector rate. MoSPI gives two rate columns (mode-based and
25th-percentile-based); we run both and report which reproduces the press note.
Food free items (codes 061-075) are in Level 05 with a 30-day quantity.
Free durables are in Level 11 as counts received in the last 365 days.
"""
import sys, pathlib, importlib.util
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1])
CSV = ROOT / "raw/hces_2023_24/csv"; DOC = ROOT / "raw/documentation/HCES_2023_24_Imputation_Rate.xlsx"
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
spec = importlib.util.spec_from_file_location("s1", ROOT / "src/01_build_mpce_and_validate.py")
s1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s1)

def rates(prefix, code_col_hint):
    st = pd.read_excel(DOC, sheet_name=f"{prefix}_Impu_rate_stsec", header=1, dtype=str)
    se = pd.read_excel(DOC, sheet_name=f"{prefix}_Impu_rate_sec", header=1, dtype=str)
    def tidy(d, has_state):
        code = [c for c in d.columns if code_col_hint in c][0]
        mode = [c for c in d.columns if "Mode" in c][0]; p25 = [c for c in d.columns if "25th" in c][0]
        out = pd.DataFrame({"Sector": d["sector"].str.strip(), "item": d[code].str.strip().str.zfill(3),
                            "mode": d[mode].astype(float), "p25": d[p25].astype(float)})
        if has_state: out["State"] = d["st"].str.strip().str.zfill(2)
        return out.dropna(subset=["mode"])
    return tidy(st, True), tidy(se, False)

def lookup(df, st, se):
    m = df.merge(st, on=["Sector", "State", "item"], how="left")
    fb = df.merge(se, on=["Sector", "item"], how="left")
    for c in ["mode", "p25"]:
        m[c] = m[c].fillna(fb[c])
    return m

if __name__ == "__main__":
    # households and base MPCE pieces (same as step 1)
    l15 = pd.read_csv(CSV / "LEVEL - 15 (Section 1_1, A2,B2  C2).csv",
                      dtype={k: str for k in KEY + ["Questionnaire_No", "SECTION", "Sector", "State"]})
    sizes = l15[l15.SECTION.isin(["A2","B2","C2"])].pivot_table(index=KEY, columns="Questionnaire_No",
                                                               values="HOUSEHOLD_SIZE", aggfunc="first")
    sizes.columns = ["P_" + c for c in sizes.columns]
    HH = l15[l15.SECTION == "11"].set_index(KEY)[["Sector", "State", "MULTIPLIER"]].join(sizes)
    HH["w"] = HH.MULTIPLIER.astype(float) / 100; HH["State"] = HH.State.str.zfill(2)
    s1.HH = HH; s1.L14 = s1.load_l14()
    base = s1.build(include_imputed_rent=False)

    # --- food items received free (Level 05, codes 061-075, 30-day quantities)
    fst, fse = rates("FDQ", "Questionnaire Item")
    l5 = pd.read_csv(CSV / "LEVEL - 05 ( Sec 5  6).csv", usecols=KEY + ["Sector", "State", "Item_Code", "Total_Consumption_Quantity", "Total_Consumption_Value"],
                     dtype={k: str for k in KEY + ["Sector", "State", "Item_Code"]})
    l5["item"] = l5.Item_Code.str.zfill(3); l5["State"] = l5.State.str.zfill(2)
    free_food = l5[l5.item.isin(set(fst.item) | set(fse.item))].copy()
    print("free-food rows:", len(free_food), " recorded value already >0 on", (free_food.Total_Consumption_Value.fillna(0) > 0).sum(), "rows")
    ff = lookup(free_food, fst, fse)
    print("free-food rows with no rate found:", ff["mode"].isna().sum())

    # --- durables received free (Level 11, counts in last 365 days)
    dst, dse = rates("DGQ", "Dummy Item Code")
    l11 = pd.read_csv(CSV / "LEVEL - 11 (Section 4_3).csv", dtype={k: str for k in KEY + ["Sector", "State"]})
    l11["State"] = l11.State.str.zfill(2)
    cols = {"991": "Num_Free_Laptop", "992": "Num_Free_Tablet", "993": "Num_Free_Mobile", "994": "Num_Free_Bicycle",
            "995": "Num_Free_Scooter", "996": "Num_Free_Clothing", "997": "Num_Free_Footwear"}
    fd = l11.melt(id_vars=KEY + ["Sector", "State"], value_vars=list(cols.values()), var_name="col", value_name="n")
    fd = fd[fd.n.fillna(0) > 0]; fd["item"] = fd.col.map({v: k for k, v in cols.items()})
    fd = lookup(fd, dst, dse)
    print("free-durable rows:", len(fd), " with no rate found:", fd["mode"].isna().sum())

    pub = {"1": 4247, "2": 7078}
    results = []
    for rate in ["mode", "p25"]:
        food_imp = (free_food.assign(v=ff.Total_Consumption_Quantity.fillna(0).values * ff[rate].fillna(0).values)
                    .groupby(KEY).v.sum())                           # 30-day value -> monthly as is
        dur_imp = (fd.assign(v=fd.n * fd[rate].fillna(0) * 30 / 365).groupby(KEY).v.sum())
        hh = base.copy()
        hh["imp_food"] = food_imp.reindex(hh.index).fillna(0)
        hh["imp_dur"] = dur_imp.reindex(hh.index).fillna(0)
        hh["TE_imp"] = hh.TE + hh.imp_food + hh.imp_dur / hh.P_D * hh.P_F
        hh["MPCE_imp"] = hh.TE_imp / hh.P_F
        for s, name in [("1", "Rural"), ("2", "Urban")]:
            h = hh[hh.Sector == s]
            avg = (h.w * h.TE_imp).sum() / (h.w * h.P_F).sum()
            results.append({"rate": rate, "sector": name, "ours": round(avg, 1), "published": pub[s],
                            "gap_%": round((avg / pub[s] - 1) * 100, 3)})
        hh.reset_index().to_csv(ROOT / f"data/hh_mpce_with_imputation_{rate}.csv", index=False)
    print(pd.DataFrame(results).to_string(index=False))
