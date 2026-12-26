"""Geometry helpers: lon/lat <-> plane rectangular metres, polygons from parsed rings."""
import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import MultiPolygon, Polygon

from .common import CITIES

_TR = {}


def _tr(code, inverse=False):
    key = (code, inverse)
    if key not in _TR:
        a, b = 6668, CITIES[code]["epsg_xy"]
        _TR[key] = Transformer.from_crs(b, a, always_xy=True) if inverse else Transformer.from_crs(a, b, always_xy=True)
    return _TR[key]


def to_xy(code, g):
    t = _tr(code)
    return shapely.transform(g, lambda a: np.column_stack(t.transform(a[:, 0], a[:, 1])))


def to_ll(code, g):
    t = _tr(code, True)
    return shapely.transform(g, lambda a: np.column_stack(t.transform(a[:, 0], a[:, 1])))


def poly_from(polys):
    """Shapely (Multi)Polygon from parse.py ring lists, repaired."""
    ps = []
    for rings in polys:
        if len(rings[0]) < 4:
            continue
        ps.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]))
    if not ps:
        return None
    g = MultiPolygon(ps) if len(ps) > 1 else ps[0]
    if not g.is_valid:
        g = shapely.make_valid(g)
        g = shapely.union_all([p for p in shapely.get_parts(g) if p.geom_type == "Polygon"]) if g.geom_type == "GeometryCollection" else g
    return g


def round_geojson(g, nd=6):
    """(Multi)Polygon as a GeoJSON geometry with coordinates on a 10^-nd degree grid; None if nothing is left.

    Rounding can collapse a tiny outline into a line, a point or an empty ring; those parts are dropped.
    """
    if g is None or g.is_empty:
        return None
    g = shapely.set_precision(g, 10 ** -nd)
    polys = [p for p in shapely.get_parts(g) if p.geom_type == "Polygon" and not p.is_empty and p.area > 0]
    if not polys:
        return None

    def ring(rg):
        return [[round(x, nd), round(y, nd)] for x, y in rg.coords]

    def poly(p):
        return [ring(p.exterior)] + [ring(h) for h in p.interiors if len(h.coords) >= 4]
    if len(polys) == 1:
        return {"type": "Polygon", "coordinates": poly(polys[0])}
    return {"type": "MultiPolygon", "coordinates": [poly(p) for p in polys]}
