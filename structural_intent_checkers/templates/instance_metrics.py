from __future__ import annotations

from typing import Any

from .core import CheckResult, _bbox_contains, _bbox_h, _bbox_w, _between, _effective_instance_count, _find_instances, _pick_instances, _schema_has_top_instances_container, _schema_insufficient_warning, fail, ok

CATEGORY_TITLE = 'Instance Metrics'
CATEGORY_FUNCTIONS = [
    'check_instance_bbox_height_between',
    'check_instance_bbox_width_between',
    'check_instances_count_eq',
    'check_instances_count_between',
    'check_bbox_size_between',
    'check_instance_area_between',
    'check_instance_centroid_near',
    'check_instance_bbox_inside',
    'check_instance_aspect_ratio_between',
]

def check_instance_bbox_height_between(schema: dict[str, Any], lo: float, hi: float, index: int=0, function_name: str | None=None, check_id: str='instance_bbox_height_between') -> CheckResult:
    """Check selected top-instance bbox height is within [lo, hi]."""
    xs = _pick_instances(schema, function_name=function_name)
    if index >= len(xs):
        return fail(check_id, 'instance bbox height in range', {'range': [lo, hi], 'index': index, 'function_name': function_name}, None, 'cells[0].instances', 'missing_key')
    b = xs[index].get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, 'instance.bbox', 'invalid_type')
    h = _bbox_h(b)
    if not _between(h, lo, hi):
        return fail(check_id, 'instance bbox height in range', [lo, hi], h, b)
    return ok(check_id, 'instance bbox height in range', [lo, hi], h, b)

def check_instance_bbox_width_between(schema: dict[str, Any], lo: float, hi: float, index: int=0, function_name: str | None=None, check_id: str='instance_bbox_width_between') -> CheckResult:
    """Check selected top-instance bbox width is within [lo, hi]."""
    xs = _pick_instances(schema, function_name=function_name)
    if index >= len(xs):
        return fail(check_id, 'instance bbox width in range', {'range': [lo, hi], 'index': index, 'function_name': function_name}, None, 'cells[0].instances', 'missing_key')
    b = xs[index].get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, 'instance.bbox', 'invalid_type')
    w = _bbox_w(b)
    if not _between(w, lo, hi):
        return fail(check_id, 'instance bbox width in range', [lo, hi], w, b)
    return ok(check_id, 'instance bbox width in range', [lo, hi], w, b)

def check_instances_count_eq(schema: dict[str, Any], function_name: str, expected: int, check_id: str='instances_count_eq') -> CheckResult:
    """Check count of (possibly expanded) instances by function_name equals expected."""
    if not _schema_has_top_instances_container(schema):
        return _schema_insufficient_warning(check_id, 'instances count equals', expected, None, 'cells[0].instances', 'schema missing usable cells[0].instances list; downgraded to advisory')
    n, detail = _effective_instance_count(schema, function_name=function_name)
    if n != int(expected):
        return fail(check_id, 'instances count equals', expected, n, {'function': function_name, **detail})
    return ok(check_id, 'instances count equals', expected, n)

def check_instances_count_between(schema: dict[str, Any], function_name: str, lo: int, hi: int, check_id: str='instances_count_between') -> CheckResult:
    """Check count of (possibly expanded) instances by function_name is in range."""
    if not _schema_has_top_instances_container(schema):
        return _schema_insufficient_warning(check_id, 'instances count in range', [lo, hi], None, 'cells[0].instances', 'schema missing usable cells[0].instances list; downgraded to advisory')
    n, detail = _effective_instance_count(schema, function_name=function_name)
    if not _between(n, lo, hi):
        return fail(check_id, 'instances count in range', [lo, hi], n, {'function': function_name, **detail})
    return ok(check_id, 'instances count in range', [lo, hi], n)

def check_bbox_size_between(schema: dict[str, Any], function_name: str, width_range: list[float] | None, height_range: list[float] | None, index: int=0, check_id: str='bbox_size_between') -> CheckResult:
    """Check selected instance bbox width/height are in specified ranges."""
    xs = _find_instances(schema, function_name)
    if index >= len(xs):
        return fail(check_id, 'instance bbox size in range', {'function_name': function_name, 'index': index}, None, 'cells[0].instances', 'missing_key')
    b = xs[index].get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, 'instance.bbox', 'invalid_type')
    w, h = (_bbox_w(b), _bbox_h(b))
    if width_range and (not _between(w, width_range[0], width_range[1])):
        return fail(check_id, 'bbox width in range', width_range, w, b)
    if height_range and (not _between(h, height_range[0], height_range[1])):
        return fail(check_id, 'bbox height in range', height_range, h, b)
    return ok(check_id, 'instance bbox size in range', {'width_range': width_range, 'height_range': height_range}, {'width': w, 'height': h}, b)

def check_instance_area_between(schema: dict[str, Any], function_name: str, lo: float, hi: float, index: int=0, check_id: str='instance_area_between') -> CheckResult:
    """Check selected instance area is within [lo, hi]."""
    xs = _find_instances(schema, function_name)
    if index >= len(xs):
        return fail(check_id, 'instance area in range', [lo, hi], None, 'cells[0].instances', 'missing_key')
    a = xs[index].get('area')
    if a is None:
        return fail(check_id, 'instance area in range', [lo, hi], None, 'instance.area', 'missing_key')
    if not _between(float(a), lo, hi):
        return fail(check_id, 'instance area in range', [lo, hi], a, 'instance.area')
    return ok(check_id, 'instance area in range', [lo, hi], a)

def check_instance_centroid_near(schema: dict[str, Any], function_name: str, target: list[float], tol: float, index: int=0, check_id: str='instance_centroid_near') -> CheckResult:
    """Check selected instance centroid is near target point."""
    xs = _find_instances(schema, function_name)
    if index >= len(xs):
        return fail(check_id, 'instance centroid near target', target, None, 'cells[0].instances', 'missing_key')
    c = xs[index].get('centroid')
    if not isinstance(c, (list, tuple)) or len(c) != 2:
        return fail(check_id, 'instance centroid valid', '[x,y]', c, 'instance.centroid', 'invalid_type')
    if abs(float(c[0]) - float(target[0])) > tol or abs(float(c[1]) - float(target[1])) > tol:
        return fail(check_id, 'instance centroid near target', {'target': target, 'tol': tol}, c, 'instance.centroid')
    return ok(check_id, 'instance centroid near target', target, c)

def check_instance_bbox_inside(schema: dict[str, Any], function_name: str, window_bbox: list[float], margin: float=0.0, index: int=0, check_id: str='instance_bbox_inside') -> CheckResult:
    """Check selected instance bbox is inside window bbox with optional margin."""
    xs = _find_instances(schema, function_name)
    if index >= len(xs):
        return fail(check_id, 'instance bbox inside', window_bbox, None, 'cells[0].instances', 'missing_key')
    b = xs[index].get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, 'instance.bbox', 'invalid_type')
    if not _bbox_contains(window_bbox, b, margin=margin):
        return fail(check_id, 'instance bbox inside', {'window_bbox': window_bbox, 'margin': margin}, b, {'window_bbox': window_bbox, 'bbox': b})
    return ok(check_id, 'instance bbox inside', window_bbox, b)

def check_instance_aspect_ratio_between(schema: dict[str, Any], function_name: str, lo: float, hi: float, index: int=0, check_id: str='instance_aspect_ratio_between') -> CheckResult:
    """Check selected instance bbox aspect ratio is within range."""
    xs = _find_instances(schema, function_name)
    if index >= len(xs):
        return fail(check_id, 'instance aspect ratio in range', [lo, hi], None, 'cells[0].instances', 'missing_key')
    b = xs[index].get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, 'instance.bbox', 'invalid_type')
    h = _bbox_h(b)
    if abs(h) < 1e-09:
        return fail(check_id, 'instance aspect ratio in range', [lo, hi], None, b, 'runtime_error', 'bbox height is zero')
    ratio = _bbox_w(b) / h
    if not _between(ratio, lo, hi):
        return fail(check_id, 'instance aspect ratio in range', [lo, hi], ratio, b)
    return ok(check_id, 'instance aspect ratio in range', [lo, hi], ratio)

__all__ = CATEGORY_FUNCTIONS
