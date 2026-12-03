"""Regenerate the shareable chart from results/funnel.csv using Matplotlib."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
stages = ("views", "carts", "checkouts", "purchases")
labels = ("Viewed item", "Added to cart", "Started checkout", "Purchased")
colours = {"desktop": "#2156B5", "mobile": "#A54515"}

with (ROOT / "results/funnel.csv").open(newline="") as input_file:
    rows = {row["segment"]: row for row in csv.DictReader(input_file)}

fig, ax = plt.subplots(figsize=(10.8, 6.2), facecolor="#F6F7FA")
ax.set_facecolor("#F6F7FA")
fig.subplots_adjust(left=.105, right=.925, top=.73, bottom=.18)
fig.text(.104, .917, "Checkout funnel by device", fontsize=27, fontweight="bold", color="#142136")
fig.text(.105, .855, "Share of sessions that viewed an item and completed each step",
         fontsize=13, color="#41516A")

for segment, colour in colours.items():
    row = rows[segment]
    share = [int(row[stage]) / int(row["views"]) for stage in stages]
    legend = f"{segment.title()}  (n = {row['views']})"
    ax.plot(labels, share, "o-", lw=3, ms=8, color=colour,
            markeredgewidth=1.4, markeredgecolor="#F6F7FA", label=legend)
    for index, value in enumerate(share[1:], start=1):
        offset = 12 if segment == "desktop" else -21
        ax.annotate(f"{value:.1%}", (index, value), xytext=(0, offset),
                    textcoords="offset points", ha="center", color=colour,
                    fontsize=10.5, fontweight="bold")

ax.set_ylim(0, 1.09)
ax.set_xlim(-.16, 3.18)
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set_yticks([0, .25, .50, .75, 1])
ax.set_axisbelow(True)
ax.grid(axis="y", color="#D9DFE9")
ax.tick_params(axis="both", length=0, labelsize=11, colors="#43516A", pad=10)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.04), frameon=False, ncols=2, fontsize=11.5)
fig.text(.105, .07, "Synthetic practice dataset  •  400 sessions  •  Steps in order within 30 minutes",
         fontsize=11, color="#4A5870")
fig.savefig(ROOT / "results/checkout-funnel.png", dpi=155)
plt.close(fig)
