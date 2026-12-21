"""Offline replication with CPython 3.10+ and IANA zoneinfo. Run without -O."""

from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from zipfile import ZipFile
from collections import Counter
from statistics import median, NormalDist
from math import *
import base64, hashlib, json, sys, csv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from theory import theory, fields, rank, consecutive

if not __debug__:
    raise SystemExit("Assertions required")
Z = ZipFile(ROOT / "inputs.zip")
index = json.loads(Z.read("index.json"))
UTC = timezone.utc
MT = ZoneInfo("America/Denver")
p0 = ROOT / "tables"
p0.mkdir(exist_ok=True)


def t0(ms):
    return datetime.fromtimestamp(ms / 1000, UTC)


def parse(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=UTC)


def save(label, L):
    with open(p0 / (label + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(L[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(L)


def key(u):
    return u["code"] + "-" + str(u["updateTime"])


def get(j):
    return sorted(
        (u for u in j["products"] if u["source"] == "us" and u["status"] == "UPDATE"),
        key=lambda u: u["updateTime"],
    )


def pref(items):
    return max(items, key=lambda u: (u["preferredWeight"], u["updateTime"]))


def color(u):
    return u["properties"].get("alertlevel") in ("green", "yellow", "orange", "red")


def version(u):
    return u["properties"].get("pdl-client-version", "unknown unknown").split()[1]


def group(g):
    return [j for j in index.values() if j["group"] == g]


checked = {}


def read(u, c, f=None):
    b = Z.read(key(u) + c) if f is None else f.read_bytes()
    meta = u["contents"][c]
    sha = hashlib.sha256(b).digest()
    assert base64.b64encode(sha).decode() == meta["sha256"]
    checked[key(u) + c] = dict(key=key(u), kind=c, sha256=sha.hex(), url=meta["url"])
    return json.loads(b) if c in "EAL" else b


def check_originals():
    for f in sorted((ROOT / "originals").glob("*-*.*")):
        k, t, filename = f.name.split("-")
        u = next(
            a
            for a in get(index[("history/" if k == "us7000qd1y" else "allmid/") + k])
            if str(a["updateTime"]) == t
        )
        read(
            u,
            {"event.json": "E", "alertecon.png": "G", "onepager.pdf": "P"}[filename],
            f,
        )


def annual(g, stop, mx):
    jl = json.loads(Z.read(g + ".json"))
    q = [
        e
        for e in jl["features"]
        if e["properties"]["mag"] < mx and t0(e["properties"]["time"]) < parse(stop)
    ]
    sel = {
        e["id"]
        for e in q
        if g not in ["spring", "autumn"] or ",losspager," in e["properties"]["types"]
    }
    assert sel == {j["id"] for j in group(g)}
    print("sample", g, len(q), len(sel), sum(bool(get(j)) for j in group(g)))


def pools():
    for g, s, m in [
        ("history", "2026-01-01", 99),
        ("mid", "2026-12-01", 7),
        ("big", "2026-12-01", 99),
        ("spring", "2026-03-17", 6),
        ("autumn", "2026-11-11", 6),
    ]:
        annual(g, s, m)
    for g in ["history", "mid", "spring", "autumn", "allmid", "big"]:
        for j in group(g):
            p = get(j)
            if not p:
                continue
            if g in ["mid", "spring", "autumn"]:
                yield g, j, pref(p)
            if g in ["history", "big"]:
                for u in p:
                    if color(u) and 0 <= u["updateTime"] - j["origin"] <= 604800000:
                        yield g, j, u
            if g == "allmid":
                for u, v in zip(p, p[1:]):
                    if (version(u), version(v)) == ("3.5.2", "3.5.4"):
                        yield "before", j, u
                        yield "after", j, v
                        break
                yield "first_color", j, next(u for u in p if color(u))


def augmented():
    chosen = set()
    for tag, j, u in pools():
        yield tag, j, u
        if (
            tag in ("mid", "spring", "autumn")
            and version(u) == "3.5.4"
            and 80000 <= read(u, "L")["empirical_economic"]["total_dollars"] <= 4000000
        ):
            chosen.add(("allmid/" if tag == "mid" else "allsmall/") + j["id"])
    for k in sorted(chosen):
        j = index[k]
        for u in get(j):
            if color(u) and version(u) == "3.5.4":
                yield "target", j, u


def errors(row, is_money, v):
    # Historical arithmetic, first inferred lower bound, then second inferred substitution
    y = row["all"]
    D = row["n"]
    G = row["g"]
    x = D / (1e6 if is_money else 1) + 1e-5
    m = theory(D, G, is_money, "candidate")[0]
    b = theory(0, G, is_money, "candidate")[0] if x < 1 else m

    def err(p):
        return max(abs(i - j) for i, j in zip(p, y))

    return (
        row["error"],
        err(m) if v == "3.5.4" else row["error"],
        err(b) if v == "3.5.4" else row["error"],
        max(abs(i - j) for i, j in zip(m, b)) if v == "3.5.4" else 0.0,
    )


def probabilities():
    out = []
    seen = set()
    money = []
    fatal = []
    for tag, j, u in sorted(
        augmented(),
        key=lambda q: (
            [
                "history",
                "mid",
                "spring",
                "autumn",
                "before",
                "after",
                "first_color",
                "big",
                "target",
            ].index(q[0])
            if q[0] != "after"
            else 4
        ),
    ):
        a = read(u, "A")
        l = read(u, "L")
        v = version(u)
        w = fields(a, l, True)
        f = fields(a, l, False)
        r = dict(
            tag=tag,
            id=j["id"],
            key=key(u),
            when=t0(u["updateTime"]).isoformat(),
            title=j["title"],
            new_product=key(u) not in seen,
            alert=u["properties"]["alertlevel"],
            client=v,
        )
        seen.add(key(u))
        for t, vals in [("usd", w), ("fatal", f)]:
            e, m, b, di = errors(vals, t == "usd", v)
            for field in ("n", "g", "category", "upper", "p0", "residual", "no_floor"):
                r[t + "_" + field] = vals[field]
            r[t + "_legacy"] = e
            r[t + "_model1"] = m
            r[t + "_model2"] = b
            r[t + "_contrast"] = di
        if tag == "history":
            money.append({**r, **w})
            fatal.append({**r, **f})
        out.append(r)
    save("probabilities", out)
    for tag in dict.fromkeys(x["tag"] for x in out):
        rr = [x for x in out if x["tag"] == tag]
        q = [x for x in rr if x["new_product"]]
        print(
            tag,
            "rows, fresh, fails H/1/2 (USD, fatalities), informative",
            len(rr),
            len(q),
            [
                tuple(sum(x[t + "_" + h] > 1e-9 for x in q) for t in ("usd", "fatal"))
                for h in ("legacy", "model1", "model2")
            ],
            sum(x["usd_contrast"] > 1e-9 for x in q),
        )
        for x in q:
            if x["usd_contrast"] > 1e-9 or x["usd_model2"] > 1e-9:
                print(
                    " contrast", x["key"], x["usd_n"], x["usd_upper"], x["usd_model2"]
                )
    print(
        "unique products",
        len(seen),
        "max residual",
        max(x[t + "_model2"] for x in out for t in ("usd", "fatal")),
    )
    a = list(consecutive(money))
    save("crossings", a)
    print(
        "crossing",
        len(a),
        sum(q["inv"] for q in a),
        len({q["id"] for q in a if q["inv"]}),
    )
    print("rank", rank(list({r["id"]: r for r in money}.values())))
    print(
        "hist economics, fatal",
        max(r["error"] for r in money),
        max(r["error"] for r in fatal),
    )
    print(
        "low counts", sum(q["n"] < 990 for q in money), sum(q["n"] == 0 for q in fatal)
    )
    assert all(r["error"] < 1e-9 for r in money + fatal)
    changes = []
    for r, s in zip(out, out[1:]):
        if r["tag"] != "before":
            continue
        assert s["tag"] == "after" and r["id"] == s["id"]
        changes.append(
            dict(
                id=r["id"],
                old_key=r["key"],
                new_key=s["key"],
                old_usd=r["usd_n"],
                new_usd=s["usd_n"],
                same_G=r["usd_g"] == s["usd_g"],
                old_upper=r["usd_upper"],
                new_upper=s["usd_upper"],
                old_deaths=r["fatal_n"],
                new_deaths=s["fatal_n"],
                same_fatal_G=r["fatal_g"] == s["fatal_g"],
                old_fatal_upper=r["fatal_upper"],
                new_fatal_upper=s["fatal_upper"],
                alert1=r["alert"],
                alert2=s["alert"],
            )
        )
    save("switches", changes)
    print(
        "switch count",
        len(changes),
        "same D and G",
        sum(x["old_usd"] == x["new_usd"] and x["same_G"] for x in changes),
    )
    low = [
        x
        for x in out
        if x["new_product"] and x["client"] == "3.5.4" and x["usd_n"] < 999990
    ]
    high = [
        x
        for x in out
        if x["new_product"] and x["client"] == "3.5.4" and x["usd_n"] >= 999990
    ]
    print(
        "new group sizes",
        len(low),
        len(high),
        "boundary",
        max(r["usd_n"] for r in low),
        min(r["usd_n"] for r in high),
    )
    print(
        "mixed and within",
        [
            (
                g,
                rank(
                    [
                        w
                        for w in [
                            dict(
                                n=r["usd_n"],
                                eff=theory(r["usd_n"], r["usd_g"], True)[2],
                                upper=r["usd_upper"],
                            )
                            for r in out
                            if r["tag"] == "mid" and g in ("all", r["client"])
                        ]
                    ]
                ),
            )
            for g in ["all", "3.5.2", "3.5.4"]
        ],
    )


def km(a, b, y, x):
    s = (
        sin(radians(a - y) / 2) ** 2
        + cos(radians(a)) * cos(radians(y)) * sin(radians(b - x) / 2) ** 2
    )
    return 12742 * asin(sqrt(min(s, 1)))


def clocks():
    gfz = [
        (s[0], parse(s[1]), float(s[2]), float(s[3]))
        for s in list(
            csv.reader(Z.read("gfz.txt").decode().splitlines(), delimiter="|")
        )[1:]
        if len(s) > 10
    ]
    rows = []
    allrows = []
    provenance = []
    for j in index.values():
        provenance.append(
            {k: j[k] for k in ("group", "id", "origin", "mag", "url", "detail_sha256")}
        )
        p = get(j)
        g = j["group"]
        if not p or g in ("history", "allsmall"):
            continue
        orig = t0(j["origin"])
        lon, lat = j["geo"][:2]
        if g in ("allmid", "big"):
            for u in p:
                s = parse(u["properties"]["eventtime"])
                d = (s - orig).total_seconds()
                allrows.append(
                    dict(
                        group=g,
                        id=j["id"],
                        key=key(u),
                        client=version(u),
                        origin=orig.isoformat(),
                        stamp=s.isoformat(),
                        update=t0(u["updateTime"]).isoformat(),
                        offset_s=d,
                        negative=t0(u["updateTime"]) < s,
                    )
                )
            subset = [("first_" + g, p[0])]
            if g == "allmid":
                subset.append(("color", next(u for u in p if color(u))))
                for a, b in zip(p, p[1:]):
                    if (version(a), version(b)) == ("3.5.2", "3.5.4"):
                        subset.extend([("before", a), ("after", b)])
                        break
        else:
            subset = [(g, pref(p))]

        def match(t):
            return [
                (k, w, (w - t).total_seconds(), km(lat, lon, y, x))
                for k, w, y, x in gfz
                if abs((w - t).total_seconds()) <= 120 and km(lat, lon, y, x) <= 150
            ]

        m = match(orig)
        sm = [u for u in j["maps"] if u["status"] == "UPDATE"]
        for tag, u in subset:
            e = read(u, "E")
            s = parse(u["properties"]["eventtime"])
            t = parse(e["event"]["time"])
            update = t0(u["updateTime"])
            dh = (s - t).total_seconds() / 3600
            observed = (s - orig).total_seconds()
            predicted = -t.astimezone(MT).utcoffset().total_seconds() / 3600
            naive = -t.replace(tzinfo=MT).utcoffset().total_seconds() / 3600
            rows.append(
                dict(
                    sample=tag,
                    id=j["id"],
                    key=key(u),
                    client=version(u),
                    software=e["pager"]["software_version"],
                    origin=orig.isoformat(),
                    payload=t.isoformat(),
                    meta=s.isoformat(),
                    created=update.isoformat(),
                    offset_s=observed,
                    payload_delta=(t - orig).total_seconds(),
                    exact_gap_h=dh,
                    real_instant_h=predicted,
                    wall_clock_h=naive,
                    negative=(s > update),
                    negative_payload=t > update,
                    meta_latency_min=round((update - s).total_seconds() / 60, 3),
                    payload_latency_min=round((update - t).total_seconds() / 60, 3),
                    gfz_count=len(m),
                    gfz_meta=len(match(s)),
                    gfz_id=m[0][0] if len(m) == 1 else "",
                    gfz_offset_s=m[0][2] if len(m) == 1 else "",
                    gfz_km=round(m[0][3], 3) if len(m) == 1 else "",
                    shakemap_s=(
                        (
                            parse(pref(sm)["properties"]["eventtime"]) - orig
                        ).total_seconds()
                        if sm
                        else ""
                    ),
                    url=u["contents"]["E"]["url"],
                )
            )
    filter_bias(allrows)
    save("sources", provenance)
    save("clocks", rows)
    save("full_history", allrows)
    for tag in dict.fromkeys(x["sample"] for x in rows):
        q = [a for a in rows if a["sample"] == tag]
        h = [a for a in q if a["exact_gap_h"] != 0]
        print(
            "clock",
            tag,
            len(q),
            Counter((x["client"], x["software"], x["exact_gap_h"]) for x in q),
            "negative",
            sum(x["negative"] for x in q),
            sum(x["negative_payload"] for x in q),
            "zone errors",
            sum(x["real_instant_h"] != x["exact_gap_h"] for x in h),
            sum(x["wall_clock_h"] != x["exact_gap_h"] for x in h),
            "GFZ",
            Counter(x["gfz_count"] for x in h),
            sum(x["gfz_meta"] > 0 for x in h),
            "max embedded diff",
            max(abs(x["payload_delta"]) for x in q),
        )
        if tag == "first_allmid":
            print(
                "median minutes",
                median(x["meta_latency_min"] for x in h),
                median(x["payload_latency_min"] for x in h),
            )
            print(
                "max SM", max(abs(x["shakemap_s"]) for x in h if x["shakemap_s"] != "")
            )
        if tag == "mid":
            print(
                "max SM", max(abs(x["shakemap_s"]) for x in h if x["shakemap_s"] != "")
            )
    print(
        "all",
        Counter(
            (x["group"], x["client"], round(x["offset_s"] / 3600)) for x in allrows
        ),
    )


def filter_bias(allrows):
    picked = []
    for g in ("allmid", "big"):
        for k in sorted({x["id"] for x in allrows if x["group"] == g}):
            a = [x for x in allrows if x["group"] == g and x["id"] == k]
            x = a[0]
            y = next((z for z in a if not z["negative"]), None)

            def minutes(z):
                return (parse(z["update"]) - parse(x["origin"])).total_seconds() / 60

            assert minutes(x) >= 0
            picked.append(
                dict(
                    group=g,
                    id=k,
                    client=x["client"],
                    first=x["key"],
                    after_filter=y["key"] if y else "",
                    first_min=minutes(x),
                    after_filter_min=minutes(y) if y else None,
                    skipped_min=minutes(y) - minutes(x) if y else None,
                    negative=x["negative"],
                    disappears=y is None,
                )
            )
        b = [x for x in picked if x["group"] == g and x["client"] == "3.5.4"]
        a = [x for x in b if not x["disappears"]]
        print(
            "bias",
            g,
            len(b),
            len(a),
            "paired median before, after, difference",
            median(x["first_min"] for x in a),
            median(x["after_filter_min"] for x in a),
            median(x["skipped_min"] for x in a),
            "min 6h/12h/24h lost",
            *[sum(x["skipped_min"] >= i for x in a) for i in (360, 720, 1440)]
        )
        print(
            "survival by horizon",
            [
                (
                    h,
                    sum(x["first_min"] <= h for x in b),
                    sum(x["after_filter_min"] <= h for x in a),
                )
                for h in (60, 360, 720, 1440, 10080)
            ],
        )
        old = [x for x in picked if x["group"] == g and x["client"] == "3.5.2"]
        assert all(x["skipped_min"] == 0 for x in old)
    save("selection", picked)


def main():
    check_originals()
    probabilities()
    clocks()
    save("files", list(checked.values()))
    print("verified bytes for", len(checked), "files")


if __name__ == "__main__":
    main()
