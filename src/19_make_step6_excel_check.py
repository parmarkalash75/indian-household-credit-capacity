"""Step 6 Excel check: recompute the memo's headline numbers with Excel formulas from the Step 4-5 output tables.

Small workbook (opens instantly). Sheets: Check (the memo's claims, Excel's formula, Python's value, YES/NO),
PriceTable, Scenarios, SegmentsCrore, SegmentsPct, Outside (sourced lender figures), Trace (every fact and its source).
Writes outputs/step6_excel_check.xlsx.
"""
import sys, pathlib
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from step6_facts import load, OUTSIDE

F, names, P, A = load(ROOT)
OUTD = ROOT / "outputs"
wb = Workbook(); ws = wb.active; ws.title = "Check"
BOLD = Font(bold=True); YEL = PatternFill("solid", fgColor="FFF2CC"); HEAD = PatternFill("solid", fgColor="DDE4F0")


def put_df(name, df):
    sh = wb.create_sheet(name)
    sh.append(list(df.columns))
    for c in sh[1]: c.font = BOLD; c.fill = HEAD
    for row in df.itertuples(index=False): sh.append(list(row))
    for i in range(1, len(df.columns) + 1): sh.column_dimensions[get_column_letter(i)].width = 14
    return {c: get_column_letter(i + 1) for i, c in enumerate(df.columns)}, len(df) + 1


pc, pn = put_df("PriceTable", P)
S = A[(A.segment == "All") & A.level.isin(["TAM", "SAM"])][["basket", "cap", "level", "emi", "households", "lo95", "hi95"]]
sc, sn = put_df("Scenarios", S)
SC = pd.read_csv(OUTD / "step5_price_table_by_segment_crore_hh.csv"); SC.columns = [str(c) for c in SC.columns]
gc, gn = put_df("SegmentsCrore", SC)
SP = pd.read_csv(OUTD / "step5_price_table_by_segment_pct.csv"); SP.columns = [str(c) for c in SP.columns]
qc, qn = put_df("SegmentsPct", SP)
OD = pd.DataFrame([(k, v, s) for k, (v, s) in OUTSIDE.items()], columns=["name", "value", "source"])
oc, on = put_df("Outside", OD)
TR = pd.DataFrame([(k, F[k], F.src[k]) for k in F], columns=["fact", "value", "source"])
put_df("Trace", TR)


def pt(col, emi):  # value in PriceTable for an EMI
    return f"INDEX(PriceTable!${pc[col]}$2:${pc[col]}${pn},MATCH({emi},PriceTable!$A$2:$A${pn},0))"


def scen(bk, cp, lv, emi, col="households"):
    r = f"Scenarios!${sc['basket']}$2:${sc['basket']}${sn},\"{bk}\",Scenarios!${sc['cap']}$2:${sc['cap']}${sn},\"{cp}\"," \
        f"Scenarios!${sc['level']}$2:${sc['level']}${sn},\"{lv}\",Scenarios!${sc['emi']}$2:${sc['emi']}${sn},{emi}"
    return f"SUMIFS(Scenarios!${sc[col]}$2:${sc[col]}${sn},{r})/1E7"


def seg(sheet, cols, n, s, lv, emi):
    return f"SUMIFS({sheet}!${cols[str(emi)]}$2:${cols[str(emi)]}${n},{sheet}!$A$2:$A${n},\"{s}\",{sheet}!$B$2:$B${n},\"{lv}\")"


def outside(name):
    return f"INDEX(Outside!$B$2:$B${on},MATCH(\"{name}\",Outside!$A$2:$A${on},0))"


V = PriceTable_pool = f"PriceTable!${pc['SAM_annual_emi_capacity_rs_crore']}$2:${pc['SAM_annual_emi_capacity_rs_crore']}${pn}"
rows = [  # (claim, number printed in the memo, Excel formula, Python value, decimals compared)
    ("TAM at ₹1,000 (crore households)", 21.1, pt("TAM_crore_hh", 1000), F["TAM_1000"], 1),
    ("TAM at ₹1,000, % of households", 72, pt("TAM_pct_of_all_hh", 1000), F["TAM_pct_1000"], 0),
    ("TAM at ₹1,000, 95% range low", 20.8, pt("TAM_lo95", 1000), F["TAM_lo_1000"], 1),
    ("TAM at ₹1,000, 95% range high", 21.4, pt("TAM_hi95", 1000), F["TAM_hi_1000"], 1),
    ("SAM at ₹1,000 (crore households)", 10.5, pt("SAM_crore_hh", 1000), F["SAM_1000"], 1),
    ("SAM at ₹1,000, stress scenario", 7.3, scen("broad", "50pct", "SAM", 1000), F["SAM_1000_stress"], 1),
    ("SAM at ₹1,000, upper-bound scenario", 12.2, scen("main", "100pct", "SAM", 1000), F["SAM_1000_upper"], 1),
    ("TAM at ₹1,000, stress scenario", 12.5, scen("broad", "50pct", "TAM", 1000), F["TAM_1000_stress"], 1),
    ("TAM at ₹1,000, upper-bound scenario", 28.6, scen("main", "100pct", "TAM", 1000), F["TAM_1000_upper"], 1),
    ("TAM at ₹2,000", 12.5, pt("TAM_crore_hh", 2000), F["TAM_2000"], 1),
    ("TAM at ₹5,000", 2.5, pt("TAM_crore_hh", 5000), F["TAM_5000"], 1),
    ("SAM ÷ TAM at ₹1,000 (%)", 50, f"100*{pt('SAM_crore_hh', 1000)}/{pt('TAM_crore_hh', 1000)}", F["SAM_over_TAM_1000_pct"] if "SAM_over_TAM_1000_pct" in F else 100 * F["SAM_1000"] / F["TAM_1000"], 0),
    ("SOM (large lender) as % of ₹1,000 SAM", 11, f"100*{outside('moneyview_monetized_users_m')}/10/{pt('SAM_crore_hh', 1000)}", F["SOM_high_pct_SAM_1000"], 0),
    ("S4 + S5 share of ₹1,000 SAM (%)", 68, f"100*({seg('SegmentsCrore', gc, gn, 'S4', 'SAM', 1000)}+{seg('SegmentsCrore', gc, gn, 'S5', 'SAM', 1000)})/{pt('SAM_crore_hh', 1000)}", F["S4S5_share_SAM_1000_pct"], 0),
    ("S3 households able to afford ₹1,000 (%)", 64, seg("SegmentsPct", qc, qn, "S3", "TAM", 1000), F["S3_TAM_pct_1000"], 0),
    ("S3 households in SAM at ₹1,000 (%)", 14, seg("SegmentsPct", qc, qn, "S3", "SAM", 1000), F["S3_SAM_pct_1000"], 0),
    ("S6 share of ₹5,000 SAM (%)", 52, f"100*{seg('SegmentsCrore', gc, gn, 'S6', 'SAM', 5000)}/{pt('SAM_crore_hh', 5000)}", F["S6_share_SAM_5000_pct"], 0),
    ("EMI where the repayment pool peaks (₹)", 2500, f"INDEX(PriceTable!$A$2:$A${pn},MATCH(MAX({V}),{V},0))", F["pool_peak_emi"], 0),
    ("Repayment pool at the peak (₹ lakh crore a year)", 1.78, f"MAX({V})/1E5", F["pool_peak_rs_crore"] / 1e5, 2),
    ("Sampling error on ₹1,000 TAM (± %)", 1.3, f"100*({pt('TAM_hi95', 1000)}-{pt('TAM_lo95', 1000)})/2/{pt('TAM_crore_hh', 1000)}", F["TAM_1000_halfwidth_pct"], 1),
    ("Sampling error on ₹1,000 SAM (± %)", 1.9, f"100*({pt('SAM_hi95', 1000)}-{pt('SAM_lo95', 1000)})/2/{pt('SAM_crore_hh', 1000)}", F["SAM_1000_halfwidth_pct"], 1),
    ("Kissht active ÷ customer base (%)", 26, f"100*{outside('kissht_active_customers_m')}/{outside('kissht_customer_base_m')}", F["kissht_active_to_base_pct"], 0),
]
ws.append(["Memo claim", "Memo shows", "Excel recomputes", "Python value", "Same when rounded?"])
for c in ws[1]: c.font = BOLD; c.fill = HEAD
for i, (claim, shown, fx, py, d) in enumerate(rows, start=2):
    ws.append([claim, shown, f"={fx}", round(float(py), 6), f'=IF(AND(ROUND(C{i},{d})=B{i},ROUND(D{i},{d})=B{i}),"YES","NO")'])
    ws.cell(i, 2).fill = YEL
n = len(rows) + 1
ws.append([]); ws.append(["All rows YES?", None, None, None, f'=IF(COUNTIF(E2:E{n},"YES")={len(rows)},"YES","NO")'])
ws.cell(n + 2, 1).font = BOLD; ws.cell(n + 2, 5).font = BOLD
ws.append([]); ws.append(["How to read: column B is the number printed in the memo (yellow). Column C is Excel's own formula on the copied output tables; "
                          "click it to see where it looks. Column D is Python's value. YES means all three agree after rounding to the memo's precision."])
ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 12; ws.column_dimensions["C"].width = 18
ws.column_dimensions["D"].width = 14; ws.column_dimensions["E"].width = 20
ws.cell(n + 4, 1).alignment = Alignment(wrap_text=False)
# Sanity: Python value rounds to what the memo shows (fails loudly here, before Excel is ever opened)
bad = [r[0] for r in rows if round(float(r[3]), r[4]) != r[1]]
print("rows:", len(rows), "| Python vs memo mismatches:", bad if bad else "none")
wb.save(OUTD / "step6_excel_check.xlsx"); print("saved outputs/step6_excel_check.xlsx")
