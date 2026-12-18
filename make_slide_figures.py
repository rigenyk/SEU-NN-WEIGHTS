# Redraws the four slide figures from the saved CSVs.
# Usage: python make_slide_figures.py <data folder> <output folder>
import csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

data_dir = sys.argv[1]
out_dir = sys.argv[2]

CRIMSON, DARK, MID, LIGHT, INK, MUTED = "#990000", "#2B2B2B", "#8C8C8C", "#C9C9C9", "#1F1F1F", "#5A5A5A"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.grid": True, "grid.color": "#E4E4E4", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "savefig.dpi": 200, "legend.frameon": False})

# first line of summary.txt is "Baseline accuracy: 97.44%"
first_line = open(f"{data_dir}/summary.txt").readline()
base = float(first_line.split(":")[1].strip().rstrip("%"))

with open(f"{data_dir}/exp1_bit_position.csv") as f:
    exp1 = list(csv.DictReader(f))
with open(f"{data_dir}/exp2_num_upsets.csv") as f:
    exp2 = list(csv.DictReader(f))
with open(f"{data_dir}/exp3_mitigation.csv") as f:
    exp3 = list(csv.DictReader(f))


# Fig 1: mean accuracy by bit position
bits = np.arange(32)
colors, acc = [], []
for b in bits:
    if b == 31:
        colors.append(DARK)
    elif b >= 23:
        colors.append(CRIMSON)
    else:
        colors.append(LIGHT)
    vals = []
    for row in exp1:
        if int(row["bit"]) == b:
            vals.append(float(row["accuracy"]))
    acc.append(np.mean(vals))
acc = np.array(acc) * 100

fig, ax = plt.subplots(figsize=(11, 3.9))
ax.bar(bits, acc, color=colors, width=0.72)
ax.axhline(base, color=MUTED, ls="--", lw=1.2)
ax.annotate(f"bit 30: {acc[30]:.1f}%", (30, acc[30] / 2), xytext=(25.5, 45), fontsize=15, color=CRIMSON,
            fontweight="bold", ha="right", va="center",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=CRIMSON, lw=1.2),
            arrowprops=dict(arrowstyle="-", color=CRIMSON, lw=1.2))
ax.set(xticks=bits, ylim=(0, 118), yticks=range(0, 101, 20), xlim=(-0.8, 31.8),
       xlabel="Bit position (0 = lowest mantissa bit, 31 = sign)", ylabel="Mean accuracy (%)")
ax.tick_params(axis="x", labelsize=11)
legend = [Patch(color=LIGHT, label="mantissa (0–22)"), Patch(color=CRIMSON, label="exponent (23–30)"),
          Patch(color=DARK, label="sign (31)"), Line2D([], [], color=MUTED, ls="--", label=f"baseline {base:.2f}%")]
ax.legend(handles=legend, loc="upper left", ncol=4, fontsize=13)
fig.tight_layout()
fig.savefig(f"{out_dir}/deck_fig1.png")
plt.close(fig)


# Fig 2: outcome share by bit field (stacked horizontal bars)
fields = ["mantissa", "exponent", "sign"]
outcomes = ["masked", "SDC", "detected"]
out_color = {"masked": LIGHT, "SDC": CRIMSON, "detected": DARK}

fig, ax = plt.subplots(figsize=(7.4, 3.6))
for i, field in enumerate(fields):
    res = [row["outcome"] for row in exp1 if row["field"] == field]
    left = 0
    for o in outcomes:
        v = np.mean([x == o for x in res]) * 100
        ax.barh(i, v, left=left, color=out_color[o], height=0.58, edgecolor="white", linewidth=2)
        if v >= 6:  # only label segments wide enough to hold text
            text_color = INK if o == "masked" else "white"
            ax.text(left + v / 2, i, f"{v:.1f}%", ha="center", va="center", fontsize=14, color=text_color)
        left += v
ax.set(yticks=range(3), yticklabels=fields, xlim=(0, 100), xlabel="Share of single-bit upsets (%)")
ax.invert_yaxis()
ax.grid(axis="y", visible=False)
ax.legend(handles=[Patch(color=out_color[o], label=o) for o in outcomes], loc="lower center",
          bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=13)
fig.tight_layout()
fig.savefig(f"{out_dir}/deck_fig2.png")
plt.close(fig)


# Fig 3: accuracy vs number of random upsets
ks = sorted(set(int(row["k_upsets"]) for row in exp2))
mean, q1, q3 = [], [], []
for k in ks:
    vals = []
    for row in exp2:
        if int(row["k_upsets"]) == k:
            vals.append(float(row["accuracy"]))
    mean.append(np.mean(vals) * 100)
    q1.append(np.percentile(vals, 25) * 100)
    q3.append(np.percentile(vals, 75) * 100)

fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.fill_between(ks, q1, q3, color=CRIMSON, alpha=0.12, lw=0, label="middle 50% of runs")
ax.plot(ks, mean, color=CRIMSON, lw=2.5, marker="o", ms=8, label="mean of 30 runs")
ax.axhline(base, color=MUTED, ls="--", lw=1.2, label="baseline")
ax.axhline(10, color=MUTED, ls=":", lw=1.2, label="random guessing (10%)")
for i in range(len(ks)):
    k, v = ks[i], mean[i]
    # move the first two labels below the line and the k=100 label to the right so they don't overlap
    if i < 2:
        ax.annotate(f"{v:.0f}%", (k, v), xytext=(0, -22), textcoords="offset points",
                    ha="center", va="baseline", fontsize=13, color=INK)
    elif k == 100:
        ax.annotate(f"{v:.0f}%", (k, v), xytext=(30, 0), textcoords="offset points",
                    ha="center", va="center", fontsize=13, color=INK)
    else:
        ax.annotate(f"{v:.0f}%", (k, v), xytext=(0, 12), textcoords="offset points",
                    ha="center", va="baseline", fontsize=13, color=INK)
ax.set_xscale("log")
ax.set_xticks(ks, [str(k) for k in ks])
ax.set(ylim=(0, 112), yticks=range(0, 101, 20), xlabel="Random single-bit upsets in weight memory", ylabel="Accuracy (%)")
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.6), fontsize=12)
fig.tight_layout()
fig.savefig(f"{out_dir}/deck_fig3.png")
plt.close(fig)


# Fig 4: mitigation comparison, single-bit vs 2-bit upsets
ks = sorted(set(int(row["k_events"]) for row in exp3))
schemes = ["Unprotected", "SEC-DED", "Selective TMR"]
line_color = {"Unprotected": CRIMSON, "SEC-DED": DARK, "Selective TMR": MID}
marker = {"Unprotected": "o", "SEC-DED": "s", "Selective TMR": "^"}
fill = {"Unprotected": CRIMSON, "SEC-DED": "white", "Selective TMR": MID}

fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), sharey=True)
for ax, fault, title in zip(axes, ["SBU", "MBU"], ["Single-bit upsets", "2-bit adjacent upsets (MBU)"]):
    for name in schemes:
        y = []
        for k in ks:
            vals = []
            for row in exp3:
                if row["scheme"] == name and row["fault"] == fault and int(row["k_events"]) == k:
                    vals.append(float(row["accuracy"]))
            y.append(np.mean(vals) * 100)
        ax.plot(ks, y, color=line_color[name], marker=marker[name], ms=10, mfc=fill[name], mew=2, lw=2.5, label=name)
    ax.axhline(base, color=MUTED, ls="--", lw=1.2)
    ax.set_xscale("log")
    ax.set_xticks(ks, [str(k) for k in ks])
    ax.set(ylim=(0, 105), yticks=range(0, 101, 20), xlabel="Upset events")
    ax.set_title(title, fontsize=15, color=INK, loc="left")
axes[0].set_ylabel("Mean accuracy (%)")
axes[0].legend(loc="lower left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out_dir}/deck_fig4.png")
plt.close(fig)

print("done")
