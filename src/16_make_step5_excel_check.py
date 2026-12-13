"""
Step 5 Excel check: outputs/step5_excel_check.xlsx
  Households : every household's weight, broad and main free cash, online flags, earning flag and segment.
  Calculator : type an EMI and a buffer (yellow cells); Excel counts TAM and SAM with SUMPRODUCT.
  Check      : TAM and SAM at ₹1,000 and ₹2,000 by Excel formula vs Python (src/14_tam_sam_som.py).
  Price table: the central EMI price table with bootstrap ranges (values from Python).
"""
import sys, pathlib
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
f = pd.read_csv(ROOT / "data/hh_segment_features.csv", dtype={"FSU_Serial_No": str, "Sample_Household_No": str},
                usecols=KEY + ["Area", "w", "free_cash_broad", "free_cash_main", "any_internet", "any_online_purchase", "livelihood"])
s = pd.read_csv(ROOT / "data/hh_segments.csv", dtype={"FSU_Serial_No": str, "Sample_Household_No": str})
df = f.merge(s, on=KEY, validate="1:1")
df["earning"] = (df.livelihood != "No earning activity").astype(int)
P = pd.read_csv(ROOT / "outputs/step5_emi_price_table_central.csv")
A = pd.read_csv(ROOT / "outputs/step5_funnel_all_scenarios.csv")
B, Y = Font(bold=True), PatternFill("solid", fgColor="FFF2CC")
wb = Workbook(write_only=False)
ws = wb.active; ws.title = "Check"
wh = wb.create_sheet("Households")
cols = ["household", "Area", "weight", "free_cash_broad", "free_cash_main", "any_internet", "any_online_purchase", "earning", "segment"]
wh.append(cols)
for r in df.itertuples(index=False):
    wh.append(["-".join([r.FSU_Serial_No, str(r.Second_Stage_Stratum_No), r.Sample_Household_No]), r.Area, r.w,
               round(r.free_cash_broad, 2), round(r.free_cash_main, 2), r.any_internet, r.any_online_purchase, r.earning, r.segment])
n = len(df) + 1
rng = lambda c: f"Households!${c}$2:${c}${n}"
W, FB, FM, NET, ONL, EARN = rng("C"), rng("D"), rng("E"), rng("F"), rng("G"), rng("H")

# ---- Check ----
ws.append(["Step 5 check: Excel formulas vs Python (central case: broad essentials, EMI <= 100% of free cash)"]); ws["A1"].font = B
ws.append(["Level", "EMI ₹", "Excel: households (crore)", "Python: households (crore)", "Match?"])
for c in ws[2]: c.font = B
row = 3
for X in [1000, 2000]:
    py = P[P.emi_rs == X].iloc[0]
    for lvl, frm in [("TAM", f"=SUMPRODUCT({W},--({FB}>={X}))/1E7"),
                     ("SAM", f"=SUMPRODUCT({W},--({FB}>={X}),{ONL},{EARN})/1E7")]:
        ws.append([lvl, X, frm, float(py[f"{lvl}_crore_hh"])])
        ws.cell(row, 5, f'=IF(ABS(C{row}-D{row})<0.001,"YES","NO")'); row += 1
ws.append([]); row += 1
ws.append(["All households (crore)", "", f"=SUM({W})/1E7", 29.167]); ws.cell(row, 5, f'=IF(ABS(C{row}-D{row})<0.001,"YES","NO")')
ws.column_dimensions["A"].width = 28; ws.column_dimensions["C"].width = 26; ws.column_dimensions["D"].width = 26

# ---- Calculator ----
wc = wb.create_sheet("Calculator", 1)
wc.append(["Try your own EMI. Change the yellow cells."]); wc["A1"].font = B
wc.append(["Monthly EMI ₹", 1500]); wc.append(["Share of free cash the EMI may use (1 = 100%)", 1])
wc.append(["Essentials list: type broad or main", "broad"])
for r in (2, 3, 4): wc.cell(r, 2).fill = Y
FC = f'({FM}*($B$4="main")+{FB}*($B$4<>"main"))'
wc.append([])
wc.append(["TAM households (crore)", f"=SUMPRODUCT({W},--({FC}*$B$3>=$B$2))/1E7"])
wc.append(["…of which someone is online (crore)", f"=SUMPRODUCT({W},--({FC}*$B$3>=$B$2),{NET})/1E7"])
wc.append(["SAM households (crore)", f"=SUMPRODUCT({W},--({FC}*$B$3>=$B$2),{ONL},{EARN})/1E7"])
wc.append(["SAM as % of all households", f"=B8/(SUM({W})/1E7)"]); wc["B9"].number_format = "0.0%"
wc.append(["SOM, large-lender scale (crore)", "=MIN(B8,1.19)"])
wc.append(["SOM, mid-size scale (crore)", "=MIN(B8,0.287)"])
wc.append(["Annual repayment pool if every SAM household paid this EMI (₹ crore)", "=B8*1E7*B2*12/1E7"])
wc.column_dimensions["A"].width = 62; wc.column_dimensions["B"].width = 16

# ---- Price table ----
wp = wb.create_sheet("Price table", 2)
wp.append(list(P.columns))
for r in P.itertuples(index=False): wp.append(list(r))
for c in wp[1]: c.font = B
wb.save(ROOT / "outputs/step5_excel_check.xlsx"); print("saved outputs/step5_excel_check.xlsx")
