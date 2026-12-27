"""Burndown of the course work. Remaining estimated hours, docs/10 section 10.7.

    python docs/capstone/figures/burndown.py      # needs: pip install matplotlib
A task counts only when it is merged (0 or 100%).
"""
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TOTAL = 277.3
plan = [(date(2026, 12, 14), 0), (date(2026, 12, 20), 14.5), (date(2026, 12, 27), 82.8),
        (date(2027, 1, 10), 46.3), (date(2027, 1, 24), 39.5), (date(2027, 2, 7), 52.7),
        (date(2027, 2, 21), 41.5)]
done = [(date(2026, 12, 14), 0), (date(2026, 12, 19), 14.5),   # DIP-28
        (date(2026, 12, 23), 32.6),                            # DIP-15, DIP-17, DIP-20
        (date(2026, 12, 24), 14.7),                            # DIP-18
        (date(2026, 12, 26), 17.0),                            # DIP-16, DIP-31
        (date(2026, 12, 27), 16.5)]                            # DIP-29


def remaining(steps):
    left, result = TOTAL, []
    for day, hours in steps:
        left -= hours
        result.append((day, max(left, 0)))
    return zip(*result)


fig, ax = plt.subplots(figsize=(7.2, 3), dpi=200)
ax.plot(*remaining(plan), color="#8a8f98", ls="--", marker="o", ms=3, label="Plan (end of sprint)")
x, y = remaining(done)
ax.step(x, y, where="post", color="#1f4fbf", lw=2, label="Actual (merged tasks)")
ax.annotate(f"{y[-1]:.1f} h on 27 Dec", (x[-1], y[-1]), xytext=(10, 6), textcoords="offset points",
            color="#1f4fbf", fontsize=9)
ax.set_ylabel("Remaining, estimated hours")
ax.set_ylim(0, 300)
ax.set_xticks([d for d, _ in plan], [f"{d:%d %b}" for d, _ in plan], fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#e6e8eb")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(Path(__file__).with_suffix(".png"))
