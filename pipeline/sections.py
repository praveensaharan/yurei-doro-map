"""How much of each planned road is already road: cross-sections along the centreline.

For every planned-road polygon (urf TrafficFacility):
- centreline by pygeoops.centerline
- a cross-section every `section_step_m` metres, perpendicular to the centreline, clipped to the plan polygon
- a cross-section counts as built when existing road surface (PLATEAU tran LOD1) covers at least
  `built_share` (2/3) of its length
- built_pct = built cross-sections / all cross-sections; area_pct = road area inside the plan / plan area
- ghost = plan polygon minus road surface, opened by `ghost_open_m` (2 m) so strips narrower than 4 m along
  finished roads drop out: the part that is not road yet
"""
import glob
import math
from multiprocessing import Pool

import numpy as np
import pygeoops
import shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from .common import PARAMS, RAW
from .geom import poly_from, to_xy
from .parse import tran_roads

STEP = PARAMS["section_step_m"]
SHARE = PARAMS["built_share"]


def _load_tran(path):
    return [rings for rings in tran_roads(path)]


def road_surfaces(code, workers=4):
    """All road LOD1 polygons of a city in plane metres, with an STRtree."""
    files = sorted(glob.glob(str(RAW / code / "udx/tran/*.gml")))
    with Pool(workers) as p:
        parts = p.map(_load_tran, files, chunksize=4)
    polys = []
    for lst in parts:
        for rings in lst:
            g = poly_from([rings])
            if g is not None and not g.is_empty:
                polys.append(g)
    xy = [to_xy(code, g) for g in polys]
    xy = [g if g.is_valid else shapely.make_valid(g) for g in xy]
    return xy, STRtree(xy)


def _sections(plan, roads, width_hint):
    """(n_sections, n_built, built_mask_lines) for one plan polygon in metres."""
    try:
        cl = pygeoops.centerline(plan, densify_distance=-1, min_branch_length=-1, simplifytolerance=-0.25)
    except Exception:
        cl = None
    if cl is None or cl.is_empty:
        return 0, 0, 0.0, []
    lines = [g for g in shapely.get_parts(cl) if g.length > 0]
    half = max(30.0, (width_hint or 20) * 1.5)
    cuts, pts = [], []
    for ln in lines:
        n = max(1, int(ln.length // STEP))
        for i in range(n):
            d = (i + 0.5) * ln.length / n
            p = ln.interpolate(d)
            a = ln.interpolate(max(0, d - 2))
            b = ln.interpolate(min(ln.length, d + 2))
            dx, dy = b.x - a.x, b.y - a.y
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * half, dx / L * half
            cuts.append(LineString([(p.x - nx, p.y - ny), (p.x + nx, p.y + ny)]))
            pts.append(p)
    if not cuts:
        return 0, 0, sum(l.length for l in lines), []
    cuts = np.array(cuts, dtype=object)
    clipped = shapely.intersection(cuts, plan)
    secs = []
    for c, p in zip(clipped, pts):
        parts = [g for g in shapely.get_parts(c) if g.geom_type == "LineString" and g.length > 0]
        if not parts:
            secs.append(None)
            continue
        secs.append(min(parts, key=lambda g: g.distance(p)))
    ok = [s for s in secs if s is not None]
    if not ok:
        return 0, 0, sum(l.length for l in lines), []
    arr = np.array(ok, dtype=object)
    if roads is None or roads.is_empty:
        cover = np.zeros(len(arr))
    else:
        cover = shapely.length(shapely.intersection(arr, roads))
    lens = shapely.length(arr)
    built = cover >= SHARE * lens
    ratio = np.where(lens > 0, cover / np.maximum(lens, 1e-9), 0)
    return len(ok), int(built.sum()), sum(l.length for l in lines), list(zip(ok, built, ratio))


def analyse(code, plans, roads_xy, tree):
    """plans: list of dicts with 'gml_id', 'geom_xy', 'width'. Adds built_pct, area_pct, sections, centerline_m, ghost_xy."""
    for f in plans:
        g = f["geom_xy"]
        idx = tree.query(g.buffer(1))
        near = [roads_xy[i] for i in idx]
        roads = shapely.union_all([shapely.intersection(r, g.buffer(1)) for r in near]) if near else None
        inside = shapely.intersection(roads, g) if roads is not None else None
        a = g.area
        f["area_pct"] = round(100 * (inside.area if inside is not None else 0) / a) if a else 0
        n, nb, cl_len, secs = _sections(g, roads, f.get("width"))
        f["sections"] = n
        f["sections_built"] = nb
        f["centerline_m"] = cl_len
        f["built_pct"] = round(100 * nb / n) if n else f["area_pct"]
        f["sec_lengths"] = [x[0].length for x in secs]
        secs_cov = [(x[0], x[2]) for x in secs]
        ghost = g.difference(roads) if roads is not None else g
        # drop slices at cross-sections that are (nearly) all road: slivers along finished roads are not "ghost road"
        thr = PARAMS.get("ghost_section_cover")
        if secs and thr is not None:
            unb = [sec for sec, cov in secs_cov if cov < thr]
            slabs = shapely.union_all(shapely.buffer(np.array(unb, dtype=object), STEP / 2 + 0.5, cap_style="flat")) if unb else None
            ghost = ghost.intersection(slabs) if slabs is not None else shapely.Polygon()
        r = PARAMS.get("ghost_open_m", 1.0)
        ghost = ghost.buffer(-r).buffer(r)
        ghost = shapely.union_all([p for p in shapely.get_parts(ghost) if p.area >= 20]) if not ghost.is_empty else ghost
        f["ghost_xy"] = ghost.simplify(0.5) if not ghost.is_empty else None
        f["ghost_m2"] = round(ghost.area) if not ghost.is_empty else 0
    return plans
