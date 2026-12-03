"""Regenerate the practice chart or, with --ga4, the public-data chart."""

import argparse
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


def plot_ga4():
    with (ROOT / "results/ga4-funnel.csv").open(newline="") as input_file:
        results = {row["segment"]: row for row in csv.DictReader(input_file)}

    fig, ax = plt.subplots(figsize=(10.8, 6.2), facecolor="#F6F7FA")
    ax.set_facecolor("#F6F7FA")
    fig.subplots_adjust(left=.105, right=.935, top=.72, bottom=.20)
    fig.text(.104, .918, "The biggest loss came before the cart",
             fontsize=25, fontweight="bold", color="#142136")
    fig.text(.105, .853, "Share of sessions reaching the next step, by device",
             fontsize=13, color="#41516A")

    steps = tuple(zip(stages, stages[1:]))
    for (segment, colour), offset in zip(colours.items(), (-.17, .17)):
        row = results[segment]
        values = [100 * int(row[after]) / int(row[before]) for before, after in steps]
        bars = ax.bar([i + offset for i in range(len(steps))], values, width=.31,
                      color=colour, label=segment.title())
        ax.bar_label(bars, labels=[f"{value:.1f}%" for value in values], padding=5,
                     color=colour, fontsize=11, fontweight="bold")

    ax.set_ylim(0, 66)
    ax.set_yticks([0, 15, 30, 45, 60])
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_xticks(range(len(steps)), ("View → cart", "Cart → checkout", "Checkout → purchase"))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#D9DFE9")
    ax.tick_params(axis="both", length=0, labelsize=11, colors="#43516A", pad=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.03), frameon=False, ncols=2, fontsize=11.5)

    compared = sum(int(results[segment]["views"]) for segment in colours)
    fig.text(.105, .085,
             f"Google’s obfuscated GA4 sample  •  1–30 Jan 2021 UTC  •  {compared:,} sessions shown",
             fontsize=10.5, color="#4A5870")
    fig.savefig(ROOT / "results/ga4-checkout-funnel.png", dpi=155)
    plt.close(fig)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ga4", action="store_true", help="Plot the saved public GA4 results")
if parser.parse_args().ga4:
    plot_ga4()
    raise SystemExit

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
