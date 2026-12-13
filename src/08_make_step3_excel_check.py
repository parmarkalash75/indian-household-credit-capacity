"""Step 3 Excel check: coefficients, a formula calculator that must reproduce Python, and a fit-check chart."""
import sys, pathlib, json
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.styles import Font, PatternFill

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
coef = pd.read_csv(OUT / "step3_engel_coefficients.csv")
fit = pd.read_csv(OUT / "step3_fit_check_by_bin.csv")
ci_path = OUT / "step3_bootstrap_ci.csv"
if ci_path.exists():   # uncertainty ranges from src/06b_bootstrap.py
    ci = pd.read_csv(ci_path, dtype={"tau": str})
    coef["tau_s"] = coef.tau.astype(str)
    coef = coef.merge(ci.rename(columns={"tau": "tau_s"}), on=["area", "share", "tau_s"], how="left").drop(columns="tau_s")
refs = json.load(open(OUT / "step3_reference_household.json"))
br = pd.read_csv(OUT / "step3_free_cash_by_spending_level.csv")
MED = {a: int(br[(br.area == a) & (br.MPCE_percentile == "p50")].MPCE.iloc[0]) for a in ["Rural", "Urban"]}
bold, inp = Font(bold=True), PatternFill("solid", fgColor="FFF2CC")
wb = Workbook()

ws = wb.active; ws.title = "Read me"
for r in ["Step 3 Excel check (Engel curves)",
          "1. Calculator sheet: the yellow cells are inputs. Column F (Excel formulas) must equal column G (Python). Column H says YES.",
          "2. Change a yellow cell (e.g. MPCE 8000). The shares and free cash update. Higher MPCE -> lower food share = Engel's law.",
          "3. Fit check sheet: the chart compares the model's median line with the observed median in 20 spending groups.",
          "Formula used: share = a + b x LN(MPCE) + c x LN(household size). Free cash = MPCE x size x (1 - share)."]:
    ws.append([r])
ws["A1"].font = Font(bold=True, size=13); ws.column_dimensions["A"].width = 120

wc = wb.create_sheet("Coefficients")
cols = ["area", "share", "tau", "a_const", "b_lnMPCE", "c_lnHHsize", "pred_share_at_median_hh",
        "budget_elasticity_at_median_hh"] + [c for c in ["b_se", "b_ci95_lo", "b_ci95_hi"] if c in coef]
wc.append(cols)
for r in coef[cols].itertuples(index=False):
    wc.append([v if not isinstance(v, float) else round(v, 6) for v in r])
for c in wc[1]: c.font = bold
rowof = {(r.area, r.share, str(r.tau)): i + 2 for i, r in enumerate(coef.itertuples())}

wk = wb.create_sheet("Calculator")
wk.append(["Area", "Rural", "", "Urban"]); 
wk.append(["MPCE (Rs per person per month)", MED["Rural"], "", MED["Urban"]])
wk.append(["Household size", refs["Rural"]["median_hh_size"], "", refs["Urban"]["median_hh_size"]])
for c in ["B2", "B3", "D2", "D3"]: wk[c].fill = inp
wk.append([]); wk.append(["Area", "Share", "Quantile", "Share (Excel)", "", "Free cash Rs (Excel)", "Free cash Rs (Python)", "Match?"])
for c in wk[5]: c.font = bold
r = 6
for area, col in [("Rural", "B"), ("Urban", "D")]:
    for share in ["food_share", "ess_broad_share", "ess_main_share"]:
        for tau in ["0.1", "0.25", "0.5", "0.75", "0.9", "OLS"]:
            k = rowof[(area, share, tau)]
            f_share = f"=Coefficients!D{k}+Coefficients!E{k}*LN(${col}$2)+Coefficients!F{k}*LN(${col}$3)"
            wk.append([area, share, tau, f_share])
            wk[f"D{r}"].number_format = "0.0%"
            if share != "food_share" and tau != "OLS":
                basket = "broad (central)" if share == "ess_broad_share" else "main (sensitivity)"
                py = br[(br.area == area) & (br.basket == basket) & (br.MPCE_percentile == "p50")]
                wk[f"F{r}"] = f"=${col}$2*${col}$3*(1-MIN(D{r},1))"; wk[f"F{r}"].number_format = "#,##0"
                wk[f"G{r}"] = int(py[f"free_cash_if_essentials_at_p{int(float(tau)*100)}"].iloc[0])
                wk[f"H{r}"] = f'=IF(${col}$2<>{MED[area]},"(inputs changed)",IF(ABS(ROUND(F{r},0)-G{r})<=1,"YES","NO"))'
            r += 1
wk["J5"] = "Note: column G is Python's answer at the default inputs (MPCE rounded to whole rupees), so after you change a yellow cell column H shows '(inputs changed)'."
for c, wdt in zip("ABCDEFGH", [30, 18, 10, 14, 4, 20, 20, 16]): wk.column_dimensions[c].width = wdt

wf = wb.create_sheet("Fit check")
f = fit[(fit.share == "ess_broad_share") & (fit.tau == 0.5)].copy()
wf.append(["Broad essentials share, median (p50). Observed = weighted median in each of 20 equal-population spending groups; Predicted = model line."])
wf.append(["area", "group", "median MPCE", "observed", "predicted", "gap (pp)"])
for c in wf[2]: c.font = bold
for x in f.itertuples():
    wf.append([x.area, x.bin, round(x.median_MPCE), round(x.observed, 4), round(x.predicted, 4), round(x.gap_pp, 2)])
for area, start, anchor in [("Rural", 3, "H2"), ("Urban", 23, "H20")]:
    ch = ScatterChart(); ch.title = f"{area}: broad essentials share, observed vs model (median)"
    ch.x_axis.title = "MPCE (Rs)"; ch.y_axis.title = "share"; ch.height, ch.width = 8, 16
    xs = Reference(wf, min_col=3, min_row=start, max_row=start + 19)
    for col, nm in [(4, "observed"), (5, "model")]:
        s = Series(Reference(wf, min_col=col, min_row=start, max_row=start + 19), xs, title=nm)
        if nm == "observed": s.marker.symbol = "circle"; s.graphicalProperties.line.noFill = True
        ch.series.append(s)
    wf.add_chart(ch, anchor)
wb.save(OUT / "step3_excel_check.xlsx"); print("excel written")
