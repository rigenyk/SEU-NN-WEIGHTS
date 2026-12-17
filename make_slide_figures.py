"""Re-render the four result figures for the slide deck (IU crimson + grays, large type, no embedded titles)."""
import csv, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

R = sys.argv[1]; OUT = sys.argv[2]
CRIMSON, DARK, MID, LIGHT, INK, MUTED = "#990000", "#2B2B2B", "#8C8C8C", "#C9C9C9", "#1F1F1F", "#5A5A5A"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.grid": True, "grid.color": "#E4E4E4", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "savefig.dpi": 200, "legend.frameon": False})
BASE = float(open(f"{R}/summary.txt").readline().split(":")[1].strip().rstrip("%"))

def rows(name):
    with open(f"{R}/{name}") as fh: return list(csv.DictReader(fh))

def field(b): return "sign" if b == 31 else ("exponent" if b >= 23 else "mantissa")
FIELD_C = {"mantissa": LIGHT, "exponent": CRIMSON, "sign": DARK}

# Fig 1: mean accuracy by bit
e1 = rows("exp1_bit_position.csv"); bits = np.arange(32)
acc = np.array([np.mean([float(r["accuracy"]) for r in e1 if int(r["bit"]) == b]) for b in bits]) * 100
fig, ax = plt.subplots(figsize=(11, 3.9))
ax.bar(bits, acc, color=[FIELD_C[field(b)] for b in bits], width=0.72)
ax.axhline(BASE, color=MUTED, ls="--", lw=1.2)
ax.annotate(f"bit 30: {acc[30]:.1f}%", (30, acc[30] / 2), xytext=(25.5, 45), fontsize=15, color=CRIMSON,
            fontweight="bold", ha="right", va="center",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=CRIMSON, lw=1.2),
            arrowprops=dict(arrowstyle="-", color=CRIMSON, lw=1.2))
ax.set(xticks=bits, ylim=(0, 118), yticks=range(0, 101, 20), xlim=(-0.8, 31.8),
       xlabel="Bit position (0 = lowest mantissa bit, 31 = sign)", ylabel="Mean accuracy (%)")
ax.tick_params(axis="x", labelsize=11)
ax.legend(handles=[Patch(color=LIGHT, label="mantissa (0–22)"), Patch(color=CRIMSON, label="exponent (23–30)"),
                   Patch(color=DARK, label="sign (31)"),
                   Line2D([], [], color=MUTED, ls="--", label=f"baseline {BASE:.2f}%")],
          loc="upper left", ncol=4, fontsize=13)
fig.tight_layout(); fig.savefig(f"{OUT}/deck_fig1.png"); plt.close(fig)

# Fig 2: outcomes by field (stacked horizontal bars, 3 rows)
fields = ["mantissa", "exponent", "sign"]; outs = ["masked", "SDC", "detected"]
OUT_C = {"masked": LIGHT, "SDC": CRIMSON, "detected": DARK}
frac = {f: [np.mean([r["outcome"] == o for r in e1 if r["field"] == f]) * 100 for o in outs] for f in fields}
fig, ax = plt.subplots(figsize=(7.4, 3.6))
for i, f in enumerate(fields):
    left = 0
    for o, v in zip(outs, frac[f]):
        ax.barh(i, v, left=left, color=OUT_C[o], height=0.58, edgecolor="white", linewidth=2)
        if v >= 6:
            ax.text(left + v / 2, i, f"{v:.1f}%", ha="center", va="center", fontsize=14,
                    color="white" if o != "masked" else INK)
        left += v
ax.set(yticks=range(3), yticklabels=["mantissa", "exponent", "sign"], xlim=(0, 100), xlabel="Share of single-bit upsets (%)")
ax.invert_yaxis(); ax.grid(axis="y", visible=False)
ax.legend(handles=[Patch(color=OUT_C[o], label=o) for o in outs], loc="lower center",
          bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=13)
fig.tight_layout(); fig.savefig(f"{OUT}/deck_fig2.png"); plt.close(fig)

# Fig 3: accuracy vs number of upsets
e2 = rows("exp2_num_upsets.csv"); ks = sorted({int(r["k_upsets"]) for r in e2})
m = [np.mean([float(r["accuracy"]) for r in e2 if int(r["k_upsets"]) == k]) * 100 for k in ks]
q1 = [np.percentile([float(r["accuracy"]) for r in e2 if int(r["k_upsets"]) == k], 25) * 100 for k in ks]
q3 = [np.percentile([float(r["accuracy"]) for r in e2 if int(r["k_upsets"]) == k], 75) * 100 for k in ks]
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.fill_between(ks, q1, q3, color=CRIMSON, alpha=0.12, lw=0, label="middle 50% of runs")
ax.plot(ks, m, color=CRIMSON, lw=2.5, marker="o", ms=8, label="mean of 30 runs")
ax.axhline(BASE, color=MUTED, ls="--", lw=1.2, label="baseline")
ax.axhline(10, color=MUTED, ls=":", lw=1.2, label="random guessing (10%)")
for i, (k, v) in enumerate(zip(ks, m)):
    off = (0, -22) if i < 2 else ((30, 0) if k == 100 else (0, 12))
    ax.annotate(f"{v:.0f}%", (k, v), xytext=off, textcoords="offset points",
                ha="center", va="center" if k == 100 else "baseline", fontsize=13, color=INK)
ax.set_xscale("log"); ax.set_xticks(ks, [str(k) for k in ks])
ax.set(ylim=(0, 112), yticks=range(0, 101, 20), xlabel="Random single-bit upsets in weight memory", ylabel="Accuracy (%)")
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.6), fontsize=12)
fig.tight_layout(); fig.savefig(f"{OUT}/deck_fig3.png"); plt.close(fig)

# Fig 4: mitigation comparison, two panels
e3 = rows("exp3_mitigation.csv"); K = sorted({int(r["k_events"]) for r in e3})
SC = {"Unprotected": (CRIMSON, "o", CRIMSON), "SEC-DED": (DARK, "s", "white"), "Selective TMR": (MID, "^", MID)}
fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), sharey=True)
for ax, fault, title in zip(axes, ["SBU", "MBU"], ["Single-bit upsets", "2-bit adjacent upsets (MBU)"]):
    for name, (c, mk, fc) in SC.items():
        y = [np.mean([float(r["accuracy"]) for r in e3 if r["scheme"] == name and r["fault"] == fault and int(r["k_events"]) == k]) * 100 for k in K]
        ax.plot(K, y, color=c, marker=mk, ms=10, mfc=fc, mew=2, lw=2.5, label=name)
    ax.axhline(BASE, color=MUTED, ls="--", lw=1.2)
    ax.set_xscale("log"); ax.set_xticks(K, [str(k) for k in K])
    ax.set(ylim=(0, 105), yticks=range(0, 101, 20), xlabel="Upset events")
    ax.set_title(title, fontsize=15, color=INK, loc="left")
axes[0].set_ylabel("Mean accuracy (%)")
axes[0].legend(loc="lower left", fontsize=13)
fig.tight_layout(); fig.savefig(f"{OUT}/deck_fig4.png"); plt.close(fig)
print("done")
