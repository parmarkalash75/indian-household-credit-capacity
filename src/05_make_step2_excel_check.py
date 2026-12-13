"""Step 2 Excel check: free cash = total spending minus essentials, re-done with Excel formulas."""
import sys, pathlib
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

ROOT = pathlib.Path(sys.argv[1])
hh = pd.read_csv(ROOT / "data/hh_free_cash.csv", dtype={"State": str, "Sector": str})
cols = [("Area", hh.Area), ("State", hh.State_name), ("Weight (households represented)", hh.w.round(2)),
        ("Household size", hh.P_F), ("Total monthly spending (Rs)", hh.TE.round(2)),
        ("Food", hh.food.round(2)), ("Fuel & light", hh.fuel_light.round(2)), ("Rent paid", hh.rent_paid.round(2)),
        ("Education", hh.education.round(2)), ("Medical", hh.medical.round(2)),
        ("Toiletries & household consumables", hh.toilet_hh_consumables.round(2)), ("Conveyance", hh.conveyance.round(2)),
        ("Consumer services (phone, internet, etc.)", hh.consumer_services.round(2)),
        ("Consumer taxes & cesses", hh.taxes_cesses.round(2)), ("Clothing & footwear", hh.clothing_footwear.round(2))]
df = pd.DataFrame(dict(cols)); n = len(df) + 1
wb = Workbook(); ck = wb.active; ck.title = "Check"; ws = wb.create_sheet("Households")
head = list(df.columns) + ["Free cash, main basket (formula)", "Free cash, broad basket (formula)"]
ws.append(head)
for c in ws[1]: c.font = Font(bold=True)
for i, r in enumerate(df.itertuples(index=False), start=2):
    ws.append(list(r) + [f"=E{i}-SUM(F{i}:J{i})", f"=E{i}-SUM(F{i}:O{i})"])
for c in "ABCDEFGHIJKLMNOPQ": ws.column_dimensions[c].width = 16
ws.freeze_panes = "A2"
R = lambda c: f"Households!${c}$2:${c}${n}"
A, C, E, P, Q, L = R("A"), R("C"), R("E"), R("P"), R("Q"), R("L")
def py_mean(area, col): h = hh[hh.Area == area]; return round(float(np.average(h[col], weights=h.w)), 1)
def py_share_ge(area, col, t): h = hh[hh.Area == area]; return round(100 * h.w[h[col] >= t].sum() / h.w.sum(), 1)
def py_cshare(area, col): h = hh[hh.Area == area]; return round(100 * (h.w * h[col]).sum() / (h.w * h.TE).sum(), 2)
ck["A1"] = "Step 2 Excel check: household free cash after essentials"; ck["A1"].font = Font(bold=True, size=14)
ck["A2"] = "Column B and C are live Excel formulas. Columns D and E are what Python got. Row 'Match?' should say YES."
ck.append([])
ck.append(["", "Rural (Excel)", "Urban (Excel)", "Rural (Python)", "Urban (Python)"])
for c in ck[4]: c.font = Font(bold=True)
rows = [
 ("Average household free cash, main basket (Rs/month)",
  lambda a: f'=SUMPRODUCT(({A}="{a}")*{C}*{P})/SUMIF({A},"{a}",{C})', lambda a: py_mean(a, "free_cash_main")),
 ("Average household free cash, broad basket (Rs/month)",
  lambda a: f'=SUMPRODUCT(({A}="{a}")*{C}*{Q})/SUMIF({A},"{a}",{C})', lambda a: py_mean(a, "free_cash_broad")),
 ("% of households with broad free cash of Rs 2,000 or more",
  lambda a: f'=100*SUMPRODUCT(({A}="{a}")*({Q}>=2000)*{C})/SUMIF({A},"{a}",{C})', lambda a: py_share_ge(a, "free_cash_broad", 2000)),
 ("Conveyance as % of total spending (MoSPI: 7.59 rural, 8.46 urban)",
  lambda a: f'=100*SUMPRODUCT(({A}="{a}")*{C}*{L})/SUMPRODUCT(({A}="{a}")*{C}*{E})', lambda a: py_cshare(a, "conveyance")),
]
for k, (label, xl, py) in enumerate(rows, start=5):
    ck.append([label, xl("Rural"), xl("Urban"), py("Rural"), py("Urban")])
start = 5; end = start + len(rows) - 1
ck.append([])
ck.append(["Match? (Excel within 0.1% of Python)"] + [
    "=IF(AND(" + ",".join(f"ABS({col}{r}-{pc}{r})<=MAX(0.05,ABS({pc}{r})*0.001)" for r in range(start, end + 1)) + '),"YES","NO")'
    for col, pc in [("B", "D"), ("C", "E")]])
ck.append([])
notes = [
 "How to read it:",
 "Free cash = total monthly household spending minus what the household itself spent on essentials.",
 "Main basket = food + fuel & light + rent paid + education + medical (columns F to J).",
 "Broad basket = main + toiletries/consumables, conveyance, consumer services, taxes, clothing & footwear (F to O).",
 "Average = SUMPRODUCT(weight x free cash) / SUM(weight): each household counts as many times as the real households it stands for.",
 "Spot check: pick any row on Households, add F to J with a calculator, subtract from E. You should get column P.",
]
for t in notes: ck.append([t])
ck.column_dimensions["A"].width = 70
for c in "BCDE": ck.column_dimensions[c].width = 16
out = ROOT / "outputs/step2_excel_check.xlsx"; wb.save(out); print("saved", out)
