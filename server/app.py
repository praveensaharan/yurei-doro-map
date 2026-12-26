"""幽霊道路マップ: the static site plus a small read-only JSON API, for Cloud Run.

    uvicorn server.app:app --port 8080

The site works without the API (GitHub Pages serves the same files). The API gives the same answers to other
tools, for example a real-estate disclosure checklist or a city's own counter system.

- POST /api/plot          {lat, lon, city?} -> is this spot on a planned road? decided when, how built, what may be
                          built (Article 53), the building standing here, people on the line, completion outlook
- GET  /api/routes/{city} -> every planned-road route with decision year, built share, buildings, residents, outlook
- GET  /api/cities        -> covered cities with their headline figures
- GET  /api/health

Lookups use POST so coordinates stay out of URLs and request logs. Nothing is stored.
"""
import json
import math
import mimetypes
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

import shapely
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from shapely.geometry import Point as SPoint
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
SITE = Path(os.environ.get("SITE_DIR", HERE.parent))
DATA = SITE / "data"
NEAR_M = 50  # the cities advise asking before building this close to a line

# The slim image has no /etc/mime.types, so name the types the site uses that Python does not know.
mimetypes.add_type("application/geo+json", ".geojson")
mimetypes.add_type("image/webp", ".webp")


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _local(lat0):
    """lon/lat -> approximate metres around lat0 (good to well under 1% across one city)."""
    kx = 111320.0 * math.cos(math.radians(lat0))
    return lambda g: shapely.transform(g, lambda a: a * [kx, 110540.0])


@lru_cache(maxsize=1)
def codes():
    return {c["code"] for c in _load("cities.json")}


@lru_cache(maxsize=8)
def city(code):
    if not isinstance(code, str) or not re.fullmatch(r"\d{5}", code) or code not in codes():
        return None  # user input never reaches a file path unless it is a listed city
    path = DATA / f"{code}_meta.json"
    if not path.exists():
        return None
    meta = _load(f"{code}_meta.json")
    planned = _load(f"{code}_planned.geojson")["features"]
    bldg = _load(f"{code}_bldg.geojson")["features"]
    routes = _load(f"{code}_routes.json")
    b = meta["bounds"]
    to_m = _local((b[1] + b[3]) / 2)
    pg = [shape(f["geometry"]) for f in planned]
    bg = [shape(f["geometry"]) for f in bldg]
    route_of = {gid: r for r in routes for gid in r["gml_ids"]}
    return {
        "meta": meta, "routes": routes, "route_of": route_of,
        "planned": [f["properties"] for f in planned], "planned_geom": pg, "planned_tree": shapely.STRtree(pg),
        "planned_m": [to_m(g) for g in pg], "to_m": to_m,
        "bldg": [f["properties"] for f in bldg], "bldg_tree": shapely.STRtree(bg),
    }


@lru_cache(maxsize=1)
def cities():
    return [c for c in _load("cities.json") if city(c["code"])]


def city_at(lat, lon):
    for c in cities():
        b = city(c["code"])["meta"]["bounds"]
        if b[0] - 0.01 <= lon <= b[2] + 0.01 and b[1] - 0.01 <= lat <= b[3] + 0.01:
            return c["code"]
    return None


# --- app ---
app = FastAPI(title="幽霊道路マップ API", version="1.0", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")
app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.middleware("http")
async def headers(request: Request, call_next):
    resp = await call_next(request)
    path = request.url.path
    h = resp.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    h.setdefault("Permissions-Policy", "geolocation=(), camera=(), microphone=()")
    if path.startswith("/api/"):
        if not path.startswith("/api/docs"):
            h["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        h.setdefault("Cache-Control", "no-store" if request.method == "POST" else "public, max-age=3600")
    else:
        h.setdefault("Content-Security-Policy", "frame-ancestors 'none'")  # the pages' own meta CSP still applies
        page = path.endswith((".html", "/")) or "." not in path.rsplit("/", 1)[-1]
        h.setdefault("Cache-Control", "no-cache" if page else "public, max-age=3600")
    h.setdefault("Strict-Transport-Security", "max-age=31536000")
    return resp


class Plot(BaseModel):
    lat: float = Field(..., ge=20, le=46, description="latitude (WGS84 / JGD2011)")
    lon: float = Field(..., ge=122, le=154, description="longitude")
    city: Optional[str] = Field(None, description="city code (13106, 14150, 22130); found from the point if left out")


def _route_summary(r):
    return {k: r.get(k) for k in ("route_no", "route_name", "year", "age", "exact", "width_m", "length_m", "built_pct",
                                  "official_pct", "on_hold_m", "bldg_on_line", "residents", "finish_year", "outlook")}


def _permit(meta):
    return {
        "article": "都市計画法第53条", "max_storeys": meta.get("max_storeys"), "max_height_m": meta.get("max_height"),
        "no_basement": True, "movable_structure": True,
        "rule": meta.get("permit_name"), "rule_url": meta.get("permit_url"), "contact": meta.get("contact"),
    }


@app.post("/api/plot")
def plot(p: Plot):
    code = p.city or city_at(p.lat, p.lon)
    c = city(code) if code else None
    if c is None:
        raise HTTPException(404, "outside the covered cities (13106 台東区, 14150 相模原市, 22130 浜松市)")
    pt = SPoint(p.lon, p.lat)
    hits = [int(i) for i in c["planned_tree"].query(pt, predicate="intersects")]
    meta = c["meta"]
    out = {"city": {"code": code, "name": meta.get("city"), "plateau_year": meta.get("plateau_year")}}
    b = [int(i) for i in c["bldg_tree"].query(pt, predicate="intersects")]
    bp = c["bldg"][b[0]] if b else None
    # a building counts as "on the line" when 20%+ of it stands in the unbuilt part, so the point can be just outside
    out["building_here"] = None if not bp else {
        **{k: bp.get(k) for k in ("usage_label", "storeys", "storeys_est", "h", "overlap_pct", "floor_m2", "est_residents")},
        "within_article53_limits": bool(bp.get("permit_class")),
        "route": _route_summary(c["route_of"].get(bp.get("road_id"), {})) if c["route_of"].get(bp.get("road_id")) else None,
    }
    if hits:
        f = c["planned"][hits[0]]
        r = c["route_of"].get(f["gml_id"], {})
        out.update({
            "inside_planned_road": True,
            "section": {k: f.get(k) for k in ("gml_id", "route_no", "route_name", "year", "age", "exact", "age_basis", "width_m",
                                              "built_pct", "area_pct", "status_est", "official_pct", "on_hold_m", "first_notice")},
            "route": _route_summary(r) if r else None,
            "permit": _permit(meta),
        })
    else:
        pm = c["to_m"](pt)
        # candidates within ~2 km, measured in metres; else the nearest in degrees
        cand = c["planned_tree"].query(pt.buffer(0.02))
        idx = cand if len(cand) else c["planned_tree"].query_nearest(pt, return_distance=False)
        best, dist = None, math.inf
        for i in [int(x) for x in idx]:
            d = c["planned_m"][i].distance(pm)
            if d < dist:
                best, dist = i, d
        f = c["planned"][best] if best is not None else None
        if bp:
            out["permit"] = _permit(meta)
        out.update({
            "inside_planned_road": False,
            "nearest": None if f is None else {"distance_m": round(dist), "near_line": dist <= NEAR_M,
                                               **{k: f.get(k) for k in ("route_no", "route_name", "year", "age", "built_pct")}},
        })
    out["notes"] = [
        "A point from an address search is a block or town centre, not a plot boundary. The city confirms the official line.",
        "Built share, residents and the outlook are estimates from PLATEAU and the 2020 census; see pipeline/VALIDATION.md.",
        "Outlook = the pace from decision to today, continued. It is not a forecast.",
    ]
    return out


@app.get("/api/routes/{code}")
def routes(code: str):
    c = city(code)
    if c is None:
        raise HTTPException(404, "unknown city code")
    return {"city": code, "routes": [_route_summary(r) for r in c["routes"]]}


@app.get("/api/cities")
def list_cities():
    keys = ("city", "pref", "plateau_year", "buildings", "buildings_permit_class", "residents_on_line", "residents_unbuilt",
            "routes", "routes_unbuilt", "outlook", "validation")
    return [{"code": c["code"], "name_en": c.get("name_en"), **{k: city(c["code"])["meta"].get(k) for k in keys}} for c in cities()]


@app.get("/api/health")
def health():
    return {"ok": True, "cities": [c["code"] for c in cities()]}


# --- static site (everything else) ---
PRIVATE = {"server", "pipeline", "Dockerfile", "requirements.txt"}


@app.get("/{path:path}", include_in_schema=False)
def static(path: str):
    root = SITE.resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise HTTPException(404)
    if target.is_dir():
        target = target / "index.html"
    parts = target.relative_to(root).parts
    if not target.is_file() or not parts or parts[0] in PRIVATE or any(x.startswith(".") for x in parts):
        return JSONResponse({"detail": "not found"}, status_code=404)
    return FileResponse(target)
