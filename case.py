"""Build a six-row reading guide from the version archive."""

import csv
from pathlib import Path

data = Path(__file__).resolve().parent / "data"


def rows(name):
    with (data / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build():
    details = {r["key"]: r for r in rows("check.csv")}
    for v in rows("versions.csv"):
        if v["event"] == "us7000e54r" and v["key"] in details:
            w = details[v["key"]]
            yield [
                v["time"],
                format(float(v["minutes"]) / 60, ".2f"),
                v["mag"],
                v["level"],
                w["economic"],
                w["fatality"],
                v["url"],
            ]


if __name__ == "__main__":
    with (data / "qinghai.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["utc", "hours", "mag", "overall", "economic", "fatality", "source"])
        w.writerows(build())
