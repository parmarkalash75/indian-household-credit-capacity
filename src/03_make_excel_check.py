"""Make an Excel file so the weighted average MPCE can be re-checked by hand with SUMPRODUCT."""
import sys, pathlib
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = pathlib.Path(sys.argv[1])
hh = pd.read_csv(ROOT / "data/hh_mpce_excl_imputed_rent.csv", dtype={"State": str, "Sector": str})
codes = pd.read_excel(ROOT / "raw/documentation/tabulation_state_code.xlsx", dtype=str)
names = dict(zip(codes["st"].str.zfill(2), codes["astn"]))
hh["State"] = hh.State.str.zfill(2)
df = pd.DataFrame({
    "Area": hh.Sector.map({"1": "Rural", "2": "Urban"}),
    "State": hh.State.map(names),
    "Weight (households represented)": hh.w.round(2),
    "Household size": hh.P_F,
    "Monthly household spending (Rs)": hh.TE.round(2),
    "MPCE (Rs per person per month)": hh.MPCE.round(2),
})
n = len(df) + 1
wb = Workbook(write_only=False)
ck = wb.active; ck.title = "Check"
data = wb.create_sheet("Households")
data.append(list(df.columns))
for r in df.itertuples(index=False):
    data.append(list(r))
rng = lambda col: f"Households!${col}$2:${col}${n}"
A, B, C, D, E = rng("A"), rng("B"), rng("C"), rng("D"), rng("E")
ck["A1"] = "Step 1 Excel check: weighted average MPCE"; ck["A1"].font = Font(bold=True, size=14)
ck.append([])
ck.append(["", "Rural", "Urban"])
ck.append(["Our weighted average MPCE (formula)",
           f'=SUMPRODUCT(({A}="Rural")*{C}*{E})/SUMPRODUCT(({A}="Rural")*{C}*{D})',
           f'=SUMPRODUCT(({A}="Urban")*{C}*{E})/SUMPRODUCT(({A}="Urban")*{C}*{D})'])
ck.append(["MoSPI published (press note, 27 Dec 2024)", 4122, 6996])
ck.append(["Gap %", "=(B4/B5-1)*100", "=(C4/C5-1)*100"])
ck.append(["Pass? (within 1%)", '=IF(ABS(B6)<=1,"PASS","FAIL")', '=IF(ABS(C6)<=1,"PASS","FAIL")'])
ck.append([])
ck.append(["Simple (unweighted) average MPCE, for contrast",
           f'=AVERAGEIF({A},"Rural",Households!$F$2:$F${n})', f'=AVERAGEIF({A},"Urban",Households!$F$2:$F${n})'])
ck.append([])
ck.append(["How the formula works: each household's total spending is multiplied by its weight (how many real households it stands for) and added up;"])
ck.append(["that is divided by (weight x household size) added up, i.e. the number of people represented. Result = spending per person per month."])
ck.append(["Sikkim and Chhattisgarh can be checked the same way by adding (Households!B2:B... = \"Sikkim\") inside each SUMPRODUCT."])
ck.column_dimensions["A"].width = 52; ck.column_dimensions["B"].width = 14; ck.column_dimensions["C"].width = 14
for c in "ABCDEF": data.column_dimensions[c].width = 22
out = ROOT / "outputs/step1_excel_check.xlsx"
wb.save(out); print("saved", out, "rows", len(df))
