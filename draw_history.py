"""Static scientific figure for the event table, no network access."""

import os, csv, sys, math
from pathlib import Path
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import Rectangle
from matplotlib.colors import to_hex

fonts = ([os.environ["CJK_FONT"]] if os.environ.get("CJK_FONT") else []) + [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
path = next(p for p in fonts if Path(p).exists())
font = fm.FontProperties(fname=path)
fig = plt.figure(figsize=(13.6, 11.6), dpi=156, facecolor="#f8f8f4")
ax = fig.add_axes([0, 0, 1, 1])
ax.set(xlim=(0, 1360), ylim=(1160, 0))
ax.axis("off")
ink = "#122A36"
sub = "#405967"
line = "#d2dcde"


def label(x, y, s, size=11.3, col=ink, an="left", latin=False, weight="normal"):
    kw = (
        dict(fontfamily="DejaVu Sans", weight=weight)
        if latin
        else dict(fontproperties=font)
    )
    ax.text(x, y, s, fontsize=size, ha=an, va="center", color=col, **kw)


def box(x, y, w, h, c):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=c, edgecolor="none"))


C = {"green": "#17876e", "yellow": "#f0c536", "orange": "#e37822", "red": "#b33343"}
L = {"green": "绿", "yellow": "黄", "orange": "橙", "red": "红"}
regions = [
    "牙买加近海",
    "千岛群岛",
    "阿拉斯加",
    "爱琴海",
    "日本福岛近海",
    "日本宫城近海",
    "阿拉斯加",
    "墨西哥",
    "日本福岛近海",
    "菲律宾",
    "土耳其",
    "印度尼西亚",
    "日本能登半岛",
    "新疆",
    "花莲近海",
    "堪察加近海",
    "青藏高原南部",
    "堪察加东部",
    "堪察加近海",
    "堪察加近海",
]
a = [
    r
    for r in csv.DictReader(
        open(Path(__file__).parent / "data/paths.csv", encoding="utf8")
    )
    if r["any_change"] == "1"
]
assert len(a) == len(regions) == 20
status = {
    r["event"]: int(r["constant"])
    for r in csv.DictReader(
        open(Path(__file__).parent / "data/status.csv", encoding="utf8")
    )
}
T = [15, 60, 360, 1440, 4320, 10080]


def x(t):
    return 445 + 622 * math.log(t / 15) / math.log(10080 / 15)


label(
    53,
    45,
    "01    /    USGS   •   PAGER      2020 – 2025",
    11,
    "#13685d",
    latin=True,
    weight="bold",
)
label(53, 98, "地震发生后的一周，损失评估怎样改变？", 26)
label(
    54,
    148,
    "全球 84 场 7.0 级及以上地震中，20 场的综合损失等级有过调整。下图逐一列出这 20 场。",
    14,
    sub,
)
label(
    55,
    198,
    "每一段从这一级别首次出现画到下次变色，或震后第七天。横轴为对数刻度。",
    11.7,
    sub,
)
for i, (k, c) in enumerate(C.items()):
    xx = 940 + i * 92
    box(xx, 190, 20, 14, c)
    label(xx + 28, 197, L[k], 11.7)
for u, h in [(53, "日期 · UTC"), (185, "震区"), (362, "震级"), (1111, "变化顺序")]:
    label(u, 249, h, 11, sub)
for t, l in zip(T, ["15 分钟", "1 小时", "6 小时", "1 天", "3 天", "7 天"]):
    label(x(t), 249, l, 10.2, sub, "center")
    box(x(t), 272, 1, 731, line)
box(53, 270, 1256, 1.3, "#91a4aa")
for i, (v, place) in enumerate(zip(a, regions)):
    y = 291 + 36.3 * i
    route = [(q.split("@")[0], float(q.split("@")[1])) for q in v["path"].split(",")]
    if place == "日本能登半岛" or v["event"] == "us7000qvw5":
        box(31, y - 12, 5, 24, ink)
    label(53, y, v["origin_utc"][:10], 11, latin=True)
    label(185, y, place, 11.3)
    label(366, y, format(float(v["magnitude"]), ".1f"), 11, latin=True)
    for j, (k, t) in enumerate(route):
        end = route[j + 1][1] if j + 1 < len(route) else 10080
        box(x(t), y - 8, x(end) - x(t), 16, C[k])
    label(1111, y, " → ".join(L[q[0]] for q in route), 11.6)
    box(53, y + 18, 1256, 0.6, line)
box(53, 1013, 1256, 1, "#91a4aa")
label(
    53,
    1047,
    "其中 15 场的首周有色版本始终显示相同震级。图中震级取当前首选目录，分级取每一版的产品记录。",
    12.5,
)
label(
    53,
    1083,
    "PAGER 用死亡人数和经济损失两项估计中较高的一档作为综合等级。图中不计待定版本，时间取产品更新时间。",
    11.5,
    sub,
)
label(
    53,
    1118,
    "资料来自美国地质调查局 ComCat 历史版本。左侧标出能登半岛和堪察加两个案例。较早的同色更新已合并，日期按世界时。",
    11,
    sub,
)
out = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path(__file__).parent / "figures/first-week.png"
)
fig.savefig(out, dpi=155, facecolor=fig.get_facecolor())
plt.close(fig)
