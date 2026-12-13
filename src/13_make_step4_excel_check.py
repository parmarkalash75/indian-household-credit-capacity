"""
Step 4 Excel check: outputs/step4_excel_check.xlsx
  Assign     : 200 random households. Excel standardises their numbers, measures the distance to every
               segment centre with its own formulas, picks the nearest, and compares with Python.
  Centres    : the segment centres and the standardisation means / standard deviations.
  Households : every household's weight, segment and broad free cash.
  Check      : segment shares and the "free cash >= ₹2,000" share recomputed with SUMIF/SUMIFS.
"""
import sys, pathlib, json
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter as L

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
KEY = ["FSU_Serial_No", "Second_Stage_Stratum_No", "Sample_Household_No"]
C = json.load(open(ROOT / "outputs/step4_segment_centres.json"))
K, G, NUM, CAT = C["K"], C["gamma"], C["numbers"], C["categories"]
df = pd.read_csv(ROOT / "data/hh_segment_features.csv", dtype={k: str for k in KEY + ["Sector", "State"]},
                 usecols=KEY + ["w", "free_cash_broad"] + NUM + CAT)
seg = pd.read_csv(ROOT / "data/hh_segments.csv", dtype={k: str for k in KEY})
df = df.merge(seg, on=KEY, validate="1:1")
P = pd.read_csv(ROOT / "outputs/step4_segment_profiles.csv", index_col=0).drop(index="name").astype(float).T
E = pd.read_csv(ROOT / "outputs/step4_emi_preview_by_segment.csv")
B = Font(bold=True); Y = PatternFill("solid", fgColor="FFF2CC")
wb = Workbook()

# ---- Centres ----
ws = wb.active; ws.title = "Centres"
ws.append(["segment", "name"] + [f"{n} (standardised)" for n in NUM] + CAT + [f"{n} (plain units)" for n in ["MPCE ₹", "essentials share", "household size", "share online"]])
for c in C["centres"]:
    ws.append([c["segment"], c.get("name", "")] + c["standardised_numbers"] + [c[x] for x in CAT] +
              [c["MPCE_rs"], c["ess_share_broad"], c["household_size"], c["internet_share"]])
r0 = K + 3
ws.cell(r0, 1, "weighted mean").font = B; ws.cell(r0 + 1, 1, "weighted sd").font = B; ws.cell(r0 + 2, 1, "gamma").font = B
for j in range(len(NUM)):
    ws.cell(r0, 3 + j, C["weighted_mean"][j]); ws.cell(r0 + 1, 3 + j, C["weighted_sd"][j])
ws.cell(r0 + 2, 3, G)
for c in ws[1]: c.font = B

# ---- Assign ----
wa = wb.create_sheet("Assign")
s = df.sample(200, random_state=4)
hdr = ["household"] + NUM + CAT + [f"z_{n}" for n in NUM] + [f"dist {c['segment']}" for c in C["centres"]] + ["Excel segment", "Python segment", "Match?"]
wa.append(hdr)
n0 = 1 + len(NUM) + len(CAT)                      # last raw column index
for i, row in enumerate(s.itertuples(), start=2):
    vals = ["-".join(getattr(row, k) for k in KEY)] + [getattr(row, n) for n in NUM] + [getattr(row, c) for c in CAT]
    for j, v in enumerate(vals, 1): wa.cell(i, j, v)
    zc = n0 + 1
    for j in range(len(NUM)):   # z = (x - mean) / sd
        m, sd = f"Centres!${L(3+j)}${r0}", f"Centres!${L(3+j)}${r0+1}"
        wa.cell(i, zc + j, f"=({L(2+j)}{i}-{m})/{sd}")
    dc = zc + len(NUM)
    zr = f"{L(zc)}{i}:{L(zc+len(NUM)-1)}{i}"
    for k in range(K):
        cr = 2 + k
        cent = f"Centres!$C${cr}:${L(2+len(NUM))}${cr}"
        mism = "+".join(f"({L(2+len(NUM)+q)}{i}<>Centres!${L(3+len(NUM)+q)}${cr})" for q in range(len(CAT)))
        wa.cell(i, dc + k, f"=SUMXMY2({zr},{cent})+Centres!$C${r0+2}*({mism})")
    dr = f"{L(dc)}{i}:{L(dc+K-1)}{i}"
    ec = dc + K
    wa.cell(i, ec, f'=INDEX(Centres!$A$2:$A${K+1},MATCH(MIN({dr}),{dr},0))')
    wa.cell(i, ec + 1, row.segment)
    wa.cell(i, ec + 2, f'=IF({L(ec)}{i}={L(ec+1)}{i},"YES","NO")')
wa.cell(203, ec + 1, "All match?").font = B
wa.cell(203, ec + 2, f'=IF(COUNTIF({L(ec+2)}2:{L(ec+2)}201,"YES")=200,"YES","NO")').font = B
for c in wa[1]: c.font = B

# ---- Households ----
wh = wb.create_sheet("Households")
wh.append(["household", "weight", "segment", "free_cash_broad"])
for row in df.itertuples():
    wh.append(["-".join(getattr(row, k) for k in KEY), row.w, row.segment, row.free_cash_broad])
N = len(df) + 1

# ---- Check ----
wc = wb.create_sheet("Check", 0)
wc.append(["Step 4 Excel check. Column B/C are Excel formulas over the Households sheet; D/E are Python's answers."]); wc["A1"].font = B
wc.append([])
wc.append(["segment", "share of households (Excel)", "free cash ≥ ₹2,000 (Excel)", "share (Python)", "≥ ₹2,000 (Python)", "Match?"])
for c in wc[3]: c.font = B
eb = E[E.basket == "broad"].set_index("segment")
for i, sg in enumerate([c["segment"] for c in C["centres"]], start=4):
    wc.cell(i, 1, sg)
    wc.cell(i, 2, f'=SUMIF(Households!$C$2:$C${N},A{i},Households!$B$2:$B${N})/SUM(Households!$B$2:$B${N})')
    wc.cell(i, 3, f'=SUMIFS(Households!$B$2:$B${N},Households!$C$2:$C${N},A{i},Households!$D$2:$D${N},">=2000")/SUMIF(Households!$C$2:$C${N},A{i},Households!$B$2:$B${N})')
    wc.cell(i, 4, float(P.loc[sg, "share_of_households"])); wc.cell(i, 5, float(eb.loc[sg, "≥₹2,000"]))
    wc.cell(i, 6, f'=IF(AND(ABS(B{i}-D{i})<0.0001,ABS(C{i}-E{i})<0.0001),"YES","NO")')
    for col in (2, 3, 4, 5): wc.cell(i, col).number_format = "0.0%"
r = 4 + K + 1
wc.cell(r, 1, "Assign sheet: Excel picks the same segment as Python for all 200 households?").font = B
wc.cell(r, 6, f"=Assign!{L(ec+2)}203")
for col, wd in zip("ABCDEF", [16, 26, 26, 16, 18, 10]): wc.column_dimensions[col].width = wd
wb.save(ROOT / "outputs/step4_excel_check.xlsx"); print("saved outputs/step4_excel_check.xlsx")
