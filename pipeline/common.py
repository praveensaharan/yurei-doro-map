"""Shared paths, city settings and small helpers for the 幽霊道路マップ pipeline."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
RAW = ROOT / "raw"
OUT = ROOT / "out"
CONFIG = ROOT / "config"
DATA = REPO / "data"
DOWNLOAD = REPO / "download"

CITIES = json.loads((CONFIG / "cities.json").read_text(encoding="utf-8"))
PARAMS = json.loads((CONFIG / "params.json").read_text(encoding="utf-8"))

# Japan Plane Rectangular CS per city (metres) for geometry work; data comes in EPSG:6697 (JGD2011 lat/lon + height).
def crs_of(code):
    return CITIES[code]["epsg_xy"]


def metres(a, b):
    """Great-circle distance in metres between (lon, lat) points."""
    k = math.pi / 180
    s1 = math.sin((b[1] - a[1]) * k / 2)
    s2 = math.sin((b[0] - a[0]) * k / 2)
    h = s1 * s1 + math.cos(a[1] * k) * math.cos(b[1] * k) * s2 * s2
    return 2 * 6371008.8 * math.asin(math.sqrt(min(1.0, h)))


def mesh3_box(c):
    """[west, south, east, north] of a JIS X 0410 mesh code with 6 (2nd) or 8 (3rd) digits."""
    c = str(c)
    lat = int(c[0:2]) / 1.5
    lon = int(c[2:4]) + 100
    lat += int(c[4]) * (5 / 60)
    lon += int(c[5]) * (7.5 / 60)
    if len(c) == 6:
        return [lon, lat, lon + 7.5 / 60, lat + 5 / 60]
    lat += int(c[6]) * (30 / 3600)
    lon += int(c[7]) * (45 / 3600)
    return [lon, lat, lon + 45 / 3600, lat + 30 / 3600]


def quarter_box(c):
    """[west, south, east, north] of a 250 m quarter mesh (10 digits)."""
    c = str(c)
    w, s, e, n = mesh3_box(c[:8])
    dl, dn = 30 / 3600, 45 / 3600
    lat, lon = s, w
    for d in c[8:10]:
        dl /= 2
        dn /= 2
        k = int(d)
        if k in (3, 4):
            lat += dl
        if k in (2, 4):
            lon += dn
    return [lon, lat, lon + dn, lat + dl]


def write_json(path, obj, indent=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":")), encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def mesh_of(lat, lon):
    """250 m quarter-mesh code of a point (JIS X 0410)."""
    p = math.floor(lat * 1.5)
    u = math.floor(lon - 100)
    a = lat * 60 - p * 40
    b = (lon - 100 - u) * 60
    qd = math.floor(a / 5)
    v = math.floor(b / 7.5)
    a -= qd * 5
    b -= v * 7.5
    a *= 60
    b *= 60
    r = math.floor(a / 30)
    w = math.floor(b / 45)
    a -= r * 30
    b -= w * 45
    h = (2 if a >= 15 else 0) + (1 if b >= 22.5 else 0) + 1
    a %= 15
    b %= 22.5
    k = (2 if a >= 7.5 else 0) + (1 if b >= 11.25 else 0) + 1
    return f"{p}{u:02d}{qd}{v}{r}{w}{h}{k}"
