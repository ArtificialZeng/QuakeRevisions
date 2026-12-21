"""Draw the two update series from the frozen metadata. Requires matplotlib."""

import csv
from pathlib import Path
from datetime import datetime
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

base = Path(__file__).resolve().parent
with (base / "versions.csv").open(encoding="utf8") as f:
    rows = list(csv.DictReader(f))
bg, ink, teal, rust, muted = "#f8f8f3", "#132e3c", "#006e69", "#b64122", "#49626a"
fig = plt.figure(figsize=(13, 4.3), dpi=170, facecolor=bg)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 30)
ax.set_ylim(0, 10)
ax.axis("off")


def label(x, y, s, c=ink, siz=12, w="normal", ha="left"):
    ax.text(x, y, s, ha=ha, va="center", color=c, weight=w, fontsize=siz)


label(
    1,
    9.03,
    "MANDALAY    /    28 MAR 2025       •       USGS     us7000pn9s",
    teal,
    11,
    "bold",
)
label(1, 7.96, "The origin time printed on map 13 was six hours early", ink, 22, "bold")
label(
    1,
    6.84,
    "Each block shows one archived update, in creation order. The timestamp comes from the product metadata.",
    muted,
    12,
)
for k, (ty, title) in enumerate([("shakemap", "ShakeMap"), ("losspager", "PAGER")]):
    y = 4.85 - 1.57 * k
    series = [q for q in rows if q["product"] == ty]
    assert len(series) == 24
    label(1, y, title, ink, 13, "bold")
    for i, r in enumerate(series):
        flag = int(r["six_hour_early"])
        x = 5.21 + i
        ax.add_patch(
            FancyBboxPatch(
                (x - 0.446, y - 0.55),
                0.892,
                1.1,
                boxstyle="round,pad=0.,rounding_size=0.1",
                facecolor=rust if flag else teal,
                edgecolor="none",
            )
        )
        label(
            x,
            y,
            r["version"] if k == 0 else str(i + 1),
            "white",
            10.5,
            "bold",
            "center",
        )
        if k == 0 and r["version"] in ("13", "15"):
            ax.plot([x], [y + 0.81], marker="v", markersize=7, color=ink)
label(1, 1.90, "06:20 UTC", teal, 12, "bold")
label(4.28, 1.90, "00:20 UTC", rust, 12, "bold")
label(
    7.88,
    1.90,
    "Triangles mark maps reproduced in UN reports (13) and exam material (15).",
    ink,
    12,
)
label(
    1,
    0.84,
    "ShakeMap labels are version numbers. Version 17 has two updates. PAGER labels are sequence numbers.",
    muted,
    11,
)
fig.savefig(base / "timeline.png")
