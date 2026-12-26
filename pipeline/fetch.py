"""Download the raw inputs into pipeline/raw/. Safe to rerun: files already on disk are kept.

- PLATEAU CityGML (per city): udx/urf (urban-planning decisions), udx/tran (road model LOD1),
  udx/bldg (building model). The city zips are large (Hamamatsu ~270 GB with textures and DEM),
  so members are read by HTTP range requests (remotezip) and only these three folders are taken.
- e-Stat 2020 census, 250 m quarter-mesh population (statsId T001142) for the first meshes of each city.
"""
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from remotezip import RemoteZip

from .common import CITIES, RAW

FOLDERS = ("udx/urf/", "udx/tran/", "udx/bldg/")
ESTAT = "https://www.e-stat.go.jp/gis/statmap-search/data?statsId=T001142&code={m}&downloadType=2"


def _get_members(url, names, dest):
    with RemoteZip(url) as z:
        for n in names:
            out = dest / n
            if out.exists():
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(".part")
            with z.open(n) as src, open(tmp, "wb") as f:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            tmp.rename(out)


def fetch_city(code, workers=6):
    c = CITIES[code]
    dest = RAW / code
    dest.mkdir(parents=True, exist_ok=True)
    with RemoteZip(c["zip"]) as z:
        names = [i.filename for i in z.infolist() if i.filename.endswith(".gml") and i.filename.startswith(FOLDERS)]
    todo = [n for n in names if not (dest / n).exists()]
    print(code, len(names), "members,", len(todo), "to get", flush=True)
    chunks = [todo[i::workers] for i in range(workers)]
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda ch: _get_members(c["zip"], ch, dest), [ch for ch in chunks if ch]))
    print(code, "done", flush=True)


def fetch_estat():
    meshes = sorted({m for c in CITIES.values() for m in c["estat_mesh1"]})
    for m in meshes:
        path = RAW / f"estat_T001142_{m}.zip"
        if not path.exists():
            print("get", path.name, flush=True)
            r = requests.get(ESTAT.format(m=m), timeout=300)
            r.raise_for_status()
            path.write_bytes(r.content)
        with zipfile.ZipFile(path) as z:
            z.extractall(RAW)


def fetch(codes=None):
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_estat()
    for code in codes or CITIES:
        fetch_city(code)


if __name__ == "__main__":
    fetch(sys.argv[1:] or None)
