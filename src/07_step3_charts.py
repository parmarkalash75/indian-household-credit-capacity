"""Step 3 charts (PNG, for the memo). Reads outputs/step3_*.csv written by 06_engel_quantile.py."""
import sys, pathlib, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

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
TAUS = [0.1, 0.25, 0.5, 0.75, 0.9]
BLUES = ["#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]   # ordinal blue ramp, light -> dark
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False})
rupee = FuncFormatter(lambda v, _: f"₹{v:,.0f}")
pct = FuncFormatter(lambda v, _: f"{v:.0f}%")
SRC = "Source: MoSPI HCES 2023-24 unit-level data; survey-weighted quantile regression. Household of 4."

def line(area, share, tau, M, N=4.0):
    b = coef[(coef.area == area) & (coef.share == share) & (coef.tau.astype(str) == str(tau))].iloc[0]
    return b.a_const + b.b_lnMPCE * np.log(M) + b.c_lnHHsize * np.log(N)

def engel_chart(share, title, fname, ylab):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, area in zip(axes, ["Rural", "Urban"]):
        f = fit[(fit.area == area) & (fit.share == share)]
        lo, hi = f.median_MPCE.min(), f.median_MPCE.max()
        M = np.exp(np.linspace(np.log(lo), np.log(hi), 100))
        for tau, col in zip(TAUS, BLUES):
            y = 100 * line(area, share, tau, M)
            ax.plot(M, y, color=col, lw=2, label=f"p{int(tau*100)}")
            ax.text(M[-1] * 1.04, y[-1], f"p{int(tau*100)}", color=INK, va="center", fontsize=8.5)
            g = f[f.tau == tau]
            ax.scatter(g.median_MPCE, 100 * g.observed, s=22, color=col, edgecolor="white", lw=1, zorder=3)
        ax.axvline(refs[area]["median_MPCE"], color=MUTED, lw=1, ls=":")
        ax.set_xscale("log"); ax.xaxis.set_major_formatter(rupee); ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
        ax.set_xticks([1500, 3000, 6000, 12000, 24000]); ax.set_xlim(lo * 0.9, hi * 1.35)
        ax.yaxis.set_major_formatter(pct); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_title(f"{area}  (dotted line = median person, ₹{refs[area]['median_MPCE']:,.0f})", fontsize=10, color=INK, loc="left")
        ax.set_xlabel("Monthly spending per person (MPCE), log scale")
    axes[0].set_ylabel(ylab)
    axes[0].legend(title="Quantile of share", frameon=False, fontsize=8.5, title_fontsize=8.5, loc="lower left")
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, color=INK, fontweight="bold")
    fig.text(0.01, 0.005, SRC + " Lines = model; dots = observed in 20 equal-population spending groups.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(OUT / fname, dpi=200); plt.close(fig)

engel_chart("food_share", "Engel's law holds at every point of the distribution: food share falls as households get richer",
            "step3_chart1_food_engel_curves.png", "Food as % of household spending")
engel_chart("ess_broad_share", "Broad essentials take most of the budget at every income level, and the share falls only slowly",
            "step3_chart2_essentials_broad_engel_curves.png", "Broad essentials as % of spending")
engel_chart("ess_main_share", "Sensitivity: main essentials list",
            "step3_chart2b_essentials_main_engel_curves.png", "Main essentials as % of spending")

# Chart 3: slope by quantile with bootstrap 95% intervals
if "b_ci95_lo" in coef:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    names = {"food_share": "Food", "ess_broad_share": "Essentials, broad", "ess_main_share": "Essentials, main"}
    cols = {"food_share": "#2370cd", "ess_broad_share": "#e8710a", "ess_main_share": "#6b6b6b"}
    for ax, area in zip(axes, ["Rural", "Urban"]):
        for k, (share, nm) in enumerate(names.items()):
            c = coef[(coef.area == area) & (coef.share == share) & (coef.tau.astype(str) != "OLS")].copy()
            t = c.tau.astype(float) + (k - 1) * 0.012
            k2 = 100 * np.log(2)   # percentage points per doubling of spending per person
            ax.errorbar(t, k2 * c.b_lnMPCE, yerr=[k2 * (c.b_lnMPCE - c.b_ci95_lo), k2 * (c.b_ci95_hi - c.b_lnMPCE)],
                        color=cols[share], marker="o", ms=5, lw=2, capsize=3, label=nm)
        ax.axhline(0, color=MUTED, lw=1); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_xticks(TAUS); ax.set_xticklabels([f"p{int(t*100)}" for t in TAUS])
        ax.set_title(area, loc="left", fontsize=10, color=INK)
    axes[0].set_ylabel("Change in share (percentage points)\nwhen spending per person doubles")
    fig.supxlabel("Quantile of the share (p90 = households with the heaviest load for their income)", fontsize=10, color=INK, y=0.035)
    axes[0].legend(frameon=False, fontsize=8.5)
    fig.suptitle("How fast each share falls with income, by quantile (bars = 95% bootstrap range)", x=0.01, ha="left",
                 fontsize=12.5, color=INK, fontweight="bold")
    fig.text(0.01, 0.005, SRC.replace(" Household of 4.", "") + " Bootstrap: 100 re-draws of villages/blocks.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95)); fig.savefig(OUT / "step3_chart3_slopes_by_quantile.png", dpi=200); plt.close(fig)

# Chart 4: broad free cash for a household of 4, by spending level, at three points of the essentials distribution
br = pd.read_csv(OUT / "step3_free_cash_by_spending_level.csv")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, area in zip(axes, ["Rural", "Urban"]):
    b = br[(br.area == area) & (br.basket == "broad (central)")].sort_values("MPCE")
    for colname, col, lab in [("free_cash_if_essentials_at_p10", BLUES[0], "Light essentials load (p10)"),
                              ("free_cash_if_essentials_at_p50", BLUES[2], "Typical (p50)"),
                              ("free_cash_if_essentials_at_p90", BLUES[4], "Heavy essentials load (p90)")]:
        ax.plot(b.MPCE, b[colname], color=col, lw=2, marker="o", ms=4, label=lab)
    tk = b[~b.MPCE_percentile.isin(["p5", "p10"])]   # p5/p10 sit too close to p25 to label
    ax.set_xticks(tk.MPCE); ax.set_xticklabels([f"{p}\n₹{m:,.0f}" for p, m in zip(tk.MPCE_percentile, tk.MPCE)], fontsize=8)
    ax.axvline(refs[area]["median_MPCE"], color=MUTED, lw=1, ls=":")
    ax.yaxis.set_major_formatter(rupee)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title(area, loc="left", fontsize=10, color=INK)
axes[0].set_ylabel("Household free cash per month (broad list)")
fig.supxlabel("Monthly spending per person (MPCE), at percentiles of people in each area", fontsize=10, color=INK, y=0.035)
axes[0].legend(frameon=False, fontsize=8.5)
fig.suptitle("Free cash a household of 4 has left, by spending level (model, broad essentials)", x=0.01, ha="left",
             fontsize=12.5, color=INK, fontweight="bold")
fig.text(0.01, 0.005, SRC + " Dotted line = median person.", fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.07, 1, 0.95)); fig.savefig(OUT / "step3_chart4_free_cash_by_spending_level.png", dpi=200); plt.close(fig)
print("charts written")
