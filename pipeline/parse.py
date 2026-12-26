"""Parse PLATEAU CityGML (EPSG:6697: lat, lon, height) into plain Python records.

- urf TrafficFacility (planned roads, function 3011) with their decision attributes
- tran Road LOD1 surfaces (existing road area)
- bldg Building footprints with height, storeys and usage
Coordinates come out as (lon, lat) tuples; heights are dropped except where noted.
"""
from pathlib import Path

from lxml import etree

GML = "{http://www.opengis.net/gml}"


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _rings(el):
    """Polygons under el as [[exterior, hole, ...], ...]; each ring a list of (lon, lat)."""
    out = []
    for poly in el.iter(GML + "Polygon"):
        rings = []
        for ring in poly.iter(GML + "LinearRing"):
            pos = ring.find(GML + "posList")
            if pos is None or not pos.text:
                continue
            v = [float(x) for x in pos.text.split()]
            dim = int(pos.get("srsDimension") or 3)
            rings.append([(v[i + 1], v[i]) for i in range(0, len(v) - dim + 1, dim)])
        if rings:
            out.append(rings)
    return out


def _z(el):
    zs = []
    for pos in el.iter(GML + "posList"):
        v = pos.text.split()
        zs.extend(float(v[i]) for i in range(2, len(v), 3))
    return zs


def _text_fields(el, skip=("lod1MultiSurface", "lod0MultiSurface", "lod1Solid", "lod2Solid", "lod0RoofEdge", "lod0FootPrint",
                         "boundedBy", "appearance", "dataQualityAttribute", "lod2MultiSurface", "lod3Solid", "lod4Solid")):
    """Flatten leaf text children into {localname: text}; first value wins, nested names joined by '.'."""
    out = {}

    def walk(node, prefix):
        for ch in node:
            if not isinstance(ch.tag, str):
                continue
            name = _local(ch.tag)
            if name in skip:
                continue
            if name.endswith("Attribute") and ch.get("name"):
                v = ch.find("{*}value")
                if v is not None and v.text and v.text.strip():
                    out.setdefault("gen:" + ch.get("name"), v.text.strip())
                continue
            if len(ch):
                walk(ch, name if not prefix else prefix)
            elif ch.text and ch.text.strip():
                key = name if name not in out else f"{prefix}.{name}" if prefix else name
                out.setdefault(key, ch.text.strip())
                uom = ch.get("uom")
                if uom:
                    out.setdefault(key + "@uom", uom)
    walk(el, "")
    return out


def urf_roads(paths):
    """Planned-road records from urf TrafficFacility files."""
    recs = []
    for p in paths:
        for _, el in etree.iterparse(str(p), events=("end",), tag="{*}TrafficFacility", huge_tree=True):
            f = _text_fields(el)
            f["gml_id"] = el.get(GML + "id")
            geom = el.find("{*}lod1MultiSurface")
            f["polys"] = _rings(geom) if geom is not None else []
            f["file"] = Path(p).name
            recs.append(f)
            el.clear()
    return recs


def tran_roads(path):
    """Road LOD1 surfaces (list of polygons) from one tran mesh file."""
    polys = []
    for _, el in etree.iterparse(str(path), events=("end",), tag="{*}Road", huge_tree=True):
        g = el.find("{*}lod1MultiSurface")
        if g is not None:
            polys.extend(_rings(g))
        el.clear()
    return polys


def buildings(path):
    """Building records: 2D footprint (LOD0 footprint or roof edge, else LOD1 solid bottom), height, storeys, usage."""
    recs = []
    for _, el in etree.iterparse(str(path), events=("end",), tag="{*}Building", huge_tree=True):
        f = {"gml_id": el.get(GML + "id")}
        for ch in el:
            if not isinstance(ch.tag, str) or not ch.text or not ch.text.strip():
                continue
            n = _local(ch.tag)
            try:
                if n == "measuredHeight":
                    f["h"] = float(ch.text)
                elif n == "storeysAboveGround":
                    f["storeys"] = int(ch.text)
                elif n == "storeysBelowGround":
                    f["below"] = int(ch.text)
                elif n == "usage":
                    f["usage"] = ch.text.strip()
            except ValueError:
                pass
        for d in el.iter("{*}BuildingDetailAttribute"):
            for ch in d:
                if isinstance(ch.tag, str) and ch.text and ch.text.strip():
                    n = _local(ch.tag)
                    if n in ("buildingStructureType", "detailedUsage", "totalFloorArea", "buildingFootprintArea",
                             "buildingRoofEdgeArea", "surveyYear", "fireproofStructureType"):
                        f.setdefault(n, ch.text.strip())
            break
        polys = []
        for tag in ("lod0FootPrint", "lod0RoofEdge"):
            g = el.find("{*}" + tag)
            if g is not None:
                polys = _rings(g)
                if polys:
                    break
        if not polys:
            g = el.find("{*}lod1Solid")
            if g is not None:
                best, bz = None, None
                for poly in g.iter(GML + "Polygon"):
                    pos = poly.find(".//" + GML + "posList")
                    v = [float(x) for x in pos.text.split()]
                    z = sum(v[2::3]) / max(1, len(v) // 3)
                    if bz is None or z < bz:
                        bz, best = z, poly
                if best is not None:
                    polys = _rings(best)
        f["polys"] = polys
        g1 = el.find("{*}lod1Solid")
        zs = _z(g1) if g1 is not None else []
        if zs:
            f["z0"] = round(min(zs), 2)
        recs.append(f)
        el.clear()
    return recs
