"""Cross-check archived results, without importing either analysis module."""

from pathlib import Path
from zipfile import ZipFile
from datetime import datetime
from statistics import median, NormalDist
from itertools import groupby, combinations
from math import log, exp, fsum
from collections import Counter
import csv, json

if not __debug__:
    raise SystemExit("Assertions required")
root = Path(__file__).resolve().parent
z = ZipFile(root / "inputs.zip")
data = json.loads(z.read("index.json"))


def table(label):
    return list(
        csv.DictReader((root / "tables" / (label + ".csv")).open(encoding="utf-8-sig"))
    )


def product(u):
    return u["code"] + "-" + str(u["updateTime"])


def millis(s):
    return round(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() * 1000)


def tag(x):
    return x["properties"]["pdl-client-version"].split()[1]


pairs = []
times = []
for row in table("selection"):
    j = data[row["group"] + "/" + row["id"]]
    q = [u for u in j["products"] if (u["source"], u["status"]) == ("us", "UPDATE")]
    x = min(q, key=lambda r: r["updateTime"])
    y = min(
        (v for v in q if v["updateTime"] >= millis(v["properties"]["eventtime"])),
        key=lambda r: r["updateTime"],
    )
    a, b = ((v["updateTime"] - j["origin"]) / 60000 for v in (x, y))
    assert (product(x), product(y)) == (row["first"], row["after_filter"])
    assert round(a * 60000) == round(float(row["first_min"]) * 60000)
    assert round(b * 60000) == round(float(row["after_filter_min"]) * 60000)
    ee = json.loads(z.read(product(x) + "E"))
    seconds = (
        millis(x["properties"]["eventtime"]) - millis(ee["event"]["time"] + "+00:00")
    ) / 1000
    if tag(x) == "3.5.4":
        assert seconds in (21600, 25200) and ee["pager"]["software_version"] == "2.1"
        pairs.append((a, b))
    else:
        assert seconds == 0 and a == b
    times.append(seconds)
assert Counter(times) == {0: 26, 21600: 94, 25200: 14}
assert len(pairs) == 108 and sum(a != b for a, b in pairs) == 105
for window, counts in [(60, (98, 0)), (1440, (107, 16)), (10080, (107, 98))]:
    assert tuple(sum(v <= window for v in col) for col in zip(*pairs)) == counts
assert (
    round(median(a for a, b in pairs), 1) == 25.0
    and round(median(b for a, b in pairs) / 60, 2) == 24.14
)
print("Time selection, 134 events and three windows verified")
nd = NormalDist()
distinct = {}
historic = {}
evidence = []
maxerr = 0
for r in table("probabilities"):
    k = r["key"]
    if k in distinct:
        continue
    distinct[k] = r
    a, b = (json.loads(z.read(k + c)) for c in "AL")
    for lab, kind, field, m in [
        ("usd", "economic", "total_dollars", 1e6),
        ("fatal", "fatality", "total_fatalities", 1),
    ]:
        d = b["empirical_" + kind][field]
        w = a[kind]["gvalue"]
        x = d / m + 1e-5
        if x < 1 and w > 1.7:
            w = 1.7613
        if r["client"] == "3.5.4":
            if 0.1 < x < 1 and m > 1:
                evidence.append(r["id"])
            if x < 1:
                x = 0.1
        elif x < 0.001:
            x = 0.5
        cdf = NormalDist(log(x), w).cdf
        obs = [h["probability"] for h in a[kind]["bins"]]
        edges = [0, 1, 10, 100, 1000, 10000, 100000, 10**12]
        for lo, hi, out in zip(edges, edges[1:], obs):
            maxerr = max(
                maxerr, abs(cdf(log(hi + 0.00001)) - cdf(log(lo + 0.00001)) - out)
            )
        top = fsum(obs[1:])
        assert abs(top - float(r[lab + "_upper"])) < 1e-12
        if kind == "economic" and r["tag"] == "history":
            historic.setdefault(r["id"], []).append((int(k.split("-")[-1]), d, w, top))
assert (
    maxerr < 1e-9
    and len(distinct) == 833
    and len(evidence) == 11
    and len(set(evidence)) == 5
)
near = []
rev = []
for k, obs in historic.items():
    obs.sort()
    for a, b in zip(obs, obs[1:]):
        if min(a[1], b[1]) < 990 <= max(a[1], b[1]):
            near.append(k)
            if (a[1] - b[1]) * (a[3] - b[3]) < 0:
                rev.append(k)
assert (len(near), len(rev), len(set(rev))) == (11, 9, 7)
last = [ar[-1] for ar in historic.values()]
pairs = [
    (x, y)
    for x, y in combinations(last, 2)
    if x[1] != y[1] and x[2] == y[2] and max(x[1], y[1]) <= 999989
]
assert (
    len(pairs) == 749
    and sum((x[1] - y[1]) * (x[3] - y[3]) < 0 for x, y in pairs) == 420
)
print(
    "833 products, 11662 probabilities verified via statistics.NormalDist, max error",
    maxerr,
)
print("11 distinguishing products from 5 events and 9 historical reversals verified")
