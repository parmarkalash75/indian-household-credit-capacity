"""Step 6: every number the memo, README and final charts quote, read from Step 2-5 output files.

Nothing is typed in by hand except the outside benchmarks in OUTSIDE, and each of those carries its source.
Each fact records where it came from, so src/18_step6_memo.py can write a trace table and the Excel check
can recompute it.
"""
import json, pathlib
import pandas as pd

# Outside numbers (not from HCES). Each one is quoted from the document named next to it (see docs/08 and docs/09).
OUTSIDE = {
    "moneyview_monetized_users_m": (11.90, "Moneyview Ltd, Audit Committee resolution approving KPIs for the RHP, 20 Sep 2026: "
                                           "monetized users (cumulative) at 30 Jun 2026"),
    "kissht_active_customers_m": (2.87, "OnEMI Technology Solutions Ltd (Kissht), Abridged Prospectus accompanying the RHP dated "
                                        "25 Apr 2026, p.2: 'over 2.87 million active customers' at 31 Dec 2025"),
    "kissht_customer_base_m": (11.17, "Same Abridged Prospectus, p.3 and KPI table p.7: customer base 11.17 million at 31 Dec 2025"),
    "face_fy25_loans_crore": (10.9, "FACE, FinTech Personal Loans Apr 18 to Mar 25 (CRIF High Mark data): FY25 loans sanctioned by digital-first NBFCs"),
    "face_fy25_avg_ticket_rs": (9786, "Same FACE report: FY25 average ticket size"),
    "rbi_mfi_cap_pct": (50, "RBI Master Direction, Regulatory Framework for Microfinance Loans, 2022, para 5.1 (applies to income)"),
}


class Facts(dict):
    """dict of name -> value, plus .src[name] = 'file | where' for the trace table."""
    def __init__(self):
        super().__init__(); self.src = {}

    def put(self, name, value, src):
        self[name] = value; self.src[name] = src


def load(root):
    root = pathlib.Path(root); out = root / "outputs"
    P = pd.read_csv(out / "step5_emi_price_table_central.csv")
    A = pd.read_csv(out / "step5_funnel_all_scenarios.csv")
    SC = pd.read_csv(out / "step5_price_table_by_segment_crore_hh.csv")
    SP = pd.read_csv(out / "step5_price_table_by_segment_pct.csv")
    C = json.load(open(out / "step4_segment_centres.json"))
    PROF = pd.read_csv(out / "step4_segment_profiles.csv", index_col=0)
    names = {c["segment"]: c["name"] for c in C["centres"]}
    F = Facts()
    pt = "outputs/step5_emi_price_table_central.csv"

    def prow(emi): return P[P.emi_rs == emi].iloc[0]

    # Total households: TAM count / TAM share, ₹500 central row of the all-scenarios file
    a = A[(A.basket == "broad") & (A.cap == "100pct") & (A.level == "TAM") & (A.segment == "All") & (A.emi == 500)].iloc[0]
    F.put("all_hh_cr", a.households / a.share_of_households / 1e7, "outputs/step5_funnel_all_scenarios.csv | broad,100pct,TAM,500,All: households ÷ share_of_households ÷ 1e7")

    for emi in P.emi_rs:
        r = prow(emi)
        for col, nm in [("TAM_crore_hh", "TAM"), ("TAM_lo95", "TAM_lo"), ("TAM_hi95", "TAM_hi"), ("TAM_pct_of_all_hh", "TAM_pct"),
                        ("SAM_online_crore_hh", "ONLINE"), ("SAM_crore_hh", "SAM"), ("SAM_lo95", "SAM_lo"), ("SAM_hi95", "SAM_hi"),
                        ("SAM_pct_of_all_hh", "SAM_pct"), ("SOM_high_crore_hh", "SOM_high"), ("SOM_low_crore_hh", "SOM_low"),
                        ("SOM_high_pct_of_SAM", "SOM_high_pct_SAM"), ("SOM_low_pct_of_SAM", "SOM_low_pct_SAM"),
                        ("SAM_annual_emi_capacity_rs_crore", "POOL")]:
            F.put(f"{nm}_{emi}", float(r[col]), f"{pt} | emi_rs={emi}, column {col}")

    # Bootstrap half-width as a % of the central value (₹1,000)
    for lv in ["TAM", "SAM"]:
        F.put(f"{lv}_1000_halfwidth_pct", 100 * (F[f"{lv}_hi_1000"] - F[f"{lv}_lo_1000"]) / 2 / F[f"{lv}_1000"],
              f"{pt} | emi_rs=1000: ({lv}_hi95 − {lv}_lo95) ÷ 2 ÷ {lv}_crore_hh")

    # Scenarios (with their own bootstrap ranges)
    scen = {"central": ("broad", "100pct"), "stress": ("broad", "50pct"), "upper": ("main", "100pct"), "main50": ("main", "50pct")}
    for key, (bk, cp) in scen.items():
        for lv in ["TAM", "SAM"]:
            for emi in [1000, 2000]:
                d = A[(A.basket == bk) & (A.cap == cp) & (A.level == lv) & (A.segment == "All") & (A.emi == emi)].iloc[0]
                s = f"outputs/step5_funnel_all_scenarios.csv | {bk},{cp},{lv},{emi},All"
                F.put(f"{lv}_{emi}_{key}", d.households / 1e7, s + ": households ÷ 1e7")
                F.put(f"{lv}_{emi}_{key}_lo", d.lo95 / 1e7, s + ": lo95 ÷ 1e7")
                F.put(f"{lv}_{emi}_{key}_hi", d.hi95 / 1e7, s + ": hi95 ÷ 1e7")
    # Largest relative bootstrap half-width across all scenarios, all EMIs, TAM and SAM (All India)
    allr = A[(A.segment == "All") & A.level.isin(["TAM", "SAM"])]
    hw = (100 * (allr.hi95 - allr.lo95) / 2 / allr.households)
    F.put("max_halfwidth_pct_all_scen", float(hw.max()), "outputs/step5_funnel_all_scenarios.csv | all scenarios, TAM and SAM, All India: max of (hi95 − lo95) ÷ 2 ÷ households")

    # Peak of the yearly repayment pool
    i = P.SAM_annual_emi_capacity_rs_crore.idxmax()
    F.put("pool_peak_emi", int(P.emi_rs[i]), f"{pt} | emi_rs with the largest SAM_annual_emi_capacity_rs_crore")
    F.put("pool_peak_rs_crore", float(P.SAM_annual_emi_capacity_rs_crore[i]), f"{pt} | max of SAM_annual_emi_capacity_rs_crore")

    # Segments
    sc = SC.set_index(["segment", "level"]); sp = SP.set_index(["segment", "level"])
    for s in names:
        for emi in [1000, 2000, 5000]:
            F.put(f"{s}_SAM_{emi}", float(sc.loc[(s, "SAM"), str(emi)]), f"outputs/step5_price_table_by_segment_crore_hh.csv | {s}, SAM, {emi}")
            F.put(f"{s}_SAM_pct_{emi}", float(sp.loc[(s, "SAM"), str(emi)]), f"outputs/step5_price_table_by_segment_pct.csv | {s}, SAM, {emi}")
            F.put(f"{s}_TAM_pct_{emi}", float(sp.loc[(s, "TAM"), str(emi)]), f"outputs/step5_price_table_by_segment_pct.csv | {s}, TAM, {emi}")
        F.put(f"{s}_hh_cr", float(PROF.loc["households_crore", s]), f"outputs/step4_segment_profiles.csv | households_crore, {s}")
    F.put("S6_big_durables_pct", 100 * float(PROF.loc["bought_durables_worth_over_10pct_of_spending", "S6"]),
          "outputs/step4_segment_profiles.csv | bought_durables_worth_over_10pct_of_spending, S6")
    F.put("S4S5_share_SAM_1000_pct", 100 * (F["S4_SAM_1000"] + F["S5_SAM_1000"]) / F["SAM_1000"],
          "(S4 + S5 SAM at ₹1,000, segment file) ÷ All-India SAM at ₹1,000 (price table)")
    F.put("S6_share_SAM_5000_pct", 100 * F["S6_SAM_5000"] / F["SAM_5000"], "S6 SAM at ₹5,000 (segment file) ÷ All-India SAM at ₹5,000 (price table)")

    # Outside numbers and one ratio built from them
    for k, (v, s) in OUTSIDE.items():
        F.put(k, v, "OUTSIDE | " + s)
    F.put("kissht_active_to_base_pct", 100 * OUTSIDE["kissht_active_customers_m"][0] / OUTSIDE["kissht_customer_base_m"][0],
          "kissht_active_customers_m ÷ kissht_customer_base_m (both from the same Abridged Prospectus)")
    return F, names, P, A
