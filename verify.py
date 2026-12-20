"""Rebuild counts using USGS timestamps, public versions, and archived loss components. Python 3.10+."""

from datetime import datetime as DT
from pathlib import Path
from collections import defaultdict, Counter
import csv, hashlib, base64, json, xml.etree.ElementTree as ET
import zipfile

if not __debug__:
    raise RuntimeError("Run without -O to enable verification.")
root = Path(__file__).resolve().parent / "data"
palette = ("green", "yellow", "orange", "red")


def audit(base):
    def read(name):
        with open(base / (name + ".csv"), encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))

    v = read("versions")
    ids = {e["id"] for e in json.load(open(base / "catalog.json"))["features"]}
    events = read("events")
    missing = ids - {e["event"] for e in events}
    assert missing == ({"ci38457511"} if base.name == "older" else set())
    archive = zipfile.ZipFile(base / "products.zip")

    def content(key, path, fn):
        raw = archive.read(path + "/" + key + fn)
        return raw, base64.b64encode(hashlib.sha256(raw).digest()).decode()

    files = {}
    points = {}
    if base.name == "older":
        for r in read("legacy"):
            xml, h = content(r["key"], "xml", ".xml")
            assert h == r["sha256"] and r["sha_matches"] == "1"
            j = ET.fromstring(xml)
            lv = {t.attrib["type"]: t.attrib["level"] for t in j.iter("alert")}
            vals = (lv["economic"], lv["fatality"])
            files[r["key"]] = vals
            points[r["key"]] = float(
                next(t.attrib["magnitude"] for t in j.iter("event"))
            )
    else:
        for r in read("check"):
            raw, h = content(r["key"], "alerts", ".json")
            j = json.loads(raw)
            assert h == r["sha256"] and r["sha_matches"] == "1"
            files[r["key"]] = (j["economic"]["level"], j["fatality"]["level"])
        for r in read("eventcheck"):
            raw, h = content(r["key"], "eventfiles", ".json")
            j = json.loads(raw)
            assert h == r["sha256"] and r["hash_match"] == "1"
            points[r["key"]] = float(j["event"]["mag"])
            assert j["pager"]["alert_level"] == max(files[r["key"]], key=palette.index)
    tally = Counter()
    comp = Counter()
    sensed = Counter()
    mix = Counter()
    comparisons = []
    stable = Counter()
    assert len(ids) == len(events) + len(missing)
    for ev in events:
        t = DT.fromisoformat(ev["t0"])

        def age(z):
            return (DT.fromisoformat(z["time"]) - t).total_seconds()

        rows = sorted(
            (
                r
                for r in v
                if r["event"] == ev["event"]
                and r["status"] == "UPDATE"
                and r["source"] == "us"
                and 0 <= age(r) <= 604800
            ),
            key=age,
        )
        a = [r for r in rows if r["level"] in palette]
        assert a
        for r in a:
            key = r["key"]
            if key in files:
                assert max(files[key], key=palette.index) == r["level"], key
            if key in points:
                assert abs(points[key] - float(r["mag"])) < 0.011
        assert a[0]["key"] in files and a[-1]["key"] in files
        tally["all"] += 1
        tally["eligible"] += len(a)
        pairs = [(x, y) for x, y in zip(a, a[1:]) if x["level"] != y["level"]]
        if pairs:
            tally["changed"] += 1
            tally["steps"] += len(pairs)
            tally["fixed"] += len({float(r["mag"]) for r in a}) == 1
            tally["fixedInclPending"] += len({r["mag"] for r in rows}) == 1
            shift = palette.index(a[-1]["level"]) - palette.index(a[0]["level"])
            tally["up" if shift > 0 else "down" if shift < 0 else "returned"] += 1
            for x, y in pairs:
                i, j = x["key"], y["key"]
                e, f = files[i]
                g, h = files[j]
                comp[(int(e != g), int(f != h))] += 1
                tally["sameMag"] += float(x["mag"]) == float(y["mag"])
                assert (
                    abs(points[i] - float(x["mag"])) <= 0.011
                    and abs(points[j] - float(y["mag"])) <= 0.011
                )
        if base == root:
            u = [files[r["key"]] for r in a]
            for old, new, left, right in zip(a, a[1:], u, u[1:]):
                if left[1] != right[1]:
                    changed = old["level"] != new["level"]
                    comparisons.append(
                        (
                            ev["event"],
                            old["url"],
                            new["url"],
                            left[1],
                            right[1],
                            int(changed),
                        )
                    )
                    if not changed:
                        stable[ev["event"]] += 1
            for k, (m, n) in enumerate(zip(u, u[1:])):
                sensed[
                    (
                        int(a[k]["level"] != a[k + 1]["level"]),
                        int(m[0] != n[0]),
                        int(m[1] != n[1]),
                    )
                ] += 1
            mix[
                (
                    int(bool(pairs)),
                    int(len(set(y[0] for y in u)) > 1),
                    int(len(set(y[1] for y in u)) > 1),
                )
            ] += 1
    archive.close()
    if base == root:
        expected = [
            (
                x["event"],
                x["url_a"],
                x["url_b"],
                x["mortality_a"],
                x["mortality_b"],
                int(x["display_change"]),
            )
            for x in read("mortality")
        ]
        assert comparisons == expected
        assert len(set(v[0] for v in comparisons)) == 15
        assert len(comparisons) == 19 and sum(stable.values()) == 9 and len(stable) == 8
        assert (
            sum(
                not c and palette.index(y) > palette.index(x)
                for _, _, _, x, y, c in comparisons
            )
            == 7
        )
        assert (
            sum(sensed.values()) == 368
            and sensed[(0, 0, 1)] == 9
            and sensed[(1, 1, 0)] == 18
        )
        assert mix[(0, 0, 1)] == 4 and mix[(0, 1, 0)] == 1
        assert len(files) == 452 and len(points) == 52
        print(
            "Fatality-level revisions:",
            len(comparisons),
            "unchanged overall:",
            sum(stable.values()),
            "in",
            len(stable),
            "earthquakes",
        )
    print(
        base.name,
        "missing",
        sorted(missing),
        dict(tally),
        "economic,fatality",
        dict(comp),
    )
    if mix:
        print("overall,economic,fatality", "events", dict(mix), "steps", dict(sensed))
    return tuple(
        tally[k]
        for k in [
            "all",
            "eligible",
            "changed",
            "up",
            "down",
            "returned",
            "steps",
            "sameMag",
            "fixed",
            "fixedInclPending",
        ]
    )


if __name__ == "__main__":
    assert audit(root) == (84, 452, 20, 17, 2, 1, 28, 26, 15, 14)
    assert audit(root / "older") == (80, 310, 18, 12, 2, 4, 23, 14, 5, 5)
    assert audit(root / "recent") == (14, 66, 5, 2, 2, 1, 6, 6, 5, 4)
    print("PASS")
