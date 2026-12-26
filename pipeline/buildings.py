"""Buildings on planned-road lines, the people living in them, and grey context blocks.

- A building is "on the line" when at least `bldg_min_overlap` (20%) of its footprint stands in the unbuilt part
  (ghost) of a planned road. It is assigned to the road holding the largest share; overlap_pct reports how much
  of the footprint is inside the planned-road area as a whole.
- permit_class: fits the city's Article 53 limits (storeys, and height in Tokyo). Unknown storeys are
  estimated from measured height at `storey_height_m` per storey.
- est_residents: 2020 census population of each 250 m quarter mesh, shared among the buildings in that mesh
  by residential floor area (footprint x storeys x usage weight). An estimate for planning, not a count.
- context: other buildings within `context_buffer_m` of the unbuilt parts, height only, for the 3D view.
"""
import glob
import re
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import shapely
from shapely.strtree import STRtree

from .common import CONFIG, PARAMS, RAW, mesh3_box, mesh_of, read_json
from .geom import poly_from, to_xy
from .parse import buildings as parse_buildings

USAGE = read_json(CONFIG / "building_usage.json")
W = PARAMS["residential_weight"]
STOREY_H = PARAMS["storey_height_m"]


def usage_weight(code):
    if code in W:
        return W[code]
    return W["unknown"] if code in (None, "", "461") else 0.0


def storeys_est(b):
    if b.get("storeys") and b["storeys"] > 0 and b["storeys"] < 9999:
        return b["storeys"]
    h = b.get("h")
    if h and 0 < h < 9999:
        return max(1, round(h / STOREY_H))
    return 1


def bldg_files(code, plans_ll, buffer_deg=0.002):
    """Building mesh files whose 1 km mesh touches a planned road (plus a margin)."""
    files = sorted(glob.glob(str(RAW / code / "udx/bldg/*_bldg_*.gml")))
    tree = STRtree([g.buffer(buffer_deg) for g in plans_ll])
    out = []
    for f in files:
        m = re.match(r"(\d{8})_", f.rsplit("/", 1)[-1])
        if not m:
            continue
        box = shapely.box(*mesh3_box(m.group(1)))
        if len(tree.query(box, predicate="intersects")):
            out.append(f)
    return out


def _load(path):
    out = []
    for b in parse_buildings(path):
        g = poly_from(b.pop("polys"))
        if g is None or g.is_empty:
            continue
        b["wkb"] = shapely.to_wkb(g)
        out.append(b)
    return out


def load(code, files, workers=4):
    with Pool(workers) as p:
        parts = p.map(_load, files, chunksize=1)
    recs = [b for lst in parts for b in lst]
    ll = shapely.from_wkb([b.pop("wkb") for b in recs])
    for b, g in zip(recs, ll):
        b["geom_ll"] = g
    return recs


def census(code, meshes1):
    """{quarter mesh: population 2020}, and {merged-away mesh: target mesh} for secret-merged cells."""
    pop, merge = {}, {}
    for m in meshes1:
        path = RAW / f"tblT001142Q{m}.txt"
        with open(path, encoding="cp932") as f:
            head = f.readline().strip().split(",")
            f.readline()
            i_pop = head.index("T001142001")
            for line in f:
                v = line.rstrip("\n").split(",")
                key = v[0]
                if v[1] == "2" and v[2]:
                    merge[key] = v[2]
                try:
                    pop[key] = float(v[i_pop])
                except ValueError:
                    pop[key] = 0.0
    return pop, merge


def analyse(code, plans, recs, pop, merge, meta):
    """Tag buildings on lines; estimate residents; pick context blocks. Returns (on_line, context)."""
    max_st, max_h = meta.get("max_storeys") or 2, meta.get("max_height")
    xy = [to_xy(code, b["geom_ll"]) for b in recs]
    plan_xy = [p["geom_xy"] for p in plans]
    ptree = STRtree(plan_xy)
    # residents: floor area per quarter mesh
    floor = np.zeros(len(recs))
    cell = [None] * len(recs)
    for i, (b, g) in enumerate(zip(recs, xy)):
        c = b["geom_ll"].representative_point()
        m = mesh_of(c.y, c.x)
        m = merge.get(m, m)
        cell[i] = m
        floor[i] = g.area * storeys_est(b) * usage_weight(b.get("usage"))
    tot = defaultdict(float)
    for m, a in zip(cell, floor):
        tot[m] += a
    res = np.array([pop.get(m, 0.0) * a / tot[m] if tot[m] > 0 else 0.0 for m, a in zip(cell, floor)])
    # overlap with planned roads
    on, ctx = [], []
    ghosts = [p["ghost_xy"] for p in plans if p.get("ghost_xy") is not None]
    gtree = STRtree([g.buffer(PARAMS["context_buffer_m"]) for g in ghosts]) if ghosts else None
    pairs = ptree.query(xy, predicate="intersects")
    hits = defaultdict(list)
    for bi, pi in zip(*pairs):
        hits[bi].append(pi)
    for i, (b, g) in enumerate(zip(recs, xy)):
        a = g.area or 1
        best, best_a, total, in_ghost = None, 0.0, 0.0, 0.0
        for pi in hits.get(i, []):
            ov = g.intersection(plan_xy[pi]).area
            total += ov
            gh = plans[pi].get("ghost_xy")
            og = g.intersection(gh).area if gh is not None and ov > 0 else 0.0
            in_ghost += og
            if og > best_a:
                best, best_a = pi, og
        share = min(1.0, total / a)
        # on the line = at least 20% of the footprint stands in the not-yet-road part of a planned road
        if best is not None and in_ghost / a >= PARAMS["bldg_min_overlap"]:
            st = b.get("storeys") if b.get("storeys") and b.get("storeys") < 9999 else None
            h = b.get("h") if b.get("h") and b.get("h") < 9999 else None
            st_e = storeys_est(b)
            ok = st_e <= max_st and (max_h is None or h is None or h <= max_h) and not (b.get("below") and 0 < b["below"] < 9999)
            on.append({
                "gml_id": b["gml_id"], "road_id": plans[best]["gml_id"], "geom_ll": b["geom_ll"],
                "h": round(h, 1) if h else None, "storeys": st, "storeys_est": st_e,
                "usage_label": USAGE.get(b.get("usage") or "", "不明"), "usage": b.get("usage"),
                "permit_class": bool(ok), "overlap_pct": round(100 * share),
                "floor_m2": round(g.area * st_e), "footprint_m2": round(g.area),
                "est_residents": round(float(res[i]), 2), "z0": b.get("z0"),
            })
        elif gtree is not None and len(gtree.query(g, predicate="intersects")):
            h = b.get("h") if b.get("h") and b.get("h") < 9999 else 3.0 * storeys_est(b)
            ctx.append({"geom_xy": g, "h": round(h, 1), "z0": b.get("z0")})
    return on, ctx
