"""Step 4 charts (matplotlib, a few seconds). Reads only outputs/ files."""
import sys, pathlib, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
CAT8 = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]  # fixed order
BLUES = ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
SRC = "Source: MoSPI HCES 2023-24 unit-level data, 2,61,953 households, survey-weighted. Own analysis."
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})
rs = FuncFormatter(lambda v, _: f"₹{v:,.0f}")

C = json.load(open(OUT / "step4_segment_centres.json"))
K = C["K"]
names = {c["segment"]: c.get("name", c["segment"]) for c in C["centres"]}
col = {c["segment"]: CAT8[i] for i, c in enumerate(C["centres"])}
P = pd.read_csv(OUT / "step4_segment_profiles.csv", index_col=0).drop(index="name").astype(float).T
segs = [c["segment"] for c in C["centres"]]

def finish(fig, title, note, path):
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(0.01, 0.005, SRC + (" " + note if note else ""), fontsize=7.5, color=MUTED)
    fig.savefig(OUT / path, dpi=200, bbox_inches="tight"); plt.close(fig); print("saved", path)

# Chart 1: choosing k
ck = pd.read_csv(OUT / "step4_choose_k.csv")
fig, axs = plt.subplots(1, 3, figsize=(13, 3.8))
for ax, (c, lab) in zip(axs, [("cost_drop_vs_previous_k", "Cost fall from one more segment"),
                              ("silhouette", "Silhouette (higher = better separated)"),
                              ("stability_mean", "Stability across 10 village re-draws (ARI)")]):
    ax.plot(ck.k, ck[c], color=CAT8[0], lw=2, marker="o", ms=6, markeredgecolor="white")
    if c == "stability_mean":
        ax.vlines(ck.k, ck.stability_min, ck[c], color=CAT8[0], lw=1, alpha=0.5)
    ax.axvline(K, color=MUTED, ls=":", lw=1)
    ax.set_title(lab, loc="left", fontsize=10, color=INK); ax.set_xlabel("Number of segments (k)")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    if c != "silhouette": ax.yaxis.set_major_formatter(PercentFormatter(1.0) if c.startswith("cost") else FuncFormatter(lambda v, _: f"{v:.2f}"))
fig.tight_layout(rect=(0, 0.06, 1, 0.93))
finish(fig, f"How many segments? Chosen: k = {K} (dotted line)", "Stability: thin line down to the worst of 10 re-draws.",
       "step4_chart1_choosing_k.png")

# Chart 2: segment map
fig, ax = plt.subplots(figsize=(9.5, 6))
for i, s in enumerate(sorted(segs, key=lambda q: P.loc[q, "median_MPCE"])):
    x, y, n = P.loc[s, "median_MPCE"], P.loc[s, "median_ess_share_broad"], P.loc[s, "households_crore"]
    ax.scatter(x, y, s=n * 220, color=col[s], alpha=0.85, edgecolor="white", lw=2, zorder=3)
    r = np.sqrt(n * 220) / 2 + 6            # bubble radius in points, plus a gap
    # label above for bubbles whose neighbours sit below-left, otherwise below (avoids overlaps)
    dy, va = (r, "bottom") if i % 2 == 0 else (-r, "top")
    ax.annotate(f"{s} {names[s]}\n{n:.1f} cr households", (x, y), xytext=(0, dy),
                textcoords="offset points", ha="center", va=va, fontsize=8.5, color=INK)
ax.set_xscale("log"); ax.xaxis.set_major_formatter(rs); ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
ax.set_xticks([2000, 3000, 5000, 8000, 13000])
ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
ax.set_xlabel("Median monthly spending per person (MPCE), log scale"); ax.set_ylabel("Median share of budget on broad essentials")
ax.grid(color=GRID); ax.set_axisbelow(True); ax.margins(x=0.12, y=0.25)
finish(fig, "The segments: how well off, and how much of the budget essentials take", "Bubble area = households.",
       "step4_chart2_segment_map.png")

# Chart 3: free cash range by segment
fig, ax = plt.subplots(figsize=(10, 0.65 * (K + 1) + 1.5))
rows = segs + ["All India"]
for i, s in enumerate(rows[::-1]):
    p = P.loc[s]; c = col.get(s, MUTED)
    ax.hlines(i, p.fc_broad_p10, p.fc_broad_p90, color=c, lw=2)
    ax.hlines(i, p.fc_broad_p25, p.fc_broad_p75, color=c, lw=9, alpha=0.9)
    ax.scatter(p.fc_broad_median, i, s=70, color="white", edgecolor=INK, lw=1.5, zorder=3)
    ax.text(p.fc_broad_p90 + 120, i, f"median ₹{p.fc_broad_median:,.0f}", va="center", fontsize=8.5, color=INK)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{s} {names.get(s, '')}".strip() for s in rows[::-1]], color=INK)
ax.xaxis.set_major_formatter(rs); ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
ax.set_xlabel("Household free cash per month after broad essentials")
finish(fig, "Free cash by segment: thick bar = middle half of households, thin line = p10 to p90", "", "step4_chart3_free_cash_by_segment.png")

# Chart 4: EMI preview heat table (broad basket)
E = pd.read_csv(OUT / "step4_emi_preview_by_segment.csv")
E = E[E.basket == "broad"].set_index("segment").drop(columns="basket").loc[rows]
fig, ax = plt.subplots(figsize=(9, 0.55 * len(rows) + 1.6))
from matplotlib.colors import LinearSegmentedColormap
cm = LinearSegmentedColormap.from_list("b", BLUES)
ax.imshow(E.values, cmap=cm, vmin=0, vmax=1, aspect="auto")
for i in range(E.shape[0]):
    for j in range(E.shape[1]):
        v = E.values[i, j]
        ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=9.5, color="white" if v > 0.55 else INK)
ax.set_xticks(range(E.shape[1])); ax.set_xticklabels([c.replace("≥", "at least ") for c in E.columns])
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{s} {names.get(s, '')}".strip() for s in rows], color=INK)
ax.tick_params(length=0); [sp.set_visible(False) for sp in ax.spines.values()]
ax.set_xticks(np.arange(-.5, E.shape[1]), minor=True); ax.set_yticks(np.arange(-.5, len(rows)), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0)
finish(fig, "Preview: share of households whose broad free cash is at least ₹X a month",
       "Not the market size: Step 5 decides how much of free cash can safely go to an EMI.", "step4_chart4_emi_preview_by_segment.png")
