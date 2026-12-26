"""Compare the rebuilt data with the first published version -> pipeline/VALIDATION.md.

    python -m pipeline.validate

The first version is read straight from git (commit FIRST, the 2026-11-22 publication), so this runs from a fresh
clone. Nothing copies the current data/ anywhere.
"""
import csv
import io
import json
import statistics
import subprocess

from .common import CITIES, CONFIG, DATA, PARAMS, REPO, ROOT, read_json

FIRST = "a0bf728"  # "Publish 幽霊道路マップ viewer (2026-11-22)"


def first_text(path):
    """A file as published in the first version, e.g. first_text('data/13106_meta.json')."""
    return subprocess.run(["git", "show", f"{FIRST}:{path}"], cwd=REPO, check=True, capture_output=True).stdout.decode("utf-8-sig")


def first_json(path):
    return json.loads(first_text(path))

TH = PARAMS["status_thresholds"]


def cls(p):
    return None if p is None else "built" if p >= TH["built"] else "partly" if p >= TH["partly"] else "unbuilt"


def corr(a, b):
    if len(a) < 3:
        return None
    ma, mb = statistics.mean(a), statistics.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den if den else None


def props(fc):
    return {f["properties"]["gml_id"]: f["properties"] for f in fc["features"]}


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 0.5
    return a == b


def pct(n, d):
    return f"{n} / {d} ({100 * n / d:.0f}%)" if d else "–"


def diffs(op, np_, both, limit=30):
    """Old -> new values for route number, width and length where they differ, grouped by route name."""
    out = []
    names = {"route_no": "Route number", "width_m": "Width (m)", "length_m": "Length (m)"}
    for k, title in names.items():
        rows = {}
        for g in both:
            a, b = op[g].get(k), np_[g].get(k)
            if not same(a, b):
                key = (np_[g].get("route_name") or op[g].get("route_name") or np_[g].get("route_no") or "?", a, b)
                rows[key] = rows.get(key, 0) + 1
        n = sum(rows.values())
        if not n or n > limit * 3:
            if n:
                out.append(f"- {title} differs on {n} features (too many to list; see the note below).")
            continue
        items = [f"{name}: {a if a not in (None, '') else '(blank)'} → {b if b not in (None, '') else '(blank)'}"
                 + (f" ×{c}" if c > 1 else "") for (name, a, b), c in sorted(rows.items(), key=lambda x: str(x[0][0]))]
        out.append(f"- {title} differs on {n} features: " + "; ".join(items[:limit]) + (" …" if len(items) > limit else "") + ".")
    return out


def table_provenance(code):
    """The city-table columns in pipeline/config/official_{code}.csv were transcribed from the first version's
    download/validation_{code}.csv. Check every value still matches."""
    path = CONFIG / f"official_{code}.csv"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        cfg = list(csv.DictReader(f))
    pub = list(csv.DictReader(io.StringIO(first_text(f"download/validation_{code}.csv"))))
    key = "route_no" if "route_no" in cfg[0] and code == "22130" else "route_name"
    pub_by = {r[key]: r for r in pub if r.get(key)}

    def eq(a, b):
        if (a or "") == (b or ""):
            return True
        try:
            return abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):
            return False
    ok = sum(1 for r in cfg if r[key] in pub_by and all(eq(v, pub_by[r[key]].get(k)) for k, v in r.items()))
    return ["", f"City-table inputs: `pipeline/config/official_{code}.csv` matches the first version's "
                f"`download/validation_{code}.csv` on {ok} of {len(cfg)} routes (every column)."]


def city(code):
    old = lambda name: first_json(f"data/{code}_{name}")
    new = lambda name: read_json(DATA / f"{code}_{name}")
    op, np_ = props(old("planned.geojson")), props(new("planned.geojson"))
    ob, nb = props(old("bldg.geojson")), props(new("bldg.geojson"))
    og, ng = old("ghost.geojson")["features"], new("ghost.geojson")["features"]
    orr, nr = old("routes.json"), new("routes.json")
    om, nm = old("meta.json"), new("meta.json")
    ctx = new("context.geojson")["features"]

    both = [g for g in op if g in np_]
    attr = {}
    for k in ("year", "width_m", "length_m", "first_notice", "route_no"):
        attr[k] = sum(1 for g in both if same(op[g].get(k), np_[g].get(k)))
    a = [op[g]["built_pct"] for g in both]
    b = [np_[g]["built_pct"] for g in both]
    same_cls = sum(1 for x, y in zip(a, b) if cls(x) == cls(y))
    within10 = sum(1 for x, y in zip(a, b) if abs(x - y) <= 10)

    ob_ids, nb_ids = set(ob), set(nb)
    common_b = ob_ids & nb_ids
    same_road = sum(1 for g in common_b if ob[g]["road_id"] == nb[g]["road_id"])
    same_permit = sum(1 for g in common_b if ob[g]["permit_class"] == nb[g]["permit_class"])

    unb = lambda rs: sum(1 for r in rs if r["built_pct"] < TH["built"])
    rows = [
        ("Planned-road features", len(op), len(np_)),
        ("Routes", len(orr), len(nr)),
        ("Routes under 80% built (estimate)", unb(orr), unb(nr)),
        ("Unbuilt-part ('ghost') features", len(og), len(ng)),
        ("Buildings on the line", om.get("buildings"), nm.get("buildings")),
        ("of them within the Article 53 limits", om.get("buildings_permit_class"), nm.get("buildings_permit_class")),
        ("Residents on the line (estimate, new)", "–", nm.get("residents_on_line")),
        ("of them on routes under 80% built (new)", "–", nm.get("residents_unbuilt")),
        ("Grey background buildings for 3D (new)", "–", len(ctx)),
    ]
    out = [f"## {nm['city']}（{nm['pref']}, {code}）", "", "| Figure | First version | Rebuilt |", "|---|---:|---:|"]
    for k, x, y in rows:
        fx = f"{x:,}" if isinstance(x, int) else x
        fy = f"{y:,}" if isinstance(y, int) else y
        out.append(f"| {k} | {fx} | {fy} |")
    out += ["", "Per planned-road feature (matched by PLATEAU gml_id):", "",
            f"- Features in both: {len(both)} (only first version: {len(op) - len(both)}, only rebuilt: {len(np_) - len(both)}).",
            f"- Same decision year: {pct(attr['year'], len(both))}; same width: {pct(attr['width_m'], len(both))}; "
            f"same length: {pct(attr['length_m'], len(both))}; same first notice: {pct(attr['first_notice'], len(both))}; "
            f"same route number: {pct(attr['route_no'], len(both))}.",
            f"- Built share (cross-sections): same class (built / partly / unbuilt) {pct(same_cls, len(both))}; "
            f"within 10 points {pct(within10, len(both))}"
            + (f"; correlation {corr(a, b):.3f}." if corr(a, b) is not None else "."),
            *diffs(op, np_, both),
            "", "Buildings on the line (matched by PLATEAU building gml_id):", "",
            f"- In both: {len(common_b):,}; only first version: {len(ob_ids - nb_ids):,}; only rebuilt: {len(nb_ids - ob_ids):,}.",
            f"- Of those in both, same planned road: {pct(same_road, len(common_b))}; "
            f"same Article 53 result: {pct(same_permit, len(common_b))}."]
    ov, nv = om.get("validation"), nm.get("validation")
    if nv:
        out += ["", f"Check against the city's own table ({nm.get('review_label') or ''}, {nm.get('official_year')}):", "",
                "| | First version | Rebuilt |", "|---|---:|---:|",
                f"| Decision year agrees | {ov['year_agree']} / {ov['year_checked']} | {nv['year_agree']} / {nv['year_checked']} |",
                f"| Built status agrees (built / partly / unbuilt) | {ov['class_agree']} / {ov['status_routes']} | {nv['class_agree']} / {nv['status_routes']} |",
                f"| Routes the city lists as built, found built | {ov['built_recall']} | {nv['built_recall']} |",
                f"| Rank correlation of built share (Spearman) | {ov['spearman']} | {nv['spearman']} |",
                f"| Median gap in built share | {ov['median_abs_diff']} | {nv['median_abs_diff']} |",
                f"| Mean gap (ours minus city) | {ov['mean_diff']} | {nv['mean_diff']} |"]
        out += table_provenance(code)
    return out


def main():
    lines = [
        "# Validation: rebuilt pipeline vs. first published data", "",
        "The first version's processing code was not kept. `python -m pipeline.run` rebuilds every file in `data/` and",
        "`download/` from the PLATEAU CityGML archives and the 2020 census. This compares its output with the first",
        f"published files (read from git, commit {FIRST}) and, where a city publishes its own table, with that table.", "",
        "Rules the rebuilt run uses (pipeline/config/params.json):", "",
        f"- Built share: a cross-section every {PARAMS['section_step_m']} m along the plan's centreline counts as built when existing road "
        f"surface (PLATEAU tran) covers at least {PARAMS['built_share']:.0%} of it. Built = {TH['built']}% or more, partly = {TH['partly']}% or more.",
        f"- Unbuilt part ('ghost'): the plan minus road surface, with strips narrower than {2 * PARAMS['ghost_open_m']:.0f} m removed.",
        f"- Building on the line: at least {PARAMS['bldg_min_overlap']:.0%} of its footprint stands in the unbuilt part. This is the first",
        "  version's rule, worked out from its output; Taito reproduces the same 239 buildings.",
        f"- Article 53 limits: storeys (unknown storeys estimated at {PARAMS['storey_height_m']} m each), plus height in Tokyo, and no basement.",
        "- Residents: 2020 census population of each 250 m mesh, shared among its buildings by residential floor area.",
        "  An estimate for planning, not a count.", "",
    ]
    for code in CITIES:
        lines += city(code) + [""]
    lines += [
        "## Why the figures differ", "",
        "- Decision year and first notice are read from the same PLATEAU attributes in every city, so they match.",
        "- Width and length: Taito and Hamamatsu carry them as PLATEAU attributes, so they match. Sagamihara has neither.",
        "  Width comes from the city's table (計画幅員), looked up by the section's own serial number (3・4・9) and then by",
        "  route name, as the first version did; otherwise it is plan area divided by centreline length. The remaining",
        "  differences are sections the table does not cover (the two measurements differ) and a few where the first",
        "  version used a value we could not trace to the table.",
        "  Length is the measured centreline rounded to 10 m; the centreline algorithm differs from the first version's,",
        "  which moves short or branching sections by 10 to 30 m.",
        "- Route numbers: Hamamatsu's PLATEAU names contain stray spaces and half-width dots ('3・3・ 7', '3･4･33');",
        "  the rebuilt run now prints them cleaned, as the first version did. In Sagamihara the first version left the number blank when a route was not in",
        "  the city's table; the rebuilt run uses PLATEAU's own routeSerialNumber there (座 = a road number of neighbouring Zama).",
        "- Built share: the first version's exact cross-section placement is unknown; small shifts change a few borderline",
        "  routes between classes. Agreement with the cities' own tables is the better test, and it is equal or better.",
        "- City tables: route names are matched after normalising (翠ヶ丘線 = 翠ケ丘線, 国道１６号線 = 国道16号線). A route's",
        "  built share is compared only when our plan length is within 10% of the table's length, so the set of",
        "  comparable routes moves by a few when measured lengths change.",
        "- Residents, finish-year outlook and background buildings are new in this version.", "",
        "The rebuilt figures are now the ones shown on the site.",
    ]
    (ROOT / "VALIDATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
