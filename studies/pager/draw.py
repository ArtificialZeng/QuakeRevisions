"""Regenerate two figures from the verified tables. Requires matplotlib and a CJK font."""

import sys, csv
from pathlib import Path
from statistics import median
from math import fsum
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.ticker import NullLocator
import numpy as np
from theory import theory

root = Path(__file__).resolve().parent
choices = [
    "STHeiti",
    "Heiti TC",
    "PingFang SC",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "Microsoft YaHei",
    "WenQuanYi Zen Hei",
]
names = {f.name for f in fm.fontManager.ttflist}
font = next((c for c in choices if c in names), None)
if font is None:
    raise RuntimeError("Install Noto Sans CJK SC for the optional figures")
mpl.rcParams.update(
    {
        "font.family": ["DejaVu Sans", font],
        "font.size": 13,
        "axes.unicode_minus": False,
        "figure.facecolor": "#f8f8f3",
        "axes.facecolor": "#f8f8f3",
        "text.color": "#132e3c",
    }
)
navy = "#132e3c"
teal = "#007c77"
red = "#be482b"
gray = "#536a72"


def read(fn):
    return list(
        csv.DictReader((root / "tables" / (fn + ".csv")).open(encoding="utf-8-sig"))
    )


def title(k, msg, note):
    f = plt.figure(figsize=(12, 6.9), dpi=165)
    f.text(0.064, 0.923, k, fontsize=11, weight="bold", color=teal)
    f.text(0.061, 0.843, msg, fontsize=23, weight="bold")
    f.text(0.063, 0.784, note, fontsize=13, color=gray)
    return f


def prep(a):
    a.set_axisbelow(True)
    a.grid(axis="y", color="#d9dfda", lw=0.85)
    for edge in a.spines.values():
        edge.set_visible(False)
    a.tick_params(which="both", length=0, pad=8, labelsize=12, colors=gray)


def clockplot():
    fig = title(
        "01    /    ARCHIVE REPLAY      •      USGS PAGER      /      2026",
        "模拟剔除“负耗时”记录，首版中位时间从 25 分钟变成 24 小时",
        "同一批地震、同一发震基准。仅改变选择首个可用版本的规则。横轴为对数刻度。",
    )
    allrows = read("selection")
    for i, (g, label) in enumerate([("allmid", "6 ≤ M < 7"), ("big", "M ≥ 7")]):
        d = [x for x in allrows if x["group"] == g and x["client"] == "3.5.4"]
        a = fig.add_axes([0.206, 0.462 - i * 0.283, 0.717, 0.222])
        prep(a)
        a.grid(False)
        a.set_xscale("log")
        a.set_xlim(7, 63000)
        a.set_xticks(
            [10, 30, 60, 360, 1440, 10080, 43200],
            (
                ["10 分", "30 分", "1 小时", "6 小时", "1 天", "7 天", "30 天"]
                if i
                else [""] * 7
            ),
        )
        a.xaxis.set_minor_locator(NullLocator())
        a.set_yticks([])
        a.set_ylim(-0.04, 1.12)
        for t in [10, 30, 60, 360, 1440, 10080, 43200]:
            a.axvline(t, color="#d8dfdb", lw=1, zorder=0)
        for key, c, y, l in [
            ("first_min", teal, 0.78, "完整历史"),
            ("after_filter_min", red, 0.22, "剔除后"),
        ]:
            arr = sorted(float(x[key]) for x in d)
            med = median(arr)
            a.scatter(
                arr,
                [y + ((j % 7) - 3) * 0.028 for j in range(len(arr))],
                s=21,
                color=c,
                alpha=0.5,
                lw=0,
                clip_on=False,
            )
            a.plot(med, y, "D", color=c, ms=10, mec="white", mew=1.5)
            a.text(
                -0.015,
                y,
                l,
                transform=a.get_yaxis_transform(),
                va="center",
                ha="right",
                color=c,
                fontsize=12,
            )
            a.text(
                med * 1.38,
                y + 0.07,
                (f"{med:.1f} 分钟" if med < 240 else f"{med/60:.2f} 小时"),
                ha="left",
                color=c,
                va="bottom",
                fontsize=13,
                weight="bold",
            )
        a.text(
            -0.23,
            0.56,
            label + "\n" + str(len(d)) + " 场",
            transform=a.transAxes,
            va="center",
            color=navy,
            fontsize=12.5,
        )
    fig.text(
        0.063,
        0.056,
        "每点一场，菱形为中位数。按首个版本的客户端 3.5.4 分组。两行均以 ComCat 首选震时计时。",
        fontsize=11.3,
        color=gray,
    )
    fig.savefig(root / "latency.png")
    plt.close(fig)


def probplot():
    f = title(
        "02    /    PROBABILITY BINS      •      USGS PAGER      /      2020 – 2026",
        "同一金额，在两套报告规则里意味着什么",
        "固定报告参数 G = 2.5。纵轴为经济损失达到百万美元的六个区间概率之和。",
    )
    a = f.add_axes([0.117, 0.213, 0.825, 0.49])
    prep(a)
    a.set_xlim(80, 1450000)
    a.set_xscale("log")
    a.set_ylim(-3, 61)
    a.set_xticks(
        [100, 990, 10000, 100000, 1000000], ["100", "990", "1 万", "10 万", "100 万"]
    )
    a.set_xlabel("经济模型输入（美元）", fontsize=12, labelpad=7)
    a.set_yticks([0, 10, 20, 30, 40, 50, 60], [str(i) + "%" for i in range(0, 61, 10)])

    def P(x, rule):
        return 100 * fsum(
            theory(x if rule == "source" or x >= 999990 else 0, 2.5, True, rule)[0][1:]
        )

    for c, rule, segments in [
        (red, "source", [(80, 989), (990, 999989)]),
        (teal, "candidate", [(80, 821829)]),
    ]:
        for l, h in segments:
            X = np.geomspace(l, h, 350)
            a.plot(X, [P(x, rule) for x in X], color=c, lw=3.1)
    a.plot(
        [989, 990], [P(989, "source"), P(990, "source")], linestyle=":", color=red, lw=2
    )
    a.axvspan(821829, 1097882, color="#e6e7de")
    a.text(917000, 55, "?", color=navy, ha="center", fontsize=14)
    a.text(110, 39, "历史规则", color=red, fontsize=13)
    a.text(8900, 13.1, "新版样本中的平台  9.56%", color=teal, fontsize=12.5)
    q = next(r for r in read("crossings") if r["id"] == "us7000qd1y")
    for col, x, y, txt in [
        ("1", 1660, 47, "第 2 版     723 美元    /    34.70%"),
        ("2", 5000, 28, "第 3 版     1,099 美元    /    0.0056%"),
    ]:
        u = int(q["d" + col])
        v = float(q["p" + col]) * 100
        a.scatter(
            u,
            v,
            marker="o",
            s=95,
            color=navy,
            edgecolor="white",
            zorder=4,
            clip_on=False,
        )
        a.annotate(
            txt,
            xy=(u, v),
            xytext=(x, y),
            ha="left",
            fontsize=12.5,
            arrowprops=dict(arrowstyle="-", color=gray, shrinkB=7, lw=1.3),
        )
    f.text(
        0.062,
        0.052,
        "圆点为 2025 年阿拉斯加同一场地震。灰带为新版切换位置尚未确定的范围。曲线只描述报告算法。",
        fontsize=11.3,
        color=gray,
    )
    f.savefig(root / "probability.png")
    plt.close(f)


if __name__ == "__main__":
    clockplot()
    probplot()
