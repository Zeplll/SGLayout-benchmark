from __future__ import annotations

from typing import Any

from .core import CheckResult, _as_layer, _bbox_center, _bbox_contains, _bbox_expand, _bbox_from_any_row, _bbox_h, _bbox_w, _between, _polygon_area_or_bbox_area, _polygon_intersects_rect, _polygon_notch_depth, _polygons, _polygons_on_layer, _port, _strict_bbox_overlap, fail, ok

CATEGORY_TITLE = 'Polygon Geometry'
CATEGORY_FUNCTIONS = [
    'check_polygon_area_between',
    'check_polygon_bbox_area_ratio_between',
    'check_polygon_notch_depth_between',
    'check_polygon_bbox_size_between',
    'check_polygon_bbox_aspect_ratio_between',
    'check_polygon_fill_ratio_between',
    'check_polygon_layer_away_from_ports',
    'check_two_rects_nonoverlap_gap_between',
    'check_two_rects_left_right_area_ratio_min',
    'check_polygon_conformal_offset_between_layers',
    'check_via_bbox_matches_layer_overlap',
]

def check_polygon_area_between(schema: dict[str, Any], lo: float, hi: float, index: int=0, layer: list[int] | None=None, check_id: str='polygon_area_between') -> CheckResult:
    """Check selected top-level polygon area is within [lo, hi], optionally filtered by layer."""
    polys = _polygons(schema)
    if layer is not None:
        target = _as_layer(layer)
        polys = [p for p in polys if _as_layer(p.get('layer')) == target]
    if index >= len(polys):
        return fail(check_id, 'polygon area in range', [lo, hi], None, 'polygons', 'missing_key')
    area = polys[index].get('area')
    if area is None:
        return fail(check_id, 'polygon area in range', [lo, hi], None, 'polygon.area', 'missing_key')
    if not _between(float(area), lo, hi):
        return fail(check_id, 'polygon area in range', [lo, hi], area, 'polygon.area')
    return ok(check_id, 'polygon area in range', [lo, hi], area)

def check_polygon_bbox_area_ratio_between(schema: dict[str, Any], lo: float, hi: float, index: int=0, layer: list[int] | None=None, check_id: str='polygon_bbox_area_ratio_between') -> CheckResult:
    """Check (polygon bbox area / polygon area) is within [lo, hi], optionally filtered by layer."""
    polys = _polygons(schema)
    if layer is not None:
        target = _as_layer(layer)
        polys = [p for p in polys if _as_layer(p.get('layer')) == target]
    if index >= len(polys):
        return fail(check_id, 'polygon bbox/area ratio in range', [lo, hi], None, 'polygons', 'missing_key')
    poly = polys[index]
    b = poly.get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'polygon bbox valid', '[x0,y0,x1,y1]', b, 'polygon.bbox', 'invalid_type')
    area = poly.get('area')
    if area is None:
        return fail(check_id, 'polygon area defined', 'area>0', area, 'polygon.area', 'missing_key')
    if float(area) <= 0:
        return fail(check_id, 'polygon area defined', 'area>0', area, 'polygon.area', 'invalid_type')
    bbox_area = _bbox_w(b) * _bbox_h(b)
    ratio = float(bbox_area) / float(area)
    if not _between(ratio, lo, hi):
        return fail(check_id, 'polygon bbox/area ratio in range', [lo, hi], ratio, {'bbox': b, 'area': area, 'bbox_area': bbox_area})
    return ok(check_id, 'polygon bbox/area ratio in range', [lo, hi], ratio, {'bbox': b, 'area': area, 'bbox_area': bbox_area})

def check_polygon_notch_depth_between(schema: dict[str, Any], lo: float, hi: float, index: int=0, layer: list[int] | None=None, check_id: str='polygon_notch_depth_between') -> CheckResult:
    """Check detected polygon notch depth is within [lo, hi]."""
    polys = _polygons(schema)
    if layer is not None:
        target = _as_layer(layer)
        polys = [p for p in polys if _as_layer(p.get('layer')) == target]
    if index >= len(polys):
        return fail(check_id, 'polygon notch depth in range', [lo, hi], None, 'polygons', 'missing_key')
    poly = polys[index]
    depth, detail = _polygon_notch_depth(poly)
    if depth is None:
        return fail(check_id, 'polygon notch depth detectable', 'detectable depth', None, detail, 'missing_key')
    if not _between(depth, lo, hi):
        return fail(check_id, 'polygon notch depth in range', [lo, hi], depth, detail)
    return ok(check_id, 'polygon notch depth in range', [lo, hi], depth, detail)

def check_polygon_bbox_size_between(schema: dict[str, Any], layer: list[int], width_range: list[float] | None=None, height_range: list[float] | None=None, min_count: int=1, check_id: str='polygon_bbox_size_between') -> CheckResult:
    """Check bbox width/height range for polygons on a target layer."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'polygon bbox size range', '[layer, datatype]', layer, 'layer', 'invalid_type')
    rows: list[dict[str, Any]] = []
    for p in _polygons(schema):
        got = _as_layer(p.get('layer'))
        if got != target:
            continue
        b = p.get('bbox')
        if isinstance(b, list) and len(b) == 4:
            w = float(b[2]) - float(b[0])
            h = float(b[3]) - float(b[1])
            rows.append({'w': w, 'h': h, 'bbox': b})
    if len(rows) < int(min_count):
        return fail(check_id, 'polygon bbox size range', {'min_count': int(min_count)}, len(rows), {'layer': list(target)}, 'missing_key')

    def _in_range(v: float, rr: list[float] | None) -> bool:
        if rr is None:
            return True
        return _between(float(v), float(rr[0]), float(rr[1]), inclusive=True)

    def _row_match(row: dict[str, Any]) -> bool:
        w = float(row['w'])
        h = float(row['h'])
        if width_range is not None and height_range is not None:
            return _in_range(w, width_range) and _in_range(h, height_range) or (_in_range(h, width_range) and _in_range(w, height_range))
        if width_range is not None:
            return _in_range(w, width_range) or _in_range(h, width_range)
        if height_range is not None:
            return _in_range(h, height_range) or _in_range(w, height_range)
        return True
    matched = [r for r in rows if _row_match(r)]
    if len(matched) >= int(min_count):
        return ok(check_id, 'polygon bbox size range', {'width_range': width_range, 'height_range': height_range, 'min_count': int(min_count)}, {'matched_count': len(matched), 'rows': matched})
    if rows:
        observed: Any = {'matched_count': len(matched), 'rows': rows}
        return fail(check_id, 'polygon bbox size range', {'width_range': width_range, 'height_range': height_range, 'min_count': int(min_count)}, observed, {'layer': list(target)})
    return fail(check_id, 'polygon bbox size range', {'min_count': int(min_count)}, len(rows), {'layer': list(target)}, 'missing_key')

def check_polygon_bbox_aspect_ratio_between(schema: dict[str, Any], layer: list[int], lo: float, hi: float, min_count: int=1, check_id: str='polygon_bbox_aspect_ratio_between') -> CheckResult:
    """Check orientation-invariant polygon bbox aspect ratio max(w,h)/min(w,h) in [lo, hi]."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'polygon bbox aspect ratio', '[layer, datatype]', layer, 'layer', 'invalid_type')
    ratios: list[float] = []
    for p in _polygons(schema):
        if _as_layer(p.get('layer')) != target:
            continue
        b = _bbox_from_any_row(p)
        if b is None:
            continue
        w = abs(_bbox_w(b))
        h = abs(_bbox_h(b))
        if w <= 1e-12 or h <= 1e-12:
            continue
        ratios.append(max(float(w), float(h)) / min(float(w), float(h)))
    if len(ratios) < int(min_count):
        return fail(check_id, 'polygon bbox aspect ratio', {'range': [float(lo), float(hi)], 'min_count': int(min_count)}, len(ratios), {'layer': list(target)}, 'missing_key')
    bad = [r for r in ratios if not _between(float(r), float(lo), float(hi), inclusive=True)]
    if bad:
        return fail(check_id, 'polygon bbox aspect ratio', [float(lo), float(hi)], ratios, {'bad': bad, 'layer': list(target)}, 'mismatch')
    return ok(check_id, 'polygon bbox aspect ratio', [float(lo), float(hi)], ratios, {'layer': list(target)})

def check_polygon_fill_ratio_between(schema: dict[str, Any], layer: list[int], lo: float, hi: float, min_count: int=1, check_id: str='polygon_fill_ratio_between') -> CheckResult:
    """
    Check polygon fill ratio = area / bbox_area within [lo, hi].
    Useful for dark-field / hollow-mask / concavity proxy tasks.
    """
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'polygon fill ratio', '[layer, datatype]', layer, 'layer', 'invalid_type')
    ratios: list[float] = []
    for p in _polygons(schema):
        got = _as_layer(p.get('layer'))
        if got != target:
            continue
        b = p.get('bbox')
        a = p.get('area')
        if not (isinstance(b, list) and len(b) == 4 and isinstance(a, (int, float))):
            continue
        bbox_area = max(0.0, (float(b[2]) - float(b[0])) * (float(b[3]) - float(b[1])))
        if bbox_area <= 1e-12:
            continue
        ratios.append(float(a) / float(bbox_area))
    if len(ratios) < int(min_count):
        return fail(check_id, 'polygon fill ratio', {'min_count': int(min_count)}, len(ratios), {'layer': list(target)}, 'missing_key')
    bad = [r for r in ratios if not _between(float(r), float(lo), float(hi), inclusive=True)]
    if bad:
        return fail(check_id, 'polygon fill ratio', [float(lo), float(hi)], ratios, {'bad': bad, 'layer': list(target)})
    return ok(check_id, 'polygon fill ratio', [float(lo), float(hi)], ratios)

def check_polygon_layer_away_from_ports(schema: dict[str, Any], layer: list[int], port_names: list[str], margin: float=0.0, check_id: str='polygon_layer_away_from_ports') -> CheckResult:
    """
    Check polygons on target layer do not intersect expanded port windows.

    Uses polygon-point geometry, not bbox-overlap proxy.
    """
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'polygon layer away from ports', '[layer, datatype]', layer, 'layer', 'invalid_type')
    ports = []
    for n in port_names:
        p = _port(schema, n)
        if p is None:
            return fail(check_id, 'polygon layer away from ports', 'all ports exist', n, 'ports', 'missing_key')
        b = p.get('bbox')
        if not isinstance(b, list) or len(b) != 4:
            return fail(check_id, 'polygon layer away from ports', 'valid port bbox', b, 'ports', 'invalid_type')
        ports.append({'name': n, 'bbox': _bbox_expand([float(b[0]), float(b[1]), float(b[2]), float(b[3])], float(margin))})
    polys: list[dict[str, Any]] = []
    for p in _polygons(schema):
        got = _as_layer(p.get('layer'))
        if got != target:
            continue
        raw_points = p.get('points')
        if not isinstance(raw_points, list) or len(raw_points) < 3:
            return fail(check_id, 'polygon layer away from ports', 'polygon points available', raw_points, {'layer': list(target)}, 'missing_key', 'target layer polygon points missing')
        pts: list[tuple[float, float]] = []
        try:
            for pt in raw_points:
                if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                    pts.append((float(pt[0]), float(pt[1])))
        except Exception:
            return fail(check_id, 'polygon layer away from ports', 'numeric polygon points', raw_points, {'layer': list(target)}, 'invalid_type')
        if len(pts) < 3:
            return fail(check_id, 'polygon layer away from ports', '>=3 polygon points', len(pts), {'layer': list(target)}, 'missing_key', 'insufficient polygon points')
        polys.append({'points': pts, 'bbox': p.get('bbox')})
    if not polys:
        return fail(check_id, 'polygon layer away from ports', '>=1 polygon on target layer', 0, {'layer': list(target)}, 'missing_key')
    for poly in polys:
        for pj in ports:
            if _polygon_intersects_rect(poly['points'], pj['bbox'], eps=1e-09):
                return fail(check_id, 'polygon layer away from ports', 'no overlap with expanded port windows', {'polygon_bbox': poly.get('bbox'), 'port_name': pj['name'], 'port_window': pj['bbox']}, {'margin': float(margin), 'layer': list(target)}, 'mismatch')
    return ok(check_id, 'polygon layer away from ports', 'no overlap', {'layer': list(target), 'margin': float(margin)})

def check_two_rects_nonoverlap_gap_between(schema: dict[str, Any], layer: list[int], lo: float, hi: float, require_x_aligned: bool=True, align_tol: float=1.0, check_id: str='two_rects_nonoverlap_gap_between') -> CheckResult:
    """Check exactly two rectangles on layer are non-overlapping and x-gap is in (lo, hi)."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'two-rect gap', '[layer, datatype]', layer, 'layer', 'invalid_type')
    polys = _polygons_on_layer(schema, layer)
    if len(polys) != 2:
        return fail(check_id, 'exactly two layer polygons', 2, len(polys), {'layer': list(target)})
    rows: list[dict[str, Any]] = []
    for idx, poly in enumerate(polys):
        b = _bbox_from_any_row(poly)
        if b is None:
            return fail(check_id, 'polygon bbox valid', '[x0,y0,x1,y1]', poly.get('bbox'), {'index': idx}, 'invalid_type')
        area = _polygon_area_or_bbox_area(poly)
        if area is None:
            return fail(check_id, 'polygon area valid', 'area>0', poly.get('area'), {'index': idx}, 'missing_key')
        rows.append({'bbox': b, 'area': float(area), 'centroid': _bbox_center(b)})
    rows.sort(key=lambda r: float(r['centroid'][0]))
    left = rows[0]
    right = rows[1]
    left_bbox = left['bbox']
    right_bbox = right['bbox']
    gap_x = float(right_bbox[0]) - float(left_bbox[2])
    strictly_non_overlap = not _strict_bbox_overlap(left_bbox, right_bbox, tol=1e-09)
    gap_ok = _between(float(gap_x), float(lo), float(hi), inclusive=False)
    y_diff = abs(float(left['centroid'][1]) - float(right['centroid'][1]))
    aligned_ok = not bool(require_x_aligned) or float(y_diff) <= float(align_tol)
    if not (strictly_non_overlap and gap_ok and aligned_ok):
        return fail(check_id, 'two-rect non-overlap and x-gap in open interval', {'gap_open_interval': [float(lo), float(hi)], 'require_x_aligned': bool(require_x_aligned)}, {'gap_x': float(gap_x), 'strictly_non_overlap': bool(strictly_non_overlap), 'aligned_ok': bool(aligned_ok), 'y_diff': float(y_diff), 'left_bbox': left_bbox, 'right_bbox': right_bbox}, {'layer': list(target), 'align_tol': float(align_tol)})
    return ok(check_id, 'two-rect non-overlap and x-gap in open interval', {'gap_open_interval': [float(lo), float(hi)], 'require_x_aligned': bool(require_x_aligned)}, {'gap_x': float(gap_x), 'y_diff': float(y_diff)}, {'layer': list(target)})

def check_two_rects_left_right_area_ratio_min(schema: dict[str, Any], layer: list[int], min_ratio: float, check_id: str='two_rects_left_right_area_ratio_min') -> CheckResult:
    """Check for two layer rectangles: area(left)/area(right) >= min_ratio."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'left/right area ratio', '[layer, datatype]', layer, 'layer', 'invalid_type')
    polys = _polygons_on_layer(schema, layer)
    if len(polys) != 2:
        return fail(check_id, 'exactly two layer polygons', 2, len(polys), {'layer': list(target)})
    rows: list[dict[str, Any]] = []
    for idx, poly in enumerate(polys):
        b = _bbox_from_any_row(poly)
        area = _polygon_area_or_bbox_area(poly)
        if b is None:
            return fail(check_id, 'polygon bbox valid', '[x0,y0,x1,y1]', poly.get('bbox'), {'index': idx}, 'invalid_type')
        if area is None:
            return fail(check_id, 'polygon area valid', 'area>0', poly.get('area'), {'index': idx}, 'missing_key')
        rows.append({'bbox': b, 'area': float(area), 'cx': float(_bbox_center(b)[0])})
    rows.sort(key=lambda r: float(r['cx']))
    left_area = float(rows[0]['area'])
    right_area = float(rows[1]['area'])
    if right_area <= 1e-12:
        return fail(check_id, 'right area positive', 'area>0', right_area, {'layer': list(target)}, 'invalid_type')
    ratio = float(left_area) / float(right_area)
    if float(ratio) < float(min_ratio):
        return fail(check_id, 'left/right area ratio minimum', float(min_ratio), float(ratio), {'left_area': left_area, 'right_area': right_area, 'layer': list(target)}, 'mismatch')
    return ok(check_id, 'left/right area ratio minimum', float(min_ratio), float(ratio), {'left_area': left_area, 'right_area': right_area, 'layer': list(target)})

def check_polygon_conformal_offset_between_layers(schema: dict[str, Any], inner_layer: list[int], outer_layer: list[int], expected_offset: float, tol: float=0.001, check_id: str='polygon_conformal_offset_between_layers') -> CheckResult:
    """Check outer-layer polygon conformally surrounds inner-layer polygon with expected offset."""
    inner = _polygons_on_layer(schema, inner_layer)
    outer = _polygons_on_layer(schema, outer_layer)
    if not inner or not outer:
        return fail(check_id, 'conformal offset layers exist', {'inner_layer': inner_layer, 'outer_layer': outer_layer}, {'inner_count': len(inner), 'outer_count': len(outer)}, 'polygons.layer', 'missing_key')
    inner_best = max(inner, key=lambda p: float(p.get('area', 0.0) if isinstance(p.get('area'), (int, float)) else 0.0))
    outer_best = max(outer, key=lambda p: float(p.get('area', 0.0) if isinstance(p.get('area'), (int, float)) else 0.0))
    bi = _bbox_from_any_row(inner_best)
    bo = _bbox_from_any_row(outer_best)
    if bi is None or bo is None:
        return fail(check_id, 'bbox valid for inner/outer polygons', '[x0,y0,x1,y1]', {'inner_bbox': bi, 'outer_bbox': bo}, 'polygons.bbox', 'invalid_type')
    if not _bbox_contains(bo, bi, margin=0.0):
        return fail(check_id, 'outer contains inner', True, False, {'inner_bbox': bi, 'outer_bbox': bo}, 'mismatch')
    offsets = [float(bi[0]) - float(bo[0]), float(bo[2]) - float(bi[2]), float(bi[1]) - float(bo[1]), float(bo[3]) - float(bi[3])]
    bad = [off for off in offsets if abs(float(off) - float(expected_offset)) > float(tol)]
    x_sym = abs(float(offsets[0]) - float(offsets[1])) <= float(tol)
    y_sym = abs(float(offsets[2]) - float(offsets[3])) <= float(tol)
    x_mean = (float(offsets[0]) + float(offsets[1])) / 2.0
    y_mean = (float(offsets[2]) + float(offsets[3])) / 2.0
    axis_hit = x_sym and abs(float(x_mean) - float(expected_offset)) <= float(tol) or (y_sym and abs(float(y_mean) - float(expected_offset)) <= float(tol))
    if bad and (not axis_hit):
        return fail(check_id, 'conformal offset equals expected', float(expected_offset), {'offsets': offsets, 'bad': bad, 'x_sym': x_sym, 'y_sym': y_sym, 'x_mean': x_mean, 'y_mean': y_mean}, {'inner_bbox': bi, 'outer_bbox': bo, 'tol': float(tol)}, 'mismatch')
    return ok(check_id, 'conformal offset equals expected', float(expected_offset), {'offsets': offsets, 'x_sym': x_sym, 'y_sym': y_sym, 'x_mean': x_mean, 'y_mean': y_mean}, {'inner_bbox': bi, 'outer_bbox': bo, 'tol': float(tol)})

def check_via_bbox_matches_layer_overlap(schema: dict[str, Any], layer_a: list[int], layer_b: list[int], via_layer: list[int], tol: float=0.001, check_id: str='via_bbox_matches_layer_overlap') -> CheckResult:
    """Check via-layer bbox matches overlap bbox between two route layers."""
    polys_a = _polygons_on_layer(schema, layer_a)
    polys_b = _polygons_on_layer(schema, layer_b)
    polys_v = _polygons_on_layer(schema, via_layer)
    if not polys_a or not polys_b or (not polys_v):
        return fail(check_id, 'overlap/via polygons exist', {'layer_a': layer_a, 'layer_b': layer_b, 'via_layer': via_layer}, {'count_a': len(polys_a), 'count_b': len(polys_b), 'count_via': len(polys_v)}, 'polygons.layer', 'missing_key')

    def _best(polys: list[dict[str, Any]]) -> dict[str, Any]:
        return max(polys, key=lambda p: float(p.get('area', 0.0) if isinstance(p.get('area'), (int, float)) else 0.0))
    ba = _bbox_from_any_row(_best(polys_a))
    bb = _bbox_from_any_row(_best(polys_b))
    bv = _bbox_from_any_row(_best(polys_v))
    if ba is None or bb is None or bv is None:
        return fail(check_id, 'bbox valid for overlap/via', '[x0,y0,x1,y1]', {'a': ba, 'b': bb, 'via': bv}, 'polygons.bbox', 'invalid_type')
    ov = [max(float(ba[0]), float(bb[0])), max(float(ba[1]), float(bb[1])), min(float(ba[2]), float(bb[2])), min(float(ba[3]), float(bb[3]))]
    if ov[2] <= ov[0] or ov[3] <= ov[1]:
        return fail(check_id, 'route-layer overlap exists', 'positive-area overlap', ov, {'layer_a_bbox': ba, 'layer_b_bbox': bb}, 'mismatch')
    vcx, vcy = _bbox_center(bv)
    inside_overlap = float(ov[0]) - float(tol) <= float(vcx) <= float(ov[2]) + float(tol) and float(ov[1]) - float(tol) <= float(vcy) <= float(ov[3]) + float(tol)
    via_inside_or_touch = _bbox_contains([ov[0] - float(tol), ov[1] - float(tol), ov[2] + float(tol), ov[3] + float(tol)], bv, margin=0.0)
    if not (inside_overlap and via_inside_or_touch):
        return fail(check_id, 'via near overlap region', {'center_in_overlap': True, 'via_inside_overlap': True}, {'via_bbox': bv, 'overlap_bbox': ov, 'via_center': [vcx, vcy]}, {'tol': float(tol)}, 'mismatch')
    return ok(check_id, 'via near overlap region', {'center_in_overlap': True, 'via_inside_overlap': True}, {'via_bbox': bv, 'overlap_bbox': ov, 'via_center': [vcx, vcy]}, {'tol': float(tol)})

__all__ = CATEGORY_FUNCTIONS
