from __future__ import annotations

from typing import Any

from .core import CheckResult, _as_layer, _bbox_contains, _bbox_from_any_row, _bbox_h, _bbox_w, _between, _component_settings, _find_components, _instance_component_name_candidates, _path_or_direct_values, _paths, _polygon_area_or_bbox_area, _polygons, _ports, _routing_trace_fallback_summary, _schema_insufficient_warning, _schema_width_candidates, _top_instances, fail, ok

CATEGORY_TITLE = 'Paths & Routing'
CATEGORY_FUNCTIONS = [
    'check_paths_count_between',
    'check_path_length_between',
    'check_paths_total_length_between',
    'check_paths_inside_window',
    'check_paths_layer_width_between',
    'check_paths_layer_exact',
    'check_paths_width_reaches',
    'check_paths_has_taper_transition',
]

def check_paths_count_between(schema: dict[str, Any], lo: int, hi: int, check_id: str='paths_count_between', allow_routing_fallback: bool=False) -> CheckResult:
    """Check explicit `schema.paths` count is within [lo, hi].

    Optional fallback is a proxy mode and is disabled by default.
    """
    n_paths = len(_paths(schema))
    if _between(n_paths, lo, hi):
        return ok(check_id, 'paths count in range', [lo, hi], n_paths)
    if n_paths == 0 and (not bool(allow_routing_fallback)):
        return fail(check_id, 'paths count in range', [lo, hi], n_paths, 'paths', 'missing_key', 'schema.paths is empty')
    if bool(allow_routing_fallback):
        summary = _routing_trace_fallback_summary(schema)
        n_fallback = int(summary.get('fallback_total', 0))
        observed = {'explicit_paths': int(n_paths), 'proxy_paths': int(n_fallback)}
        evidence = {'source': 'routing_fallback_proxy', **summary}
        if _between(n_fallback, lo, hi):
            return ok(check_id, 'paths count in range', [lo, hi], observed, evidence)
        return fail(check_id, 'paths count in range', [lo, hi], observed, evidence)
    return fail(check_id, 'paths count in range', [lo, hi], n_paths, 'paths')

def check_path_length_between(schema: dict[str, Any], path_id: str, lo: float, hi: float, check_id: str='path_length_between') -> CheckResult:
    """Check a specific path length is within [lo, hi]."""
    for p in _paths(schema):
        if p.get('id') != path_id:
            continue
        length = p.get('length')
        if length is None:
            return fail(check_id, 'path length in range', [lo, hi], None, f'paths[id={path_id}]', 'missing_key', 'path length missing')
        if not _between(float(length), lo, hi):
            return fail(check_id, 'path length in range', [lo, hi], length, f'paths[id={path_id}].length')
        return ok(check_id, 'path length in range', [lo, hi], length)
    return fail(check_id, 'path id exists', path_id, None, 'paths', 'missing_key', 'path id not found')

def check_paths_total_length_between(schema: dict[str, Any], lo: float, hi: float, layer: list[int] | None=None, width_hint: float | None=None, check_id: str='paths_total_length_between') -> CheckResult:
    """Check total centerline length for routes in [lo, hi], with geometry fallback when `schema.paths` is empty."""
    target = _as_layer(layer) if layer is not None else None
    explicit_lengths: list[float] = []
    explicit_path_rows: list[dict[str, Any]] = []
    for p in _paths(schema):
        if not isinstance(p, dict):
            continue
        if target is not None and _as_layer(p.get('layer')) != target:
            continue
        explicit_path_rows.append(p)
        lv = p.get('length')
        if isinstance(lv, (int, float)) and float(lv) > 0.0:
            explicit_lengths.append(float(lv))
    if explicit_lengths:
        if len(explicit_lengths) == 1 and len(_ports(schema)) > 2 and all((str(p.get('source', '')).strip() == 'instance_proxy' for p in explicit_path_rows)):
            total_explicit = float(sum(explicit_lengths))
            return _schema_insufficient_warning(check_id, 'paths total length in range', [float(lo), float(hi)], total_explicit, {'mode': 'explicit_paths_collapsed_proxy', 'path_lengths': explicit_lengths, 'layer': list(target) if target is not None else None, 'ports_count': len(_ports(schema))}, 'multi-port routing collapsed into a single proxy path; total length check downgraded to advisory')
        total_explicit = float(sum(explicit_lengths))
        if not _between(total_explicit, float(lo), float(hi), inclusive=True):
            return fail(check_id, 'paths total length in range', [float(lo), float(hi)], total_explicit, {'mode': 'explicit_paths', 'path_lengths': explicit_lengths, 'layer': list(target) if target is not None else None})
        return ok(check_id, 'paths total length in range', [float(lo), float(hi)], total_explicit, {'mode': 'explicit_paths', 'path_lengths': explicit_lengths, 'layer': list(target) if target is not None else None})
    polys = _polygons(schema)
    selected: list[dict[str, Any]] = []
    for p in polys:
        if target is not None and _as_layer(p.get('layer')) != target:
            continue
        selected.append(p)
    if not selected:
        return fail(check_id, 'paths total length evidence exists', 'explicit paths or layer polygons', 0, {'layer': list(target) if target is not None else None}, 'missing_key')
    area_sum = 0.0
    for p in selected:
        a = _polygon_area_or_bbox_area(p)
        if a is None:
            continue
        if float(a) > 0.0:
            area_sum += float(a)
    if area_sum <= 0.0:
        return fail(check_id, 'paths total length evidence exists', 'positive polygon area', area_sum, {'mode': 'polygon_area_fallback', 'layer': list(target) if target is not None else None}, 'missing_key')
    widths = _schema_width_candidates(schema)
    if isinstance(width_hint, (int, float)) and float(width_hint) > 0.0:
        widths = [float(width_hint)] + widths
    widths = [float(w) for w in widths if float(w) > 0.0]
    if not widths:
        return fail(check_id, 'paths total length width evidence', '>0 width hint from schema', widths, {'mode': 'polygon_area_fallback', 'area_sum': float(area_sum)}, 'missing_key')
    ws = sorted(widths)
    w_mid = float(ws[len(ws) // 2])
    estimated = float(area_sum) / float(w_mid)
    evidence = {'mode': 'polygon_area_over_width', 'area_sum': float(area_sum), 'width_used': float(w_mid), 'width_candidates': ws, 'layer': list(target) if target is not None else None}
    if not _between(estimated, float(lo), float(hi), inclusive=True):
        return fail(check_id, 'paths total length in range', [float(lo), float(hi)], float(estimated), evidence, 'mismatch')
    return ok(check_id, 'paths total length in range', [float(lo), float(hi)], float(estimated), evidence)

def check_paths_inside_window(schema: dict[str, Any], window_bbox: list[float], check_id: str='paths_inside_window') -> CheckResult:
    """Check all path bboxes are inside given window bbox."""
    paths = _paths(schema)
    if not paths:
        return fail(check_id, 'all paths inside window', '>=1 path', 0, 'paths', 'missing_key')
    for i, p in enumerate(paths):
        b = p.get('bbox')
        if not isinstance(b, list) or len(b) != 4:
            return fail(check_id, 'path bbox valid', '[x0,y0,x1,y1]', b, f'paths[{i}].bbox', 'invalid_type')
        if not _bbox_contains(window_bbox, b, margin=0.0):
            return fail(check_id, 'path inside window', window_bbox, b, f'paths[{i}].bbox')
    return ok(check_id, 'all paths inside window', window_bbox, len(paths))

def check_paths_layer_width_between(schema: dict[str, Any], layer: list[int], lo: float, hi: float, min_count: int=1, check_id: str='paths_layer_width_between') -> CheckResult:
    """Check path width range for paths on a specific layer, with polygon fallback when paths are absent."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'paths layer width range', '[layer, datatype]', layer, 'layer', 'invalid_type')
    widths: list[float] = []
    for p in _paths(schema):
        got = _as_layer(p.get('layer'))
        if got != target:
            continue
        w = p.get('width')
        if isinstance(w, (int, float)):
            widths.append(float(w))
    mode = 'explicit_paths'
    if not widths:
        for poly in _polygons(schema):
            if _as_layer(poly.get('layer')) != target:
                continue
            b = _bbox_from_any_row(poly)
            if b is None:
                continue
            w = abs(_bbox_w(b))
            h = abs(_bbox_h(b))
            if w <= 1e-12 or h <= 1e-12:
                continue
            widths.append(min(float(w), float(h)))
        if widths:
            mode = 'polygon_bbox_min_dim'
    if len(widths) < int(min_count):
        return fail(check_id, 'paths layer width range', {'min_count': int(min_count)}, len(widths), {'layer': list(target)}, 'missing_key')
    bad = [w for w in widths if not _between(w, lo, hi, inclusive=True)]
    if bad:
        return fail(check_id, 'paths layer width range', [float(lo), float(hi)], widths, {'bad': bad, 'layer': list(target), 'mode': mode})
    return ok(check_id, 'paths layer width range', [float(lo), float(hi)], widths, {'layer': list(target), 'mode': mode})

def check_paths_layer_exact(schema: dict[str, Any], expected_layer: list[int], min_count: int=1, check_id: str='paths_layer_exact') -> CheckResult:
    """Check all explicit paths are on expected layer (fallback to path-like polygons if no paths)."""
    exp = _as_layer(expected_layer)
    if exp is None:
        return fail(check_id, 'paths layer exact', '[layer, datatype]', expected_layer, 'expected_layer', 'invalid_type')
    paths = _paths(schema)
    observed_pairs: list[tuple[int, int]] = []
    if isinstance(paths, list) and paths:
        for p in paths:
            if not isinstance(p, dict):
                continue
            got = _as_layer(p.get('layer'))
            if got is not None:
                observed_pairs.append(got)
        if len(observed_pairs) < int(min_count):
            return fail(check_id, 'paths layer exact', {'layer': list(exp), 'min_count': int(min_count)}, len(observed_pairs), 'paths', 'missing_key')
        bad = [list(x) for x in observed_pairs if x != exp]
        if bad:
            return fail(check_id, 'paths layer exact', list(exp), {'observed_layers': [list(x) for x in observed_pairs], 'bad_layers': bad}, 'paths.layer')
        return ok(check_id, 'paths layer exact', list(exp), {'observed_layers': [list(x) for x in observed_pairs]})
    expected_layer_polys = [poly for poly in _polygons(schema) if _as_layer(poly.get('layer')) == exp]
    expected_pathlike = 0
    for poly in expected_layer_polys:
        b = _bbox_from_any_row(poly)
        if b is None:
            continue
        w = abs(_bbox_w(b))
        h = abs(_bbox_h(b))
        if max(w, h) / max(min(w, h), 1e-09) >= 5.0:
            expected_pathlike += 1
    if expected_layer_polys and expected_pathlike == 0:
        return _schema_insufficient_warning(check_id, 'paths layer exact', {'layer': list(exp), 'min_count': int(min_count)}, {'expected_layer_polygon_count': len(expected_layer_polys), 'expected_layer_pathlike_count': expected_pathlike}, {'fallback': 'expected_layer_non_pathlike_polygons'}, 'expected layer exists only as non-pathlike polygons; exact path-layer check downgraded to advisory')
    rows = []
    for poly in _polygons(schema):
        b = _bbox_from_any_row(poly)
        if b is None:
            continue
        w = abs(_bbox_w(b))
        h = abs(_bbox_h(b))
        aspect = max(w, h) / max(min(w, h), 1e-09)
        if aspect < 5.0:
            continue
        got = _as_layer(poly.get('layer'))
        if got is None:
            continue
        rows.append(got)
    if len(rows) < int(min_count):
        return _schema_insufficient_warning(check_id, 'paths layer exact', {'layer': list(exp), 'min_count': int(min_count)}, len(rows), {'fallback': 'pathlike_polygons'}, 'no explicit paths and insufficient path-like polygons; downgraded to advisory')
    bad = [list(x) for x in rows if x != exp]
    if bad:
        return fail(check_id, 'paths layer exact', list(exp), {'observed_layers': [list(x) for x in rows], 'bad_layers': bad}, {'fallback': 'pathlike_polygons'})
    return ok(check_id, 'paths layer exact', list(exp), {'observed_layers': [list(x) for x in rows], 'fallback': 'pathlike_polygons'})

def check_paths_width_reaches(schema: dict[str, Any], min_width: float, layer: list[int] | None=None, tol: float=0.001, min_count: int=1, check_id: str='paths_width_reaches') -> CheckResult:
    """Check at least min_count path widths reach min_width (optional layer filter)."""
    target = _as_layer(layer) if layer is not None else None
    widths: list[float] = []
    for p in _paths(schema):
        if not isinstance(p, dict):
            continue
        if target is not None and _as_layer(p.get('layer')) != target:
            continue
        w = p.get('width')
        if isinstance(w, (int, float)):
            widths.append(float(w))
    if not widths:
        return fail(check_id, 'path width evidence exists', '>=1 width', 0, {'layer': list(target) if target is not None else None}, 'missing_key')
    hits = [w for w in widths if float(w) + float(tol) >= float(min_width)]
    if len(hits) < int(min_count):
        return fail(check_id, 'paths width reaches minimum', {'min_width': float(min_width), 'min_count': int(min_count)}, {'hits': len(hits), 'widths': widths}, {'layer': list(target) if target is not None else None, 'tol': float(tol)})
    return ok(check_id, 'paths width reaches minimum', {'min_width': float(min_width), 'min_count': int(min_count)}, {'hits': len(hits), 'widths': widths}, {'layer': list(target) if target is not None else None, 'tol': float(tol)})

def check_paths_has_taper_transition(schema: dict[str, Any], narrow_width: float, wide_width: float, require_taper_keyword: bool=True, tol: float=0.001, check_id: str='paths_has_taper_transition') -> CheckResult:
    """Check route contains narrow+wide widths and explicit taper-like transition evidence."""
    widths: list[float] = []
    taper_like_count = 0
    for p in _paths(schema):
        if not isinstance(p, dict):
            continue
        w = p.get('width')
        if isinstance(w, (int, float)):
            widths.append(float(w))
        fn = str(p.get('function_name', '')).strip().lower()
        if 'taper' in fn:
            taper_like_count += 1
    for inst in _top_instances(schema):
        if not isinstance(inst, dict):
            continue
        fn = str(inst.get('function_name', '')).strip().lower()
        cell = str(inst.get('cell_name', '')).strip().lower()
        is_taper_like = 'taper' in fn or 'taper' in cell
        if is_taper_like:
            taper_like_count += 1
            for cand in _instance_component_name_candidates(inst):
                for comp in _find_components(schema, cand):
                    settings = _component_settings(comp)
                    for key in ('width1', 'width2', 'width', 'cross_section.width'):
                        for value in _path_or_direct_values(settings, key):
                            if isinstance(value, (int, float)) and float(value) > 0.0:
                                widths.append(float(value))
    if not widths:
        return fail(check_id, 'taper transition evidence', 'path widths available', 0, 'paths', 'missing_key')
    has_narrow = any((abs(float(w) - float(narrow_width)) <= float(tol) for w in widths))
    has_wide = any((float(w) + float(tol) >= float(wide_width) for w in widths))
    unique_widths = sorted({round(float(w), 6) for w in widths})
    width_span = max(widths) - min(widths) if widths else 0.0
    transition_like = bool(taper_like_count > 0) if bool(require_taper_keyword) else bool(taper_like_count > 0) or bool(len(unique_widths) >= 3) or bool(width_span >= float(wide_width) - float(narrow_width) - float(tol))
    if not (has_narrow and has_wide and transition_like):
        return fail(check_id, 'explicit taper transition', {'narrow_width': float(narrow_width), 'wide_width': float(wide_width)}, {'has_narrow': bool(has_narrow), 'has_wide': bool(has_wide), 'transition_like': bool(transition_like), 'widths': widths, 'taper_like_count': int(taper_like_count), 'require_taper_keyword': bool(require_taper_keyword)}, {'tol': float(tol)})
    return ok(check_id, 'explicit taper transition', {'narrow_width': float(narrow_width), 'wide_width': float(wide_width)}, {'widths': widths, 'taper_like_count': int(taper_like_count)}, {'tol': float(tol), 'require_taper_keyword': bool(require_taper_keyword)})

__all__ = CATEGORY_FUNCTIONS
