from __future__ import annotations

from typing import Any

from .core import CheckResult, _as_layer, _between, _find_instances, _layer_pairs_from_any, _layerset_to_serializable, _polygons, _top_instances, fail, ok

CATEGORY_TITLE = 'Schema & Layer Basics'
CATEGORY_FUNCTIONS = [
    'check_layers_include',
    'check_layers_exact',
    'check_schema_has_geometry',
    'check_top_instances_count_between',
    'check_polygons_count_between',
    'check_polygon_layer_exists',
    'check_instance_layer_exists',
]

def check_layers_include(schema: dict[str, Any], required: list[list[int]], check_id: str='layers_include') -> CheckResult:
    """Check required layers are present in schema.layers_used."""
    if not isinstance(required, (list, tuple)):
        return fail(check_id, 'required layers must exist', 'list[[layer, datatype]]', required, 'required', 'invalid_type')
    got = {_as_layer(x) for x in schema.get('layers_used', [])}
    req = {_as_layer(x) for x in required}
    missing = sorted([x for x in req if x is not None and x not in got])
    if missing:
        return fail(check_id, 'required layers must exist', _layerset_to_serializable(req), _layerset_to_serializable(got), 'layers_used', 'mismatch', f'missing={missing}')
    return ok(check_id, 'required layers must exist')

def check_layers_exact(schema: dict[str, Any], expected: list[list[int]], check_id: str='layers_exact') -> CheckResult:
    """Check schema.layers_used exactly matches expected layer set."""
    if not isinstance(expected, (list, tuple)):
        return fail(check_id, 'layer set must match exactly', 'list[[layer, datatype]]', expected, 'expected', 'invalid_type')
    got = {_as_layer(x) for x in schema.get('layers_used', [])}
    exp = {_as_layer(x) for x in expected}
    if got != exp:
        return fail(check_id, 'layer set must match exactly', _layerset_to_serializable(exp), _layerset_to_serializable(got), 'layers_used')
    return ok(check_id, 'layer set must match exactly')

def check_schema_has_geometry(schema: dict[str, Any], check_id: str='schema_has_geometry') -> CheckResult:
    """Check schema has at least one geometric carrier: instances or top-level polygons."""
    n_instances = len(_top_instances(schema))
    n_polygons = len(_polygons(schema))
    if n_instances == 0 and n_polygons == 0:
        return fail(check_id, 'schema has geometric evidence', 'instances>0 or polygons>0', {'instances': n_instances, 'polygons': n_polygons}, 'cells[0].instances / polygons', 'missing_key', 'both instances and polygons are empty')
    return ok(check_id, 'schema has geometric evidence', 'instances>0 or polygons>0', {'instances': n_instances, 'polygons': n_polygons})

def check_top_instances_count_between(schema: dict[str, Any], lo: int, hi: int, check_id: str='top_instances_count_between') -> CheckResult:
    """Check top-level instances count is within [lo, hi]."""
    n = len(_top_instances(schema))
    if not _between(n, lo, hi):
        return fail(check_id, 'top instances count in range', [lo, hi], n, 'cells[0].instances')
    return ok(check_id, 'top instances count in range', [lo, hi], n)

def check_polygons_count_between(schema: dict[str, Any], lo: int, hi: int, check_id: str='polygons_count_between') -> CheckResult:
    """Check top-level polygons count is within [lo, hi]."""
    n = len(_polygons(schema))
    if not _between(n, lo, hi):
        return fail(check_id, 'top polygons count in range', [lo, hi], n, 'polygons')
    return ok(check_id, 'top polygons count in range', [lo, hi], n)

def check_polygon_layer_exists(schema: dict[str, Any], layer: list[int], min_count: int=1, check_id: str='polygon_layer_exists') -> CheckResult:
    """Check at least min_count top-level polygons exist on the specified layer."""
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'polygon layer argument valid', '[layer, datatype]', layer, 'layer', 'invalid_type')
    polys = _polygons(schema)
    count = 0
    for p in polys:
        got = _as_layer(p.get('layer'))
        if got == target:
            count += 1
    if count < int(min_count):
        return fail(check_id, 'polygon layer exists', {'layer': list(target), 'min_count': int(min_count)}, count, 'polygons[].layer')
    return ok(check_id, 'polygon layer exists', {'layer': list(target), 'min_count': int(min_count)}, count)

def check_instance_layer_exists(schema: dict[str, Any], layer: list[int], min_count: int=1, function_name: str | None=None, check_id: str='instance_layer_exists') -> CheckResult:
    """Check at least min_count top instances include the specified layer.

    Compatible with instance.layer shapes:
    - [layer, datatype]
    - [[layer, datatype], ...]
    """
    target = _as_layer(layer)
    if target is None:
        return fail(check_id, 'instance layer argument valid', '[layer, datatype]', layer, 'layer', 'invalid_type')
    insts = _find_instances(schema, function_name=function_name) if function_name else _top_instances(schema)
    if not insts:
        return fail(check_id, 'instance layer exists', {'layer': list(target), 'min_count': int(min_count), 'function_name': function_name}, 0, 'cells[0].instances', 'missing_key', 'no instances found for layer check')
    count = 0
    observed_layers: list[list[list[int]]] = []
    for inst in insts:
        pairs = _layer_pairs_from_any(inst.get('layer'))
        observed_layers.append([[int(a), int(b)] for a, b in pairs])
        if target in pairs:
            count += 1
    if count < int(min_count):
        return fail(check_id, 'instance layer exists', {'layer': list(target), 'min_count': int(min_count), 'function_name': function_name}, {'match_count': count, 'total_instances': len(insts), 'layers': observed_layers}, 'cells[0].instances[].layer')
    return ok(check_id, 'instance layer exists', {'layer': list(target), 'min_count': int(min_count), 'function_name': function_name}, {'match_count': count, 'total_instances': len(insts)})

__all__ = CATEGORY_FUNCTIONS
