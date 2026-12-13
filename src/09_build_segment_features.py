"""
Step 4a: build one row per household with the characteristics used for segmentation.

Starts from data/hh_free_cash.csv (Step 2) and adds, from the raw survey files:
  LEVEL 03 (Section 4, household characteristics): household type (livelihood), NIC industry code,
           social group, religion, land, dwelling, ration card
  LEVEL 02 (Section 3, members): internet use in the last 30 days, head's age / gender / education
  LEVEL 11 (Section 4.3): items possessed (mobile, two-wheeler, car, fridge ...)
  LEVEL 04, 07, 11: any online purchase or payment (food 30 days, other items 30/365 days)
Codes are taken from the questionnaire, raw/documentation/HCES2023-24_Vol_II-2.pdf
(Q4.6-Q4.12, Q4.17, Q4.29, Section 3 codes). Nothing is imputed: a household with a
missing answer keeps it missing and the count is printed.
Output: data/hh_segment_features.csv
"""
import sys, pathlib
import numpy as np, pandas as pd

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
CSV = ROOT / "raw/hces_2023_24/csv"
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]

def rd(name, cols):
    return pd.read_csv(CSV / name, usecols=KEY + cols, dtype=str)

def is1(x):
    """ticked boxes are stored as "1" in some files and "1.0" in others (Level 07)"""
    num = x.apply(pd.to_numeric, errors="coerce") if isinstance(x, pd.DataFrame) else pd.to_numeric(x, errors="coerce")
    return num.eq(1)

hh = pd.read_csv(ROOT / "data/hh_free_cash.csv", dtype={k: str for k in KEY + ["Sector", "State"]})
hh = hh.set_index(KEY)
n0 = len(hh)

# ---------- Level 03: household characteristics ----------
l3 = rd("LEVEL - 03.csv", ["Household_Type", "NIC_2008_Code", "Religion_of_HH_Head", "Social_Group_of_HH_Head",
                           "Land_Ownership", "Total_Area_Land_Owned_Acres", "Dwelling_Unit_Exists",
                           "Type_of_Dwelling_Unit", "Ration_Card_Type"]).set_index(KEY)
hh = hh.join(l3)
assert hh.Household_Type.notna().all()

def livelihood(r):
    t = r.Household_Type
    if t == "9": return "No earning activity"
    if r.Sector == "1":   # rural codes Q4.7-Q4.9
        return {"1": "Self-employed: farming", "2": "Self-employed: non-farm", "3": "Regular salary",
                "4": "Regular salary", "5": "Casual labour", "6": "Casual labour"}[t]
    # urban codes Q4.6: 1 self-employment, 2 regular wage, 3 casual labour.
    if t == "1":   # split by industry: NIC-2008 divisions 01-03 = agriculture, forestry, fishing
        nic = str(r.NIC_2008_Code or "")
        return "Self-employed: farming" if nic[:2] in ("01", "02", "03") else "Self-employed: non-farm"
    return {"2": "Regular salary", "3": "Casual labour"}[t]
hh["livelihood"] = [livelihood(r) for r in hh[["Household_Type", "Sector", "NIC_2008_Code"]].itertuples()]

hh["social_group"] = hh.Social_Group_of_HH_Head.map({"1": "ST", "2": "SC", "3": "OBC", "9": "Others", "0": "Not reported"})
hh["religion"] = hh.Religion_of_HH_Head.map({"1": "Hinduism", "2": "Islam", "3": "Christianity", "4": "Sikhism",
                                            "5": "Jainism", "6": "Buddhism", "7": "Zoroastrianism", "9": "Others",
                                            "0": "Not reported"})
hh["owns_land"] = hh.Land_Ownership.map({"1": 1, "2": 0})
hh["land_acres"] = pd.to_numeric(hh.Total_Area_Land_Owned_Acres, errors="coerce").fillna(0)
hh["dwelling"] = np.where(hh.Dwelling_Unit_Exists == "2", "No dwelling",
                          hh.Type_of_Dwelling_Unit.map({"1": "Owned", "2": "Rented", "3": "Other"}))
hh["ration_card"] = hh.Ration_Card_Type.map({"1": "AAY", "2": "BPL", "3": "APL", "4": "PHH", "5": "SFSS",
                                             "9": "Other", "0": "None"})

# ---------- Level 02: members ----------
p = rd("LEVEL - 02 (Section 3).csv", ["Relation_to_Head", "Gender", "Age", "Education_Level",
                                      "Used_Internet_Last_30_Days", "FDQ_Original_Member"])
p["Age"] = pd.to_numeric(p.Age, errors="coerce")
p["net"] = p.Used_Internet_Last_30_Days.map({"1": 1.0, "2": 0.0})      # asked of persons aged 3+
p["adult"] = (p.Age >= 15).astype(int)
g = p.groupby(KEY)
mem = pd.DataFrame({
    "n_members_listed": g.size(),
    "n_adults_15plus": g.adult.sum(),
    "n_internet_users": g.net.sum(),
    "n_internet_answered": g.net.count(),
})
head = p[p.Relation_to_Head == "1"].set_index(KEY)
assert head.index.is_unique
mem["head_age"] = head.Age
mem["head_female"] = (head.Gender == "2").astype(int)
edu = head.Education_Level.astype(float)
mem["head_education"] = pd.cut(edu, [0, 2, 5, 7, 11, 13], labels=["Not literate / non-formal", "Up to middle",
                                "Secondary / higher secondary", "Diploma", "Graduate or above"])
mem.loc[edu.index[edu.isin([12, 13])], "head_education"] = "Graduate or above"
mem.loc[edu.index[edu.isin([8, 10, 11])], "head_education"] = "Diploma"
hh = hh.join(mem)
hh["internet_share"] = hh.n_internet_users / hh.n_internet_answered      # share of members (3+) online
hh["any_internet"] = (hh.n_internet_users > 0).astype(int)

# ---------- Level 11: possessions; online purchases (Levels 04, 07, 11) ----------
l11 = rd("LEVEL - 11 (Section 4_3).csv", ["Possess_Mobile", "Possess_Scooter", "Possess_Car", "Possess_Refrigerator",
                                          "Possess_Television", "Possess_WashingMachine", "Possess_Laptop"] +
         ["Online_Clothing", "Online_Footwear", "Online_Furniture", "Online_Mobile", "Online_PersonalGoods",
          "Online_RecreationGoods", "Online_HouseholdAppliances", "Online_Crockery", "Online_SportsGoods",
          "Online_MedicalEquipment", "Online_Bedding"]).set_index(KEY)
for c, new in [("Possess_Mobile", "owns_mobile"), ("Possess_Scooter", "owns_two_wheeler"), ("Possess_Car", "owns_car"),
               ("Possess_Refrigerator", "owns_fridge"), ("Possess_Television", "owns_tv"),
               ("Possess_WashingMachine", "owns_washing_machine"), ("Possess_Laptop", "owns_laptop")]:
    hh[new] = is1(l11[c]).astype(int).reindex(hh.index).fillna(0).astype(int)
on11 = is1(l11.filter(like="Online_")).any(axis=1)
l4 = rd("LEVEL - 04 (Section 4_1).csv", ["Online_Groceries", "Online_Milk", "Online_Vegetables", "Online_Fresh_Fruits",
                                        "Online_Dry_Fruits", "Online_Egg_Fish_Meat", "Online_Served_Processed_Food",
                                        "Online_Packed_Processed_Food", "Online_Other_Food_Items"]).set_index(KEY)
on4 = is1(l4).any(axis=1)
l7 = rd("LEVEL - 07 (Section 4_2).csv", ["Online_purchase_fuel_light", "Online_purchase_toilet_articles",
                                        "Online_purchase_education", "Online_purchase_medicine",
                                        "Online_purchase_services"]).set_index(KEY)
on7 = is1(l7).any(axis=1)
hh["online_services"] = is1(l7.Online_purchase_services).reindex(hh.index).fillna(False).astype(int)
hh["any_online_purchase"] = (on4.reindex(hh.index).fillna(False) | on7.reindex(hh.index).fillna(False)
                             | on11.reindex(hh.index).fillna(False)).astype(int)

# ---------- clustering inputs ----------
hh["ess_share_broad"] = hh.essentials_broad / hh.TE
hh["ess_share_main"] = hh.essentials_main / hh.TE
hh["durables_share"] = hh.durables / hh.TE
hh["ln_mpce"] = np.log(hh.MPCE)
hh["ln_hhsize"] = np.log(hh.P_F)
hh["sector_label"] = hh.Sector.map({"1": "Rural", "2": "Urban"})
hh["two_wheeler"] = np.where(hh.owns_two_wheeler == 1, "Yes", "No")

assert len(hh) == n0
print("households:", len(hh))
print("members listed = household size (FDQ):", (hh.n_members_listed == hh.P_F).mean().round(4))
for c in ["livelihood", "social_group", "dwelling", "ration_card", "head_education"]:
    print(c, "missing:", hh[c].isna().sum())
print("internet_share missing:", hh.internet_share.isna().sum())
w = hh.w
for c in ["livelihood", "two_wheeler", "head_education"]:
    print((w.groupby(hh[c]).sum() / w.sum()).round(4).to_dict())
print("weighted share any internet user:", round((w * hh.any_internet).sum() / w.sum(), 4),
      " any online purchase:", round((w * hh.any_online_purchase).sum() / w.sum(), 4),
      " online payment for services:", round((w * hh.online_services).sum() / w.sum(), 4),
      " owns mobile:", round((w * hh.owns_mobile).sum() / w.sum(), 4))
hh.reset_index().to_csv(ROOT / "data/hh_segment_features.csv", index=False)
print("saved data/hh_segment_features.csv")
