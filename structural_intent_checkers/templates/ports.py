from __future__ import annotations

import math
from typing import Any

from .core import CheckResult, _angle_delta_deg, _axis_to_index, _between, _port, _ports, _ports_by_prefix, fail, ok

CATEGORY_TITLE = 'Ports'
CATEGORY_FUNCTIONS = [
    'check_ports_count_eq',
    'check_ports_count_between',
    'check_port_exists',
    'check_port_orientation',
    'check_ports_same_axis',
    'check_port_orientation_delta',
    'check_ports_count_at_axis_value',
    'check_ports_uniform_pitch',
    'check_ports_group_shift_by_sorted_axis',
    'check_ports_width_eq',
    'check_ports_side_orientation',
    'check_ports_prefix_pitch',
    'check_ports_fanout_monotonic',
]

def check_ports_count_eq(schema: dict[str, Any], expected: int, check_id: str='ports_count_eq') -> CheckResult:
    """Check top-level ports count equals expected value."""
    n = len(_ports(schema))
    if n != int(expected):
        return fail(check_id, 'ports count equals', expected, n, 'ports')
    return ok(check_id, 'ports count equals', expected, n)

def check_ports_count_between(schema: dict[str, Any], lo: int, hi: int, check_id: str='ports_count_between') -> CheckResult:
    """Check top-level ports count is within [lo, hi]."""
    n = len(_ports(schema))
    if not _between(n, lo, hi):
        return fail(check_id, 'ports count in range', [lo, hi], n, 'ports')
    return ok(check_id, 'ports count in range', [lo, hi], n)

def check_port_exists(schema: dict[str, Any], name: str, check_id: str='port_exists') -> CheckResult:
    """Check a named top-level port exists."""
    p = _port(schema, name)
    if p is None:
        return fail(check_id, 'port exists', name, None, 'ports', 'missing_key', 'port not found')
    return ok(check_id, 'port exists', name, name)

def check_port_orientation(schema: dict[str, Any], name: str, expected: float, tol: float=0.001, check_id: str='port_orientation') -> CheckResult:
    """Check a named port orientation equals expected angle within tolerance."""
    p = _port(schema, name)
    if p is None:
        return fail(check_id, 'port orientation', expected, None, 'ports', 'missing_key', 'port not found')
    o = p.get('orientation')
    if o is None or not math.isclose(float(o), float(expected), abs_tol=tol, rel_tol=0.0):
        return fail(check_id, 'port orientation', expected, o, f'ports[name={name}].orientation')
    return ok(check_id, 'port orientation', expected, o)

def check_ports_same_axis(schema: dict[str, Any], names: list[str], axis: str='y', tol: float=0.001, check_id: str='ports_same_axis') -> CheckResult:
    """Check multiple ports share same x or y coordinate."""
    idx = _axis_to_index(axis)
    if idx is None:
        return fail(check_id, 'ports alignment axis', 'x or y', axis, 'axis', 'invalid_type')
    vals = []
    for n in names:
        p = _port(schema, n)
        if p is None:
            return fail(check_id, 'ports alignment', names, n, 'ports', 'missing_key', f'missing port={n}')
        c = p.get('center')
        if not isinstance(c, (list, tuple)) or len(c) != 2:
            return fail(check_id, 'ports alignment', 'center=[x,y]', c, f'ports[name={n}].center', 'invalid_type')
        vals.append(float(c[idx]))
    if any((abs(v - vals[0]) > tol for v in vals[1:])):
        return fail(check_id, 'ports alignment', f'same {axis}', vals, {'axis': axis, 'vals': vals})
    return ok(check_id, 'ports alignment', f'same {axis}', vals)

def check_port_orientation_delta(schema: dict[str, Any], name_a: str, name_b: str, expected_delta: float=180.0, tol: float=0.001, check_id: str='port_orientation_delta') -> CheckResult:
    """Check orientation difference between two ports."""
    pa = _port(schema, name_a)
    pb = _port(schema, name_b)
    if pa is None or pb is None:
        return fail(check_id, 'port orientation delta', {'name_a': name_a, 'name_b': name_b}, {'name_a_exists': pa is not None, 'name_b_exists': pb is not None}, 'ports', 'missing_key', 'one or both ports not found')
    oa = pa.get('orientation')
    ob = pb.get('orientation')
    if not isinstance(oa, (int, float)) or not isinstance(ob, (int, float)):
        return fail(check_id, 'port orientation delta', 'numeric orientations', {'oa': oa, 'ob': ob}, 'ports', 'invalid_type')
    observed = _angle_delta_deg(float(oa), float(ob))
    if not math.isclose(observed, float(expected_delta), abs_tol=float(tol), rel_tol=0.0):
        return fail(check_id, 'port orientation delta', float(expected_delta), observed, {'oa': oa, 'ob': ob})
    return ok(check_id, 'port orientation delta', float(expected_delta), observed)

def check_ports_count_at_axis_value(schema: dict[str, Any], axis: str, value: float, expected_count: int, tol: float=0.001, check_id: str='ports_count_at_axis_value') -> CheckResult:
    """Check number of ports whose center axis coordinate is near a target value."""
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'ports axis', 'x or y', axis, 'axis', 'invalid_type')
    hits = 0
    for p in _ports(schema):
        c = p.get('center')
        if not isinstance(c, list) or len(c) != 2:
            continue
        try:
            if abs(float(c[ax]) - float(value)) <= float(tol):
                hits += 1
        except Exception:
            continue
    if hits != int(expected_count):
        return fail(check_id, 'ports count near axis value', int(expected_count), hits, {'axis': axis, 'value': value, 'tol': tol})
    return ok(check_id, 'ports count near axis value', int(expected_count), hits)

def check_ports_uniform_pitch(schema: dict[str, Any], axis: str, expected_pitch: float, tol: float=0.001, names: list[str] | None=None, check_id: str='ports_uniform_pitch') -> CheckResult:
    """Check selected ports have uniform pitch along one axis."""
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'ports uniform pitch axis', 'x or y', axis, 'axis', 'invalid_type')
    selected = []
    name_set = {str(x) for x in names or []}
    for p in _ports(schema):
        if name_set and str(p.get('name', '')) not in name_set:
            continue
        c = p.get('center')
        if isinstance(c, list) and len(c) == 2 and all((isinstance(v, (int, float)) for v in c)):
            selected.append(float(c[ax]))
    if len(selected) < 2:
        return fail(check_id, 'ports uniform pitch', '>=2 ports', len(selected), {'axis': axis}, 'missing_key')
    xs = sorted(selected)
    diffs = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    if any((abs(float(d) - float(expected_pitch)) > float(tol) for d in diffs)):
        return fail(check_id, 'ports uniform pitch', float(expected_pitch), diffs, {'axis': axis, 'coords': xs, 'tol': tol})
    return ok(check_id, 'ports uniform pitch', float(expected_pitch), diffs)

def check_ports_group_shift_by_sorted_axis(schema: dict[str, Any], group_a_names: list[str], group_b_names: list[str], compare_axis: str, expected_shift: float, sort_axis: str='y', tol: float=0.001, check_id: str='ports_group_shift_by_sorted_axis') -> CheckResult:
    """Check two port groups have a fixed coordinate shift after sorting by a common axis."""
    ax_cmp = _axis_to_index(compare_axis)
    ax_sort = _axis_to_index(sort_axis)
    if ax_cmp is None:
        return fail(check_id, 'ports group shift compare axis', 'x or y', compare_axis, 'compare_axis', 'invalid_type')
    if ax_sort is None:
        return fail(check_id, 'ports group shift sort axis', 'x or y', sort_axis, 'sort_axis', 'invalid_type')
    a_rows: list[tuple[float, float]] = []
    b_rows: list[tuple[float, float]] = []
    for n in group_a_names:
        p = _port(schema, n)
        if p is None:
            return fail(check_id, 'ports group shift', 'all group A ports exist', n, 'ports', 'missing_key')
        c = p.get('center')
        if not isinstance(c, list) or len(c) != 2:
            return fail(check_id, 'ports group shift', 'valid center', c, 'ports', 'invalid_type')
        a_rows.append((float(c[ax_sort]), float(c[ax_cmp])))
    for n in group_b_names:
        p = _port(schema, n)
        if p is None:
            return fail(check_id, 'ports group shift', 'all group B ports exist', n, 'ports', 'missing_key')
        c = p.get('center')
        if not isinstance(c, list) or len(c) != 2:
            return fail(check_id, 'ports group shift', 'valid center', c, 'ports', 'invalid_type')
        b_rows.append((float(c[ax_sort]), float(c[ax_cmp])))
    if len(a_rows) != len(b_rows) or not a_rows:
        return fail(check_id, 'ports group shift', 'same non-zero group size', {'a': len(a_rows), 'b': len(b_rows)}, 'ports')
    a_rows.sort(key=lambda x: x[0])
    b_rows.sort(key=lambda x: x[0])
    shifts = [b_rows[i][1] - a_rows[i][1] for i in range(len(a_rows))]
    if any((abs(float(s) - float(expected_shift)) > float(tol) for s in shifts)):
        return fail(check_id, 'ports group shift', float(expected_shift), shifts, {'compare_axis': compare_axis, 'sort_axis': sort_axis, 'tol': tol})
    return ok(check_id, 'ports group shift', float(expected_shift), shifts)

def check_ports_width_eq(schema: dict[str, Any], names: list[str] | None, expected_width: float, tol: float=0.001, check_id: str='ports_width_eq') -> CheckResult:
    """Check selected top-level ports have width == expected_width within tolerance."""
    selected: list[dict[str, Any]] = []
    name_set = {str(x) for x in names or []}
    for p in _ports(schema):
        if not isinstance(p, dict):
            continue
        pname = str(p.get('name', ''))
        if name_set and pname not in name_set:
            continue
        selected.append(p)
    if not selected:
        return fail(check_id, 'ports width equals', float(expected_width), 0, {'names': list(name_set)}, 'missing_key')
    bad: list[dict[str, Any]] = []
    observed: list[dict[str, Any]] = []
    for p in selected:
        pname = str(p.get('name', ''))
        w = p.get('width')
        if not isinstance(w, (int, float)):
            return fail(check_id, 'port width valid', 'numeric', {'name': pname, 'width': w}, 'ports.width', 'invalid_type')
        wv = float(w)
        observed.append({'name': pname, 'width': wv})
        if abs(float(wv) - float(expected_width)) > float(tol):
            bad.append({'name': pname, 'width': wv})
    if bad:
        return fail(check_id, 'ports width equals', float(expected_width), observed, {'bad': bad, 'tol': float(tol)}, 'mismatch')
    return ok(check_id, 'ports width equals', float(expected_width), observed, {'tol': float(tol)})

def check_ports_side_orientation(schema: dict[str, Any], left_orientation: float=180.0, right_orientation: float=0.0, tol: float=5.0, min_left: int=1, min_right: int=1, check_id: str='ports_side_orientation') -> CheckResult:
    """Check left-side ports have left_orientation and right-side ports have right_orientation."""
    ports = _ports(schema)
    if len(ports) < int(min_left + min_right):
        return fail(check_id, 'ports side orientation', {'min_left': int(min_left), 'min_right': int(min_right)}, len(ports), 'ports', 'missing_key')
    centers: list[float] = []
    rows: list[dict[str, Any]] = []
    for p in ports:
        c = p.get('center')
        o = p.get('orientation')
        n = str(p.get('name', '')).strip()
        if not (isinstance(c, list) and len(c) == 2 and isinstance(o, (int, float))):
            return fail(check_id, 'port center/orientation valid', 'center=[x,y], orientation', {'name': n, 'center': c, 'orientation': o}, 'ports', 'invalid_type')
        cx = float(c[0])
        centers.append(cx)
        rows.append({'name': n, 'x': cx, 'orientation': float(o)})
    x_mid = (min(centers) + max(centers)) / 2.0
    left = [r for r in rows if float(r['x']) < float(x_mid)]
    right = [r for r in rows if float(r['x']) > float(x_mid)]
    if len(left) < int(min_left) or len(right) < int(min_right):
        return fail(check_id, 'left/right port partition', {'min_left': int(min_left), 'min_right': int(min_right)}, {'left': len(left), 'right': len(right), 'x_mid': x_mid}, {'ports': rows}, 'mismatch')
    left_bad = [r for r in left if abs(_angle_delta_deg(float(r['orientation']), float(left_orientation))) > float(tol)]
    right_bad = [r for r in right if abs(_angle_delta_deg(float(r['orientation']), float(right_orientation))) > float(tol)]
    if left_bad or right_bad:
        return fail(check_id, 'ports side orientation', {'left_orientation': float(left_orientation), 'right_orientation': float(right_orientation)}, {'left_bad': left_bad, 'right_bad': right_bad}, {'tol': float(tol), 'x_mid': x_mid}, 'mismatch')
    return ok(check_id, 'ports side orientation', {'left_orientation': float(left_orientation), 'right_orientation': float(right_orientation)}, {'left': len(left), 'right': len(right)}, {'tol': float(tol), 'x_mid': x_mid})

def check_ports_prefix_pitch(schema: dict[str, Any], prefix: str, axis: str, expected_pitch: float, tol: float=0.001, expected_count: int | None=None, check_id: str='ports_prefix_pitch') -> CheckResult:
    """Check ports matching prefix have uniform pitch along axis."""
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'ports prefix pitch axis', 'x or y', axis, 'axis', 'invalid_type')
    rows = _ports_by_prefix(schema, prefix)
    if expected_count is not None and len(rows) != int(expected_count):
        return fail(check_id, 'ports prefix count', int(expected_count), len(rows), {'prefix': str(prefix)}, 'mismatch')
    if len(rows) < 2:
        return fail(check_id, 'ports prefix pitch', '>=2 ports', len(rows), {'prefix': str(prefix)}, 'missing_key')
    coords = sorted((float(r.get('center', [0.0, 0.0])[ax]) for r in rows))
    diffs = [coords[i + 1] - coords[i] for i in range(len(coords) - 1)]
    bad = [d for d in diffs if abs(float(d) - float(expected_pitch)) > float(tol)]
    if bad:
        return fail(check_id, 'ports prefix pitch', float(expected_pitch), diffs, {'prefix': str(prefix), 'axis': axis, 'tol': float(tol), 'bad': bad})
    return ok(check_id, 'ports prefix pitch', float(expected_pitch), diffs, {'prefix': str(prefix), 'axis': axis, 'tol': float(tol)})

def check_ports_fanout_monotonic(schema: dict[str, Any], input_prefix: str, output_prefix: str, sort_axis: str='y', check_id: str='ports_fanout_monotonic') -> CheckResult:
    """Check fanout port ordering is monotonic (input/output groups preserve sorted order)."""
    ax = _axis_to_index(sort_axis)
    if ax is None:
        return fail(check_id, 'fanout monotonic sort axis', 'x or y', sort_axis, 'sort_axis', 'invalid_type')
    inputs = _ports_by_prefix(schema, input_prefix)
    outputs = _ports_by_prefix(schema, output_prefix)
    if len(inputs) < 2 or len(outputs) < 2:
        return fail(check_id, 'fanout groups available', '>=2 inputs and >=2 outputs', {'inputs': len(inputs), 'outputs': len(outputs)}, 'ports', 'missing_key')
    if len(inputs) != len(outputs):
        return fail(check_id, 'fanout groups same size', len(inputs), len(outputs), {'input_prefix': str(input_prefix), 'output_prefix': str(output_prefix)})
    in_sorted = sorted(inputs, key=lambda p: float(p.get('center', [0.0, 0.0])[ax]))
    out_sorted = sorted(outputs, key=lambda p: float(p.get('center', [0.0, 0.0])[ax]))
    in_vals = [float(p.get('center', [0.0, 0.0])[ax]) for p in in_sorted]
    out_vals = [float(p.get('center', [0.0, 0.0])[ax]) for p in out_sorted]
    in_diffs = [in_vals[i + 1] - in_vals[i] for i in range(len(in_vals) - 1)]
    out_diffs = [out_vals[i + 1] - out_vals[i] for i in range(len(out_vals) - 1)]
    if any((float(d) <= 0.0 for d in in_diffs)) or any((float(d) <= 0.0 for d in out_diffs)):
        return fail(check_id, 'fanout monotonic ordering', 'strictly increasing sorted coordinates', {'input_diffs': in_diffs, 'output_diffs': out_diffs}, {'sort_axis': sort_axis}, 'mismatch')
    return ok(check_id, 'fanout monotonic ordering', 'strictly increasing sorted coordinates', {'input_diffs': in_diffs, 'output_diffs': out_diffs}, {'sort_axis': sort_axis})

__all__ = CATEGORY_FUNCTIONS
