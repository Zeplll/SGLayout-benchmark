from __future__ import annotations

import math
from typing import Any

from structural_intent_checkers.templates import check_schema_has_geometry


def instances(schema: dict[str, Any]) -> list[dict[str, Any]]:
    cells = schema.get("cells", [])
    if not isinstance(cells, list) or not cells:
        return []
    top = cells[0] if isinstance(cells[0], dict) else {}
    rows = top.get("instances", []) if isinstance(top, dict) else []
    if not isinstance(rows, list):
        return []
    return [r for r in rows if isinstance(r, dict)]


def polygons(schema: dict[str, Any]) -> list[dict[str, Any]]:
    rows = schema.get("flattened_polygons", []) or schema.get("polygons", [])
    if not isinstance(rows, list):
        return []
    return [r for r in rows if isinstance(r, dict)]


def ports(schema: dict[str, Any]) -> list[dict[str, Any]]:
    rows = schema.get("ports", [])
    if not isinstance(rows, list):
        return []
    return [r for r in rows if isinstance(r, dict)]


def _synthesized_paths_from_polygons(schema: dict[str, Any]) -> list[dict[str, Any]]:
    polys = polygons(schema)
    if not polys:
        return []

    port_rows = ports(schema)
    by_layer: dict[tuple[int, int], list[dict[str, Any]]] = {}
    for row in polys:
        layer = row.get("layer")
        if not (isinstance(layer, list) and len(layer) >= 2):
            continue
        key = (int(layer[0]), int(layer[1]))
        by_layer.setdefault(key, []).append(row)

    out: list[dict[str, Any]] = []
    for idx, (layer_key, rows) in enumerate(sorted(by_layer.items()), start=1):
        bb = bbox_union(rows)
        if not bb:
            continue
        w, h = bbox_wh(bb)
        if w <= 0.0 or h <= 0.0:
            continue

        layer_ports = [
            p
            for p in port_rows
            if isinstance(p.get("layer"), list)
            and len(p.get("layer", [])) >= 2
            and int(p["layer"][0]) == layer_key[0]
            and int(p["layer"][1]) == layer_key[1]
        ]
        widths = [float(p.get("width")) for p in layer_ports if isinstance(p.get("width"), (int, float))]
        width = sum(widths) / len(widths) if widths else min(w, h)

        centers = []
        for p in layer_ports:
            c = p.get("center")
            if isinstance(c, list) and len(c) >= 2 and isinstance(c[0], (int, float)) and isinstance(c[1], (int, float)):
                centers.append((float(c[0]), float(c[1])))
        if len(centers) >= 2:
            length = max(
                math.hypot(centers[i][0] - centers[j][0], centers[i][1] - centers[j][1])
                for i in range(len(centers))
                for j in range(i + 1, len(centers))
            )
        else:
            length = max(w, h)

        out.append(
            {
                "id": f"path_polygon_proxy_{idx}",
                "layer": [layer_key[0], layer_key[1]],
                "width": float(width),
                "length": float(length),
                "bbox": bb,
                "source": "polygon_proxy",
            }
        )
    return out


def paths(schema: dict[str, Any]) -> list[dict[str, Any]]:
    rows = schema.get("paths", [])
    if not isinstance(rows, list):
        rows = []
    out = [r for r in rows if isinstance(r, dict)]
    if out:
        return out
    return _synthesized_paths_from_polygons(schema)


def layer_rows(schema: dict[str, Any], layer: list[int]) -> list[dict[str, Any]]:
    return [r for r in polygons(schema) if r.get("layer") == layer]


def path_rows(schema: dict[str, Any], layer: list[int] | None = None) -> list[dict[str, Any]]:
    rows = paths(schema)
    if layer is None:
        return rows
    return [r for r in rows if r.get("layer") == layer]


def bbox(row: dict[str, Any]) -> list[float] | None:
    b = row.get("bbox")
    if not (isinstance(b, list) and len(b) == 4):
        return None
    try:
        return [float(b[0]), float(b[1]), float(b[2]), float(b[3])]
    except Exception:
        return None


def bbox_union(rows: list[dict[str, Any]]) -> list[float] | None:
    bbs = [bbox(r) for r in rows]
    bbs = [b for b in bbs if b is not None]
    if not bbs:
        return None
    return [
        min(b[0] for b in bbs),
        min(b[1] for b in bbs),
        max(b[2] for b in bbs),
        max(b[3] for b in bbs),
    ]


def bbox_wh(b: list[float] | None) -> tuple[float, float]:
    if not b:
        return (0.0, 0.0)
    return (max(0.0, float(b[2]) - float(b[0])), max(0.0, float(b[3]) - float(b[1])))


def bbox_area(b: list[float] | None) -> float:
    w, h = bbox_wh(b)
    return w * h


def bbox_overlap_area(a: list[float], b: list[float]) -> float:
    dx = max(0.0, min(float(a[2]), float(b[2])) - max(float(a[0]), float(b[0])))
    dy = max(0.0, min(float(a[3]), float(b[3])) - max(float(a[1]), float(b[1])))
    return dx * dy


def bbox_distance(a: list[float], b: list[float]) -> float:
    dx = max(0.0, max(float(a[0]) - float(b[2]), float(b[0]) - float(a[2])))
    dy = max(0.0, max(float(a[1]) - float(b[3]), float(b[1]) - float(a[3])))
    return math.hypot(dx, dy)


def total_area(rows: list[dict[str, Any]]) -> float:
    out = 0.0
    for r in rows:
        a = r.get("area")
        if isinstance(a, (int, float)):
            out += float(a)
    return out


def total_perimeter(rows: list[dict[str, Any]]) -> float:
    out = 0.0
    for r in rows:
        p = r.get("perimeter")
        if isinstance(p, (int, float)):
            out += float(p)
    return out


def total_path_length(rows: list[dict[str, Any]]) -> float:
    out = 0.0
    for r in rows:
        length = r.get("length")
        if isinstance(length, (int, float)):
            out += float(length)
    return out


def weighted_centroid(rows: list[dict[str, Any]]) -> tuple[float | None, float | None]:
    wx = 0.0
    wy = 0.0
    wsum = 0.0
    for r in rows:
        c = r.get("centroid")
        a = r.get("area")
        if not (isinstance(c, list) and len(c) >= 2 and isinstance(a, (int, float))):
            continue
        aa = float(a)
        wx += aa * float(c[0])
        wy += aa * float(c[1])
        wsum += aa
    if wsum > 0:
        return (wx / wsum, wy / wsum)
    return (None, None)


def connected_components_count(rows: list[dict[str, Any]], tol: float = 1e-6) -> int:
    bbs = [bbox(r) for r in rows]
    bbs = [b for b in bbs if b is not None]
    n = len(bbs)
    if n == 0:
        return 0
    seen = [False] * n
    comps = 0
    for i in range(n):
        if seen[i]:
            continue
        comps += 1
        stack = [i]
        seen[i] = True
        while stack:
            u = stack.pop()
            for v in range(n):
                if seen[v]:
                    continue
                a = bbs[u]
                b = bbs[v]
                touch = not (
                    a[2] < b[0] - tol
                    or b[2] < a[0] - tol
                    or a[3] < b[1] - tol
                    or b[3] < a[1] - tol
                )
                if touch:
                    seen[v] = True
                    stack.append(v)
    return comps


def rect_like(row: dict[str, Any], tol: float = 0.95) -> bool:
    b = bbox(row)
    if not b:
        return False
    a = row.get("area")
    if not isinstance(a, (int, float)):
        return False
    ba = bbox_area(b)
    if ba <= 0:
        return False
    return float(a) / ba >= tol


def points(row: dict[str, Any]) -> list[tuple[float, float]]:
    pts = row.get("points")
    if not isinstance(pts, list):
        return []
    out: list[tuple[float, float]] = []
    for p in pts:
        if not (isinstance(p, list) and len(p) >= 2):
            continue
        try:
            out.append((float(p[0]), float(p[1])))
        except Exception:
            pass
    return out


def port_map(schema: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for p in ports(schema):
        name = str(p.get("name", ""))
        if name:
            out[name] = p
    return out


def first_two_port_names(schema: dict[str, Any]) -> list[str]:
    names = sorted([str(p.get("name", "")) for p in ports(schema) if str(p.get("name", ""))])
    return names[:2]


def angle_delta(a: float, b: float) -> float:
    da = float(a) % 360.0
    db = float(b) % 360.0
    d = abs(da - db) % 360.0
    return min(d, 360.0 - d)


def estimate_width_from_ports(schema: dict[str, Any]) -> float | None:
    widths = [float(p.get("width")) for p in ports(schema) if isinstance(p.get("width"), (int, float))]
    if not widths:
        return None
    return sum(widths) / len(widths)


def estimate_length_from_polygons(rows: list[dict[str, Any]], width: float | None) -> float | None:
    if width is None or width <= 0:
        return None
    area = total_area(rows)
    if area <= 0:
        return None
    return area / width


def point_to_bbox_distance(x: float, y: float, b: list[float]) -> float:
    dx = 0.0
    if x < b[0]:
        dx = b[0] - x
    elif x > b[2]:
        dx = x - b[2]
    dy = 0.0
    if y < b[1]:
        dy = b[1] - y
    elif y > b[3]:
        dy = y - b[3]
    return math.hypot(dx, dy)


def summarize_ports(schema: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in ports(schema):
        row = {
            "name": p.get("name"),
            "layer": p.get("layer"),
            "center": p.get("center"),
            "orientation": p.get("orientation"),
            "width": p.get("width"),
        }
        rows.append(row)
    return rows


def finalize(schema: dict[str, Any], results: list[dict[str, Any]]) -> dict[str, Any]:
    if not instances(schema) and not polygons(schema):
        results.append(check_schema_has_geometry(schema, check_id="missing_geometry"))
    from structural_intent_checkers.templates import build_report

    return build_report(results)
