"""Step 5 charts (matplotlib, a few seconds). Reads only outputs/ files from src/14_tam_sam_som.py."""
import sys, pathlib, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
CAT8 = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SRC = "Source: MoSPI HCES 2023-24 unit-level data, 2,61,953 households, survey-weighted. Own analysis."
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
rs = FuncFormatter(lambda v, _: f"₹{v:,.0f}")
cr = FuncFormatter(lambda v, _: f"{v:.0f} cr")

def finish(fig, title, note, path):
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(0.01, 0.005, SRC + (" " + note if note else ""), fontsize=7.5, color=MUTED, wrap=True)
    fig.savefig(OUT / path, dpi=200, bbox_inches="tight"); plt.close(fig); print("saved", path)

P = pd.read_csv(OUT / "step5_emi_price_table_central.csv")
A = pd.read_csv(OUT / "step5_funnel_all_scenarios.csv")
C = json.load(open(OUT / "step4_segment_centres.json"))
names = {c["segment"]: c.get("name", c["segment"]) for c in C["centres"]}
segs = [c["segment"] for c in C["centres"]]

# Chart 1: the demand curve: TAM, SAM, SOM against the EMI, with 95% bootstrap bands
fig, ax = plt.subplots(figsize=(9.5, 5.5))
for lvl, lab, c in [("TAM", "TAM: free cash covers the EMI", CAT8[0]),
                    ("SAM_online", "…and someone in the household is online", CAT8[2]),
                    ("SAM", "SAM: …already pays online and has an earning activity", CAT8[1]),
                    ("SOM_high", "SOM: capped at one large lender's scale (11.9 million)", CAT8[6])]:
    ax.fill_between(P.emi_rs, P[f"{lvl}_lo95"], P[f"{lvl}_hi95"], color=c, alpha=0.25, lw=0)
    ax.plot(P.emi_rs, P[f"{lvl}_crore_hh"], color=c, lw=2, marker="o", ms=5, markeredgecolor="white", label=lab)
ax.xaxis.set_major_formatter(rs); ax.yaxis.set_major_formatter(cr)
ax.set_xlabel("Monthly EMI"); ax.set_ylabel("Households (crore)")
ax.set_ylim(0, 30); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.axhline(29.17, color=MUTED, ls=":", lw=1); ax.text(5000, 29.4, "All households 29.17 cr", ha="right", fontsize=8, color=MUTED)
ax.legend(frameon=False, fontsize=8.5, loc="upper right", bbox_to_anchor=(1, 0.95))
finish(fig, "Who can afford a ₹X monthly EMI? Central case: broad essentials, EMI fits inside free cash",
       "Shaded bands: 95% range from 1,000 re-draws of the survey's villages and blocks (very narrow).", "step5_chart1_demand_curve.png")

# Chart 2: funnel at ₹1,000 and ₹2,000
fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), sharex=True)
lvls = [("All", None), ("TAM", "TAM"), ("SAM_online", "Online"), ("SAM", "SAM"), ("SOM_high", "SOM (large-lender scale)"), ("SOM_low", "SOM (mid-size lender scale)")]
for ax, X in zip(axs, [1000, 2000]):
    r = P[P.emi_rs == X].iloc[0]
    vals = [29.167] + [r[f"{l}_crore_hh"] for l, _ in lvls[1:]]
    labs = ["All households", "TAM", "…online", "SAM", "SOM, large-lender scale", "SOM, mid-size scale"]
    y = np.arange(len(vals))[::-1]
    ax.barh(y, vals, color=[MUTED, CAT8[0], CAT8[2], CAT8[1], CAT8[6], CAT8[6]], alpha=0.9)
    for yi, v in zip(y, vals):
        ax.text(v + 0.3, yi, f"{v:.2f} cr ({100*v/29.167:.0f}%)", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(y); ax.set_yticklabels(labs); ax.set_title(f"EMI ₹{X:,}", loc="left", fontsize=11, color=INK)
    ax.xaxis.set_major_formatter(cr); ax.set_xlim(0, 36); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
fig.tight_layout(rect=(0, 0.07, 1, 0.92))
finish(fig, "The funnel: from every household to one lender's reachable book",
       "SOM caps: Moneyview 11.9 million cumulative borrowers (Jun 2026 KPI certificate); Kissht 2.87 million active (9M FY26, via DRHP summary).",
       "step5_chart2_funnel.png")

# Chart 3: how much the assumptions move TAM and SAM (scenario fan)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
sty = {("broad", "100pct"): (CAT8[0], "-", "Broad essentials, EMI ≤ 100% of free cash (central)"),
       ("broad", "50pct"): (CAT8[0], "--", "Broad essentials, EMI ≤ 50% of free cash (stress)"),
       ("main", "100pct"): (CAT8[3], "-", "Main essentials, EMI ≤ 100% of free cash (upper bound)"),
       ("main", "50pct"): (CAT8[3], "--", "Main essentials, EMI ≤ 50% of free cash")}
for ax, lvl in zip(axs, ["TAM", "SAM"]):
    for (bk, ck), (c, ls, lab) in sty.items():
        d = A[(A.basket == bk) & (A.cap == ck) & (A.level == lvl) & (A.segment == "All")].sort_values("emi")
        ax.plot(d.emi, d.households / 1e7, color=c, ls=ls, lw=2, label=lab)
    ax.set_title(lvl, loc="left", fontsize=11, color=INK); ax.xaxis.set_major_formatter(rs); ax.yaxis.set_major_formatter(cr)
    ax.set_xlabel("Monthly EMI"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.set_ylim(0, 30)
axs[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.tight_layout(rect=(0, 0.07, 1, 0.92))
finish(fig, "The essentials list and the safety buffer matter far more than sampling error",
       "50% buffer is an assumption by analogy with RBI's 50%-of-income repayment cap (Microfinance Master Direction 2022).",
       "step5_chart3_scenarios.png")

# Chart 4: SAM share by segment across EMI levels
fig, ax = plt.subplots(figsize=(9.5, 5.2))
for i, s in enumerate(segs):
    d = A[(A.basket == "broad") & (A.cap == "100pct") & (A.level == "SAM") & (A.segment == s)].sort_values("emi")
    ax.plot(d.emi, d.share_of_households, color=CAT8[i], lw=2, marker="o", ms=4, markeredgecolor="white", label=f"{s} {names[s]}")
ax.xaxis.set_major_formatter(rs); ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.set_xlabel("Monthly EMI"); ax.set_ylabel("Share of the segment's households in SAM"); ax.set_ylim(0, 0.75)
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, fontsize=8.5, loc="upper right")
finish(fig, "Where the serviceable market sits: SAM share by segment", "Central case.", "step5_chart4_sam_by_segment.png")
