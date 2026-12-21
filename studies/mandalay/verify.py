"""Run python verify.py DIRECTORY [--fetch]. DIRECTORY contains public PDFs and the 24 USGS images."""

import argparse, csv, json, hashlib, subprocess, time, tempfile, urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image
import numpy as np

if not __debug__:
    raise RuntimeError("Run without -O")
root = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("directory", type=Path)
ap.add_argument("--fetch", action="store_true")
args = ap.parse_args()
p = args.directory
p.mkdir(exist_ok=True, parents=True)


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def load(key, r):
    f = p / key
    if args.fetch and not f.exists():
        with urllib.request.urlopen(r["url"], timeout=65) as h:
            b = h.read()
        assert hashlib.sha256(b).hexdigest() == r["sha256"]
        f.write_bytes(b)
        time.sleep(0.6)
    assert sha(f) == r["sha256"], str(f)
    return f


def read(t):
    return list(csv.DictReader((root / t).open()))


def pixels(f):
    with Image.open(f) as img:
        return np.asarray(img.convert("RGB"), dtype=np.int16)


sources = json.loads((root / "sources.json").read_text())
maps = read("maps.csv")
hist = read("versions.csv")
match = read("distances.csv")
stamp = datetime.fromisoformat("2025-03-28T06:20:52.715+00:00")
print("Local time", stamp.astimezone(ZoneInfo("Asia/Yangon")))
for typ, n in [("shakemap", 15), ("losspager", 16)]:
    h = [x for x in hist if x["product"] == typ]
    assert (
        len(h) == 24
        and sum(
            abs((datetime.fromisoformat(x["utc"]) - stamp).total_seconds() + 21600) <= 5
            for x in h
        )
        == n
    )
assert len(maps) == 24
original = [(r, pixels(load(r["name"], r))) for r in maps]
for k, r in sources.items():
    f = load(k + ".pdf", r)
    with tempfile.TemporaryDirectory() as td:
        page = str(r["page"])
        subprocess.run(
            ["pdfimages", "-f", page, "-l", page, "-j", str(f), str(Path(td) / "map")],
            check=True,
        )
        files = [
            i for i in Path(td).glob("*.jpg") if sha(i) == r["embedded_jpeg_sha256"]
        ]
        assert len(files) == 1
        a = pixels(files[0])
    d = sorted(
        (int(np.abs(a - b).sum()), int(m["order"]), int(m["version"]))
        for m, b in original
        if a.shape == b.shape
    )
    e = sorted(
        (int(x["abs_sum"]), int(x["archive_order"]), int(x["version"]))
        for x in match
        if x["document"] == k
    )
    assert len(d) == 20 and d == e and d[0][2] == (15 if k == "uclm" else 13)
    print(k, "nearest versions", d[:2])
print("PASS. Visually check the printed stamps on the indicated pages separately.")
