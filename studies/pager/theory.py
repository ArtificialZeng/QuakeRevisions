"""Independent reimplementation of the public USGS/PAGER (081a55f) bin arithmetic. No project dependency."""

from math import log, erfc, sqrt, fsum
from itertools import combinations
from collections import Counter


def cdf(x):
    return erfc(-x / sqrt(2)) / 2


def theory(total, G, money, mode="source"):
    # Source data are in dollars (economic) or count (fatality).
    cut = (0, 1, 10, 100, 1_000, 10_000, 100_000, 10**12)
    amount = total / 1_000_000 if money else total
    eps = 1e-5
    x = amount + eps
    eff = 1.7613 if x < 1 and G > 1.7 else G
    if x < 0.001 and mode == "source":
        x = 0.5
    if mode == "candidate":
        x = max(0.1, x)
    p = [cdf((log(t + eps) - log(x)) / eff) for t in cut]
    return [b - a for a, b in zip(p, p[1:])], x, eff


def fields(a, l, money):
    scheme = "economic" if money else "fatality"
    n = l["empirical_" + scheme]["total_dollars" if money else "total_fatalities"]
    g = a[scheme]["gvalue"]
    output = [b["probability"] for b in a[scheme]["bins"]]
    assert len(output) == 7
    predicted, x, ge = theory(n, g, money)
    uncorrected = theory(n, g, money, mode="no_floor")[0]
    return {
        "n": n,
        "g": g,
        "eff": ge,
        "location": x,
        "category": a[scheme]["level"],
        "p0": output[0],
        "upper": fsum(output[1:]),
        "residual": 1 - fsum(output),
        "no_floor": fsum(uncorrected[1:]),
        "error": max(abs(a - b) for a, b in zip(predicted, output)),
        "all": output,
    }


def rank(a, restrict=True):
    n = Counter()
    for x, y in combinations(a, 2):
        if restrict and (x["eff"] != y["eff"] or max(x["n"], y["n"]) > 999989):
            continue
        x, y = sorted([x, y], key=lambda v: v["n"])
        if y["n"] == x["n"]:
            continue
        n["all"] += 1
        r = (
            "tied"
            if abs(x["upper"] - y["upper"]) <= 1e-12
            else "inverted" if x["upper"] > y["upper"] else "increasing"
        )
        n[r] += 1
        if x["n"] < 990 <= y["n"]:
            n["cross"] += 1
            n["cross_" + r] += 1
            if y["n"] < 499990:
                n["forced"] += 1
                n["forced_" + r] += 1
    return dict(n)


def consecutive(rows):
    for x, y in zip(rows, rows[1:]):
        if x["id"] != y["id"]:
            continue
        if (x["n"] < 990) == (y["n"] < 990):
            continue
        low, high = sorted((x, y), key=lambda r: r["n"])
        yield {
            "id": x["id"],
            "from": x["key"],
            "to": y["key"],
            "d1": x["n"],
            "d2": y["n"],
            "g1": x["g"],
            "g2": y["g"],
            "p1": x["upper"],
            "p2": y["upper"],
            "sameG": x["g"] == y["g"],
            "sameEff": x["eff"] == y["eff"],
            "green": x["category"] == y["category"] == "green",
            "inv": low["upper"] > high["upper"] + 1e-12,
            "gap": low["upper"] - high["upper"],
        }
