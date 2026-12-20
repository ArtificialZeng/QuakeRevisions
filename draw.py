"""Regenerate the figures from the evidence tables. Requires matplotlib and a Chinese font."""

import csv
from datetime import datetime
import math
import os
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import patches as m
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

root = Path(__file__).resolve().parent


def rows(name):
    with open(root / "data" / (name + ".csv"), encoding="utf-8-sig", newline="") as s:
        return list(csv.DictReader(s))


cn = next(
    (
        p
        for p in [
            os.environ.get("CJK_FONT", ""),
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "C:/Windows/Fonts/msyh.ttc",
        ]
        if p and Path(p).is_file()
    ),
    None,
)
if not cn:
    raise RuntimeError("Set CJK_FONT to a local font supporting Chinese.")
font = FontProperties(fname=cn)
navy, paper, ink, dim, slate, ivory = (
    "#0b2132",
    "#f8f8f4",
    "#102d3b",
    "#536a72",
    "#b1c8d4",
    "#f4f8fa",
)
aqua = "#64dfce"
gold = "#f7be59"


def canvas(h, bg):
    global fig, ax
    fig = plt.figure(figsize=(12, h / 100), dpi=170, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 1200), ylim=(h, 0))
    ax.axis("off")


def text(x, y, s, size=15, c=ink, a="left", mono=False, bold=False):
    opts = (
        dict(family="DejaVu Sans Mono", weight="bold" if bold else "normal")
        if mono
        else dict(fontproperties=font)
    )
    ax.text(x, y, str(s), va="center", ha=a, fontsize=size, color=c, **opts)


def rule(x, y, x2, y2, c, w=1, style="-"):
    ax.add_line(
        Line2D([x, x2], [y, y2], lw=w, c=c, ls=style, solid_capstyle="round", zorder=1)
    )


def circ(x, y, r, c, edge="none", width=1):
    ax.add_patch(m.Circle((x, y), r, fc=c, ec=edge, lw=width, zorder=2))


def box(x, y, w, h, c):
    ax.add_patch(m.Rectangle((x, y), w, h, color=c, linewidth=0))


def save(name):
    file = root / "figures" / (name + ".png")
    file.parent.mkdir(exist_ok=True)
    fig.savefig(file, dpi=170)
    if os.getenv("PREVIEW"):
        fig.savefig(Path(os.environ["PREVIEW"]) / (name + ".png"), dpi=73)
    plt.close(fig)


pal = {"green": "#4dd2b4", "yellow": "#ffde6b", "orange": "#ff9956", "red": "#fc7278"}
labels = dict(zip(pal, "绿黄橙红"))
updates = rows("all_steps")


def qinghai():
    steps = [x for x in updates if x["event"] == "us7000e54r"]
    values = [(steps[0], "a")] + [(r, "b") for r in steps]
    assert len(values) == 6
    canvas(538, navy)
    text(
        51,
        46,
        "QUAKE REVISIONS    /    QINGHAI     2021.05.21  UTC",
        13,
        aqua,
        mono=True,
        bold=True,
    )
    text(50, 104, "青海南部地震，六版报告都是橙色", 28, ivory)
    text(
        52,
        156,
        "到震后第 96 小时，死亡人数估计从黄转橙。综合颜色没有跟着变。",
        16,
        slate,
    )
    for i, (r, part) in enumerate(values):
        x = 350 + i * 151
        text(
            x, 223, format(float(r["hours_" + part]), ".2f"), 15, ivory, "center", True
        )
        if i == 5:
            box(x - 56, 247, 112, 211, "#183f50")
    text(53, 223, "震后小时", 14, slate)
    for j, (field, name) in enumerate(
        [
            ("level", "综合颜色"),
            ("economic", "经济损失估计"),
            ("mortality", "死亡人数估计"),
        ]
    ):
        y = 283 + j * 70
        text(53, y, name, 16, ivory)
        rule(350, y, 1105, y, "#42616f", 1.6)
        for i, (r, part) in enumerate(values):
            x = 350 + i * 151
            level = r[field + "_" + part]
            circ(x, y, 22, pal[level])
            text(x, y, labels[level], 13, navy, "center")
    rule(53, 471, 1147, 471, "#385562")
    text(
        53,
        503,
        "每列是一份有颜色的报告，按版本先后等距排列。两项估计中较高的等级决定综合颜色。",
        12.7,
        slate,
    )
    text(1148, 503, "USGS  /  PAGER", 12.5, ivory, "right", True)
    save("qinghai")


def changes():
    canvas(454, paper)
    text(52, 44, "84 场地震里，哪些变化从总颜色上看不出来？", 23, ink)
    text(
        53,
        96,
        "每个符号代表一次分项跨档。两个分项可以在同一次更新里一起跨档。",
        14,
        dim,
    )
    for j, (field, nm) in enumerate(
        [("mortality_change", "死亡人数估计"), ("economic_change", "经济损失估计")]
    ):
        y = 198 + j * 124
        items = [r for r in updates if r[field] == "1"]
        steady = sum(r["display_change"] == "0" for r in items)
        text(52, y - 13, nm, 16)
        text(53, y + 23, f"{steady} 次总颜色未变", 13, "#924128")
        for i in range(len(items)):
            x = 281 + i * 28
            if i < steady:
                circ(x, y, 11, "#b34529")
                rule(x - 5, y, x + 5, y, paper, 2.5)
            else:
                box(x - 9, y - 9, 18, 18, "#16716b")
        text(1146, y, len(items), 18, ink, "right", True, True)
    rule(53, 258, 1146, 258, "#ced9d8")
    circ(63, 408, 10, "#b34529")
    rule(58, 408, 68, 408, paper, 1.8)
    text(86, 408, "总颜色未变", 13)
    box(285, 399, 18, 18, "#16716b")
    text(316, 408, "总颜色也变了", 13)
    text(
        1147, 408, "2020–2025   /   368 组相邻版本   /   USGS PAGER", 12.7, dim, "right"
    )
    save("component-changes")


if __name__ == "__main__":
    qinghai()
    changes()
