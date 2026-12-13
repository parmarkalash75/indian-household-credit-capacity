"""Step 6 final charts for the memo and README (matplotlib, a few seconds).

Reads only Step 4-5 output files through src/step6_facts.py. Titles state the takeaway and are built from the
numbers, so a chart can never say something the outputs don't.
Writes outputs/final/final_chart1..4 (.png at 200 dpi for the README, and small versions used by the memo).
"""
import sys, pathlib
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from step6_facts import load

F, names, P, A = load(ROOT)
OUT = ROOT / "outputs" / "final"; OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, GREEN, YELLOW, PURPLE, GREY = "#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#b5b5b5"
SRC = "Source: MoSPI HCES 2023-24 unit-level data (2,61,953 households, survey-weighted); own analysis."
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
rs = FuncFormatter(lambda v, _: f"₹{v:,.0f}")
cr = FuncFormatter(lambda v, _: f"{v:.0f} cr")


def ind(x, d=0):
    """Indian digit grouping: 178319 -> 1,78,319."""
    s = f"{x:.{d}f}"; whole, _, frac = s.partition(".")
    neg = whole.startswith("-"); whole = whole.lstrip("-")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return ("-" if neg else "") + whole + ("." + frac if frac else "")


MODE = {"m": "full"}


def finish(fig, title, sub, note, name):
    if MODE["m"] == "memo":
        fig.subplots_adjust(top=0.97, bottom=0.14)
        fig.savefig(OUT / f"{name}_memo.png", dpi=300, bbox_inches="tight"); plt.close(fig); print("saved", name, "(memo size)"); return
    fig.suptitle(title, x=0.01, y=0.995, ha="left", va="top", fontsize=12, color=INK, fontweight="bold")
    fig.text(0.01, 0.925, sub, fontsize=9, color=MUTED, ha="left", va="top")
    fig.text(0.01, 0.005, SRC + (" " + note if note else ""), fontsize=7, color=MUTED, ha="left", va="bottom", wrap=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    plt.close(fig); print("saved", name)


# ---------- Chart 1: demand curve, TAM and SAM with bootstrap bands, SOM ceiling ----------
def chart1(SIZE):
    fig, ax = plt.subplots(figsize=SIZE[0]); fig.subplots_adjust(top=0.84, bottom=0.2)
    x = P.emi_rs.values
    memo = MODE["m"] == "memo"
    for lv, lab, c in [("TAM", "TAM" if memo else "TAM: free cash covers the EMI", BLUE),
                       ("SAM", "SAM (pays online, earns)" if memo else "SAM: …and already pays online, has an earning activity", ORANGE)]:
        ax.fill_between(x, P[f"{lv}_lo95"], P[f"{lv}_hi95"], color=c, alpha=0.25, lw=0)
        ax.plot(x, P[f"{lv}_crore_hh"], color=c, lw=2, marker="o", ms=5, markeredgecolor="white", label=lab)
    ax.plot(x, P.SOM_high_crore_hh, color=PURPLE, lw=2, ls="--", label="SOM ceiling (one large lender)" if memo else f"SOM ceiling: one large lender ({F['moneyview_monetized_users_m']:.2f} million borrowers)")
    for emi in [1000, 2000]:
        for lv, c, dy in [("TAM", BLUE, 1.1), ("SAM", ORANGE, -2.0)]:
            v = F[f"{lv}_{emi}"]
            ax.annotate(f"{v:.1f} cr", (emi, v), xytext=(6, 4), textcoords="offset points", fontsize=8.5, ha="left", color=INK, fontweight="bold")
    ax.axhline(F["all_hh_cr"], color=MUTED, ls=":", lw=1)
    ax.text(5000, F["all_hh_cr"] + 0.4, f"All Indian households {F['all_hh_cr']:.2f} cr", ha="right", fontsize=7.5, color=MUTED)
    ax.xaxis.set_major_formatter(rs); ax.yaxis.set_major_formatter(cr); ax.set_xticks([e for e in x if e not in ((500, 750, 1500, 2500) if memo else (750,))]); ax.tick_params(axis="x", labelsize=7.5)
    ax.set_xlabel("Monthly EMI"); ax.set_ylabel("Households (crore)"); ax.set_ylim(0, 31)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1, 0.93))
    finish(fig, f"A ₹1,000 EMI fits {F['TAM_1000']:.1f} crore households; {F['SAM_1000']:.1f} crore are within a digital lender's reach",
           "Households able to pay each monthly EMI, central case (broad essentials list, EMI fits inside free cash)",
           f"Bands: 95% range from 1,000 re-draws of the survey's villages and blocks (±{F['TAM_1000_halfwidth_pct']:.1f}% on TAM at ₹1,000).",
           "final_chart1_demand_curve")

# ---------- Chart 2: scenarios side by side (SAM at ₹1,000 and ₹2,000) ----------
def chart2(SIZE):
    fig, ax = plt.subplots(figsize=SIZE[1]); fig.subplots_adjust(top=0.82, bottom=0.2, left=0.3)
    rows = [("stress", "Stress: EMI uses at most half of free cash", GREY),
            ("central", "Central: EMI fits inside free cash (broad list)", ORANGE),
            ("upper", "Upper bound: narrow essentials list", YELLOW)]
    ys = []
    for gi, emi in enumerate([1000, 2000]):
        for ri, (k, lab, c) in enumerate(rows):
            y = -(gi * 4.2 + ri); ys.append((y, lab))
            v, lo, hi = F[f"SAM_{emi}_{k}"], F[f"SAM_{emi}_{k}_lo"], F[f"SAM_{emi}_{k}_hi"]
            ax.barh(y, v, color=c, height=0.8, edgecolor="white", lw=2)
            ax.errorbar(v, y, xerr=[[v - lo], [hi - v]], color=INK, capsize=3, lw=1)
            ax.text(hi + 0.25, y, f"{v:.1f} cr", va="center", fontsize=8.5, color=INK, fontweight="bold" if k == "central" else "normal")
        ax.text(-0.02, -(gi * 4.2) + 0.85, f"SAM at a ₹{emi:,} EMI", transform=ax.get_yaxis_transform(), ha="right", fontsize=9.5, color=INK, fontweight="bold")
    ax.set_yticks([y for y, _ in ys]); ax.set_yticklabels([l for _, l in ys], fontsize=8)
    ax.xaxis.set_major_formatter(cr); ax.set_xlim(0, 15); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("Households (crore)")
    finish(fig, f"Assumptions move the ₹1,000 SAM from {F['SAM_1000_stress']:.1f} to {F['SAM_1000_upper']:.1f} crore; sampling error is tiny",
           "Digitally reachable market under three assumption sets; black whiskers are the 95% bootstrap range",
           f"Stress = 50% of free cash, by analogy with RBI's {F['rbi_mfi_cap_pct']:.0f}%-of-income cap for microfinance loans (2022). Upper bound = narrow essentials list (food, fuel, rent, education, health).",
           "final_chart2_scenarios")

# ---------- Chart 3: SAM at ₹1,000 by segment ----------
def chart3(SIZE):
    segs = sorted(names, key=lambda s: F[f"{s}_SAM_1000"])
    fig, ax = plt.subplots(figsize=SIZE[1]); fig.subplots_adjust(top=0.82, bottom=0.2, left=0.33)
    for i, s in enumerate(segs):
        v = F[f"{s}_SAM_1000"]; core = s in ("S4", "S5")
        ax.barh(i, v, color=ORANGE if core else GREY, height=0.7, edgecolor="white", lw=2)
        ax.text(v + 0.06, i, f"{v:.2f} cr  ·  {F[s + '_SAM_pct_1000']:.0f}% of the segment", va="center", fontsize=8, color=INK)
    ax.set_yticks(range(len(segs))); ax.set_yticklabels([f"{s} {names[s]}" for s in segs], fontsize=8.5)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f} cr")); ax.set_xlim(0, 6)
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.set_xlabel("Households in SAM at a ₹1,000 EMI (crore)")
    finish(fig, f"Urban salaried and rural farm and business families are {F['S4S5_share_SAM_1000_pct']:.0f}% of the ₹1,000 market",
           f"SAM at a ₹1,000 EMI by household segment (k-prototypes, Step 4); total {F['SAM_1000']:.1f} crore",
           f"Rural labour families (S3): {F['S3_TAM_pct_1000']:.0f}% can afford ₹1,000 but only {F['S3_SAM_pct_1000']:.0f}% are in SAM because few pay online.",
           "final_chart3_sam_by_segment")

# ---------- Chart 4: yearly repayment pool by EMI ----------
def chart4(SIZE):
    fig, ax = plt.subplots(figsize=SIZE[1]); fig.subplots_adjust(top=0.82, bottom=0.2)
    pool = P.SAM_annual_emi_capacity_rs_crore.values / 1e5  # ₹ lakh crore
    x = P.emi_rs.values
    xi = np.arange(len(x))
    ax.bar(xi, pool, color=[ORANGE if e == F["pool_peak_emi"] else GREY for e in x], width=0.7, edgecolor="white", lw=2)
    for i, v in enumerate(pool):
        ax.text(i, v + 0.03, f"{v:.2f}", ha="center", fontsize=8, color=INK, fontweight="bold" if x[i] == F["pool_peak_emi"] else "normal")
    ax.set_xticks(xi); ax.set_xticklabels([f"₹{e:,}" for e in x], fontsize=8)
    ax.set_ylabel("₹ lakh crore a year"); ax.set_ylim(0, 2.1); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_xlabel("Monthly EMI")
    finish(fig, f"Yearly repayment capacity of the SAM peaks at a ₹{F['pool_peak_emi']:,} EMI (₹{F['pool_peak_rs_crore']/1e5:.2f} lakh crore)",
           "SAM households × EMI × 12: the most the reachable market could repay in a year at each EMI (not a loan book or revenue)",
           "Below the peak the EMI is small; above it too few households can pay.",
           "final_chart4_repayment_pool")

# Full-size charts for the README and slides (titles, subtitles and sources printed on the chart)
for f in (chart1, chart2, chart3, chart4):
    f([(8, 4.6), (8, 4.2)])

# Small versions for the one-page memo: no title or source (the memo prints its own), larger text relative to size
MODE["m"] = "memo"
plt.rcParams.update({"font.size": 7.5})
SMALL = [(4.4, 2.85), (4.4, 2.7)]
for f in (chart1, chart2, chart3, chart4):
    f(SMALL)
