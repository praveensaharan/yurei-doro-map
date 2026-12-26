"""Build data/ and download/ for the 幽霊道路マップ from PLATEAU CityGML and the 2020 census.

    python -m pipeline.run [--fetch] [city codes...]

Per city:
1. planned roads: urf TrafficFacility (function 3011 = road) with decision year, width, length, notices
2. built share: cross-sections every 10 m against the PLATEAU road model (sections.py)
3. buildings on the lines, Article 53 fit, estimated residents, context blocks (buildings.py)
4. routes: sections grouped by route, joined with the city's own published table where one exists
5. completion outlook at the pace so far (outlook.py)
"""
import csv
import glob
import pickle
import statistics
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import date

import numpy as np
import shapely

from . import buildings as B
from .common import CITIES, CONFIG, DATA, DOWNLOAD, OUT, PARAMS, RAW, read_json, write_json
from .geom import poly_from, round_geojson, to_ll, to_xy
from .outlook import outlook
from .parse import urf_roads
from .sections import analyse as analyse_sections
from .sections import road_surfaces

NOW = PARAMS["now_year"]
TH = PARAMS["status_thresholds"]
LO, HI = PARAMS["comparable_ratio"]
TOKYO_PREFIX = {"放": "放射第{}号線", "環": "環状第{}号線", "補": "補助線街路第{}号線"}


def status(b):
    return "整備済(推定)" if b >= TH["built"] else "一部整備(推定)" if b >= TH["partly"] else "未整備(推定)"


def clean_no(s):
    """Route number for display: full-width middle dots, no stray spaces (PLATEAU has '3・3・ 7', '3･4･33')."""
    return s.replace("･", "・").replace(" ", "").replace("\u3000", "") if s else s


def norm(s):
    """Key for matching route names and numbers across PLATEAU and city tables (翠ヶ丘線 = 翠ケ丘線, 国道１６号線 = 国道16号線)."""
    s = unicodedata.normalize("NFKC", s or "").replace("･", "・").replace(".", "・").replace(" ", "").replace("\u3000", "")
    return s.replace("ヶ", "ケ").replace("ヵ", "カ").replace("ｹ", "ケ")


def tokyo_name(no):
    if not no:
        return None
    if no.endswith("号線") and no[0].isdigit():
        return "都市高速道路 第" + no
    if no.startswith("台歩"):
        return f"区画街路（台東区）第{no[2:]}号線"
    f = TOKYO_PREFIX.get(no[0])
    return f.format(no[1:]) if f and no[1:].isdigit() else None


def decision(r):
    """(year, exact, basis) from urf attributes."""
    fy = r.get("enactmentFiscalYear")
    if fy and fy.isdigit() and int(fy) > 1800:
        return int(fy), True, "当初決定年度"
    vf = (r.get("validFrom") or "")[:4]
    if not vf.isdigit() or int(vf) < 1800:
        return None, False, "不明"
    if "戦災復興院" in (r.get("notificationNumber") or ""):
        return int(vf), False, "戦災復興告示"
    if r.get("validFromType") == "1":
        return int(vf), True, "当初決定日"
    return int(vf), False, "変更日(以上)"


def num(x):
    try:
        v = float(x)
        return None if v <= -9999 or v != v else v
    except (TypeError, ValueError):
        return None


def load_official(code):
    path = CONFIG / f"official_{code}.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    key = "route_no" if code == "22130" else "route_name"
    return {norm(r[key]): r for r in rows if r.get(key)}


def cached(name, fn):
    path = OUT / name
    if path.exists():
        return pickle.loads(path.read_bytes())
    v = fn()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(v))
    return v


def build_city(code):
    t0 = time.time()
    c = CITIES[code]
    files = sorted(glob.glob(str(RAW / code / "udx/urf" / ("*" + c["road_files"]))))
    recs = [r for r in urf_roads(files) if r.get("function") == "3011"]
    seen, feats = set(), []
    for r in recs:
        if r["gml_id"] in seen:
            continue
        seen.add(r["gml_id"])
        g = poly_from(r["polys"])
        if g is None or g.is_empty:
            continue
        year, exact, basis = decision(r)
        no = r.get("routeSerialNumber") if code == "14150" else r.get("name")
        feats.append({
            "gml_id": r["gml_id"], "name": r.get("name"), "serial": r.get("routeSerialNumber"), "route_no": no,
            "geom_ll": g, "geom_xy": to_xy(code, g), "year": year, "exact": exact, "age_basis": basis,
            "width": num(r.get("width")), "length_attr": num(r.get("length")),
            "start_loc": None if r.get("startLocation") in (None, "Null") else r.get("startLocation"),
            "end_loc": None if r.get("endLocation") in (None, "Null") else r.get("endLocation"),
            "first_notice": r.get("gen:初年度告示番号"), "notice": r.get("notificationNumber"),
            "valid_from": r.get("validFrom"), "custodian": r.get("custodian"),
        })
    print(code, "planned", len(feats), f"{time.time() - t0:.0f}s", flush=True)

    roads_wkb = cached(f"{code}_roads.pkl", lambda: [shapely.to_wkb(g) for g in road_surfaces(code)[0]])
    roads = list(shapely.from_wkb(roads_wkb))
    tree = shapely.STRtree(roads)
    analyse_sections(code, feats, roads, tree)
    print(code, "sections", sum(f["sections"] for f in feats), f"{time.time() - t0:.0f}s", flush=True)

    # buildings
    bfiles = B.bldg_files(code, [f["geom_ll"] for f in feats])
    brecs = cached(f"{code}_bldg.pkl", lambda: [{k: (shapely.to_wkb(v) if k == "geom_ll" else v) for k, v in b.items()} for b in B.load(code, bfiles)])
    gl = shapely.from_wkb([b["geom_ll"] for b in brecs])
    brecs = [dict(b, geom_ll=g) for b, g in zip(brecs, gl)]
    pop, merge = B.census(code, c["estat_mesh1"])
    on, ctx = B.analyse(code, feats, brecs, pop, merge, c)
    print(code, "buildings", len(brecs), "on line", len(on), "context", len(ctx), f"{time.time() - t0:.0f}s", flush=True)
    by_road = defaultdict(list)
    for b in on:
        by_road[b["road_id"]].append(b)

    # ground height near each feature (for the real-3D view)
    z_all = [b["z0"] for b in on if b.get("z0") is not None] + [b["z0"] for b in ctx if b.get("z0") is not None]
    z_city = statistics.median(z_all) if z_all else 0.0
    ctx_tree = shapely.STRtree([b["geom_xy"] for b in ctx]) if ctx else None
    for f in feats:
        zs = [b["z0"] for b in by_road.get(f["gml_id"], []) if b.get("z0") is not None]
        if ctx_tree is not None and len(zs) < 5:
            idx = ctx_tree.query(f["geom_xy"].buffer(60))
            zs += [ctx[i]["z0"] for i in idx[:200] if ctx[i].get("z0") is not None]
        f["zg"] = round(statistics.median(zs), 1) if zs else round(z_city, 1)

    official = load_official(code)
    official_by_no = {}  # Sagamihara's table lists numbers like 1・3・1／1・4・1
    for o in official.values():
        for n in (o.get("official_no") or "").split("／"):
            if n:
                official_by_no.setdefault(norm(n), o)
    # names and route keys
    for f in feats:
        if code == "13106":
            f["route_name"] = tokyo_name(f["name"])
            f["key"] = norm(f["name"])
        elif code == "22130":
            f["key"] = norm(f["name"])
            o = official.get(f["key"])
            f["route_name"] = (o.get("current_name") or o.get("route_name")) if o else None
        else:
            f["key"] = norm(f["name"])
            o = official.get(f["key"])
            f["route_name"] = f["name"]
            f["route_no"] = (o.get("official_no") if o and o.get("official_no") else f["serial"]) or ""
        if code == "14150":
            # PLATEAU has no width or length here: width from the city's table (計画幅員) for its routes,
            # otherwise the median cross-section of the plan polygon; length = measured centreline
            # the serial number (3・4・9) names the planned segment, so look it up first, then the route name;
            # otherwise plan area / centreline length, as the first version did
            ws = num((official_by_no.get(norm(f["serial"])) or {}).get("width_m"))
            wn = num((official.get(f["key"]) or {}).get("width_m"))
            wm = round(f["geom_xy"].area / f["centerline_m"], 1) if f["centerline_m"] else None
            f["width"] = ws or wn or wm
            f["width_src"] = "table (serial)" if ws else "table (name)" if wn else "measured"
            f["length_m"] = round(f["centerline_m"], -1)
        else:
            f["length_m"] = f["length_attr"]

    groups = defaultdict(list)
    for f in feats:
        groups[f["key"]].append(f)
    routes = []
    for key, fs in groups.items():
        dated = [f for f in fs if f["year"]]
        first = min(dated, key=lambda f: f["year"]) if dated else fs[0]
        n = sum(f["sections"] for f in fs)
        nb = sum(f["sections_built"] for f in fs)
        area = sum(f["geom_xy"].area for f in fs)
        built_area = sum(f["geom_xy"].area * f["area_pct"] / 100 for f in fs)
        cl = sum(f["centerline_m"] for f in fs)
        attr_lens = {f["length_attr"] for f in fs if f["length_attr"]}
        plan_len = sum(attr_lens) if attr_lens and code != "14150" else cl
        bl = [b for f in fs for b in by_road.get(f["gml_id"], [])]
        o = official.get(key) or {}
        off_len = num(o.get("length_m_off"))
        share = num(o.get("share_seibi_gaisei"))
        ratio = plan_len / off_len if off_len else None
        comparable = bool(ratio and LO <= ratio <= HI and share is not None)
        built_pct = round(100 * nb / n) if n else round(100 * built_area / area) if area else 0
        fin, oc = outlook(built_pct, first["year"])
        r = {
            "gml_ids": [f["gml_id"] for f in fs],
            "route_no": clean_no(first["route_no"] if code != "14150" else (o.get("official_no") or Counter(f["serial"] for f in fs).most_common(1)[0][0] or "")),
            "route_name": first.get("route_name"),
            "year": first["year"], "age": NOW - first["year"] if first["year"] else None, "exact": first["exact"],
            "width_m": num(o.get("width_m")) or (statistics.median([f["width"] for f in fs if f["width"]]) if any(f["width"] for f in fs) else None),
            "length_m": round(cl, -1),
            "official_pct": round(100 * share) if comparable else None,
            "on_hold_m": num(o.get("on_hold_m")) or None,
            "bldg_on_line": len(bl),
            "built_pct": built_pct, "area_pct": round(100 * built_area / area) if area else 0,
            "residents": round(sum(b["est_residents"] for b in bl), 1),
            "permit_class": sum(1 for b in bl if b["permit_class"]),
            "finish_year": fin, "outlook": oc,
            "zg": round(statistics.median([f["zg"] for f in fs]), 1),
            # for validation
            "_plan_len": plan_len, "_cl": cl, "_n": n, "_nb": nb, "_official": o, "_ratio": ratio, "_comparable": comparable,
        }
        routes.append(r)
        for f in fs:
            f["official_pct"] = r["official_pct"]
            f["on_hold_m"] = r["on_hold_m"]
            f["route_no_out"] = r["route_no"]
    routes.sort(key=lambda r: (r["year"] or 9999, norm(r["route_no"] or r["route_name"] or "")))
    return {"code": code, "feats": feats, "routes": routes, "on": on, "ctx": ctx, "z_city": z_city,
            "pop_cells": len(pop), "bldg_parsed": len(brecs), "bldg_files": len(bfiles)}


def export(res):
    code, feats, routes, on, ctx = res["code"], res["feats"], res["routes"], res["on"], res["ctx"]
    c = CITIES[code]
    by_road = defaultdict(list)
    for b in on:
        by_road[b["road_id"]].append(b)
    planned, ghosts = [], []
    for f in feats:
        bl = by_road.get(f["gml_id"], [])
        fin, oc = outlook(f["built_pct"], f["year"])
        props = {
            "gml_id": f["gml_id"], "route_no": f.get("route_no_out") or f["route_no"], "route_name": f.get("route_name"),
            "year": f["year"], "age": NOW - f["year"] if f["year"] else None, "exact": f["exact"], "age_basis": f["age_basis"],
            "width_m": f["width"], "length_m": f["length_m"], "start_loc": f["start_loc"], "end_loc": f["end_loc"],
            "built_pct": f["built_pct"], "area_pct": f["area_pct"], "status_est": status(f["built_pct"]),
            "official_pct": f.get("official_pct"), "on_hold_m": f.get("on_hold_m"), "first_notice": f["first_notice"],
            "bldg_on_line": len(bl), "residents": round(sum(b["est_residents"] for b in bl), 1),
            "finish_year": fin, "outlook": oc, "zg": f["zg"],
        }
        planned.append({"type": "Feature", "properties": props, "geometry": round_geojson(f["geom_ll"], 6)})
        gj = round_geojson(to_ll(code, f["ghost_xy"]), 6) if f.get("ghost_xy") is not None and f["ghost_m2"] >= 30 else None
        if gj:
            ghosts.append({"type": "Feature", "properties": {"gml_id": f["gml_id"], "age": props["age"], "built_pct": f["built_pct"],
                                                             "width_m": f["width"]}, "geometry": gj})
    bldg = []
    for b in on:
        bldg.append({"type": "Feature", "properties": {
            "gml_id": b["gml_id"], "road_id": b["road_id"], "h": b["h"], "storeys": b["storeys"], "storeys_est": b["storeys_est"],
            "usage_label": b["usage_label"], "permit_class": b["permit_class"], "overlap_pct": b["overlap_pct"],
            "floor_m2": b["floor_m2"], "est_residents": b["est_residents"]},
            "geometry": round_geojson(b["geom_ll"], 6)})
    context = []
    for b in ctx:
        gj = round_geojson(to_ll(code, b["geom_xy"].simplify(1.0)), 5)
        if gj:
            context.append({"type": "Feature", "properties": {"h": b["h"]}, "geometry": gj})
    fc = lambda fs: {"type": "FeatureCollection", "features": fs}
    write_json(DATA / f"{code}_planned.geojson", fc(planned))
    write_json(DATA / f"{code}_ghost.geojson", fc(ghosts))
    write_json(DATA / f"{code}_bldg.geojson", fc(bldg))
    write_json(DATA / f"{code}_context.geojson", fc(context))
    write_json(DATA / f"{code}_routes.json", [{k: v for k, v in r.items() if not k.startswith("_")} for r in routes])

    # validation against the city's own table
    val = validate(code, routes)
    bounds = shapely.union_all([f["geom_ll"] for f in feats]).bounds
    unbuilt = [r for r in routes if r["built_pct"] < TH["built"]]
    oc = Counter(r["outlook"] for r in routes)
    meta = {k: c.get(k) for k in ("code", "city", "pref", "plateau_year", "max_storeys", "max_height", "permit_name", "permit_url",
                                  "contact", "review_url", "review_label", "official_year", "example", "name_en",
                                  "permit_name_en", "contact_en", "review_label_en")}
    meta.update({
        "bounds": list(bounds),
        "buildings": len(on), "buildings_permit_class": sum(1 for b in on if b["permit_class"]),
        "residents_on_line": round(sum(b["est_residents"] for b in on)),
        "residents_unbuilt": round(sum(r["residents"] for r in unbuilt)),
        "routes": len(routes), "routes_unbuilt": len(unbuilt),
        "outlook": {k: oc.get(k, 0) for k in ("done", "year", "after", "never", "unknown")},
        "tiles3d": c["tiles3d"], "geoid_m": c["geoid_m"], "z_city": round(res["z_city"], 1),
        "built": date.today().isoformat(),
    })
    if val:
        meta["validation"] = val
    write_json(DATA / f"{code}_meta.json", meta)

    # downloads
    DOWNLOAD.mkdir(exist_ok=True)
    with open(DOWNLOAD / f"routes_{code}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["route_no", "route_name", "decision_year", "years_since", "exact_year", "width_m", "length_m", "built_pct_est",
                    "area_pct_est", "status_est", "official_pct", "on_hold_m", "buildings_on_line", "of_them_permit_class",
                    "residents_est", "finish_year_at_pace", "outlook"])
        for r in routes:
            w.writerow([r["route_no"], r["route_name"], r["year"], r["age"], r["exact"], r["width_m"], r["length_m"], r["built_pct"],
                        r["area_pct"], status(r["built_pct"]), r["official_pct"], r["on_hold_m"], r["bldg_on_line"], r["permit_class"],
                        r["residents"], r["finish_year"], r["outlook"]])
    road_name = {f["gml_id"]: (f.get("route_no_out") or f["route_no"], f.get("route_name")) for f in feats}
    with open(DOWNLOAD / f"buildings_on_line_{code}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["building_gml_id", "planned_road_gml_id", "route_no", "route_name", "usage", "storeys", "storeys_est", "height_m",
                    "share_inside_line_pct", "fits_article53_limits", "floor_area_m2_est", "residents_est"])
        for b in on:
            no, nm = road_name.get(b["road_id"], ("", ""))
            w.writerow([b["gml_id"], b["road_id"], no, nm, b["usage_label"], b["storeys"], b["storeys_est"], b["h"],
                        b["overlap_pct"], b["permit_class"], b["floor_m2"], b["est_residents"]])
    return meta


def validate(code, routes):
    """Compare with the city's own route table (Hamamatsu 2012 review, Sagamihara 2021 policy). Writes validation_{code}.csv."""
    rows = [r for r in routes if r["_official"]]
    if not rows:
        return None
    out = []
    for r in rows:
        o = r["_official"]
        share = num(o.get("share_seibi_gaisei"))
        dy = num(o.get("decided_year"))
        xs = r["_nb"] / r["_n"] if r["_n"] else None
        cls = lambda x: None if x is None else "整備済" if x >= TH["built"] / 100 else "一部" if x >= TH["partly"] / 100 else "未整備"
        out.append({
            "route_no": r["route_no"], "route_name": r["route_name"], "decision_year": r["year"], "official_decided_year": dy,
            "year_match": None if dy is None or r["year"] is None else int(int(dy) == r["year"]),
            "plan_len_m": round(r["_plan_len"]), "official_length_m": o.get("length_m_off"), "length_ratio": r["_ratio"],
            "comparable": r["_comparable"], "xsec_share": xs, "area_share": r["area_pct"] / 100,
            "official_share": share, "class_ours": cls(xs), "class_official": cls(share) if share is not None else None,
            "diff": None if xs is None or share is None else xs - share, "official_year": o.get("official_year"),
        })
    with open(DOWNLOAD / f"validation_{code}.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    yc = [x for x in out if x["year_match"] is not None]
    cp = [x for x in out if x["comparable"]]
    from scipy.stats import spearmanr
    d = [abs(x["diff"]) for x in cp]
    sp = spearmanr([x["xsec_share"] for x in cp], [x["official_share"] for x in cp])[0] if len(cp) > 2 else None
    built_off = [x for x in cp if x["class_official"] == "整備済"]
    return {
        "year_checked": len(yc), "year_agree": sum(x["year_match"] for x in yc),
        "status_routes": len(cp), "class_agree": sum(1 for x in cp if x["class_ours"] == x["class_official"]),
        "spearman": round(float(sp), 2) if sp is not None else None,
        "median_abs_diff": round(float(np.median(d)), 2) if d else None,
        "mean_diff": round(float(np.mean([x["diff"] for x in cp])), 2) if cp else None,
        "built_recall": f"{sum(1 for x in built_off if x['class_ours'] == '整備済')}/{len(built_off)}",
    }


KEYS = ("buildings", "buildings_permit_class", "residents_on_line", "residents_unbuilt", "routes", "routes_unbuilt", "outlook", "validation")


def write_summary():
    """pipeline/out/summary.json from every city's data/{code}_meta.json, so a partial rebuild never leaves stale lines."""
    summary = {}
    for code in CITIES:
        path = DATA / f"{code}_meta.json"
        if path.exists():
            meta = read_json(path)
            summary[code] = {k: meta.get(k) for k in KEYS} | {"built": meta.get("built")}
    write_json(OUT / "summary.json", summary, indent=1)
    return summary


def main(argv):
    if "--fetch" in argv:
        from .fetch import fetch
        fetch()
    codes = [a for a in argv if a in CITIES] or list(CITIES)
    for code in codes:
        meta = export(build_city(code))
        print(code, {k: meta.get(k) for k in KEYS}, flush=True)
    write_summary()


if __name__ == "__main__":
    main(sys.argv[1:])
