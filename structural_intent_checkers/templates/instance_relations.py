from __future__ import annotations

import math
from typing import Any

from .core import CheckResult, _axis_to_index, _bbox_center, _bbox_contains, _bbox_dist, _bbox_from_any_row, _bbox_overlap, _between, _cluster_1d, _effective_instances, _find_instances, _instance_anchor_xy, _instance_port, _instances_for_expected_count, _schema_has_top_instances_container, _schema_insufficient_warning, _strict_bbox_overlap, _top_instances, fail, ok, warn

CATEGORY_TITLE = 'Instance Relations'
CATEGORY_FUNCTIONS = [
    'check_non_overlap',
    'check_touch_or_overlap_pairs',
    'check_min_distance_between_groups',
    'check_uniform_spacing_by_centroid',
    'check_collinear_centroids',
    'check_monotonic_area_by_x',
    'check_keepout_covers_functions_with_margin',
    'check_instances_chain_aligned_and_touching',
    'check_instances_non_overlap_all',
    'check_instances_unique_cell_names_count',
    'check_instances_grid_levels',
    'check_instances_port_axis_aligned',
    'check_instances_edge_spacing_uniform',
    'check_instances_grid_pitch_exact',
]

def check_non_overlap(schema: dict[str, Any], fn_a: str, fn_b: str, check_id: str='non_overlap') -> CheckResult:
    """Check two instance groups have no strict interior overlap.

    Edge/corner touching is allowed.
    """
    as_ = _find_instances(schema, fn_a)
    bs_ = _find_instances(schema, fn_b)
    if not as_ or not bs_:
        return fail(check_id, 'groups are non-overlapping', {'a': fn_a, 'b': fn_b}, {'a': len(as_), 'b': len(bs_)}, 'cells[0].instances', 'missing_key')
    for a in as_:
        a_bbox = a.get('bbox')
        if not isinstance(a_bbox, list) or len(a_bbox) != 4:
            return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', a_bbox, {'group': 'a', 'function': fn_a}, 'invalid_type')
        for b in bs_:
            if a is b:
                continue
            b_bbox = b.get('bbox')
            if not isinstance(b_bbox, list) or len(b_bbox) != 4:
                return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b_bbox, {'group': 'b', 'function': fn_b}, 'invalid_type')
            if _strict_bbox_overlap(a_bbox, b_bbox, tol=1e-09):
                return fail(check_id, 'groups are non-overlapping', 'no strict interior overlap', 'interior_overlap', {'a_bbox': a_bbox, 'b_bbox': b_bbox})
    return ok(check_id, 'groups are non-overlapping')

def check_touch_or_overlap_pairs(schema: dict[str, Any], fn_a: str, fn_b: str, min_pairs: int=1, check_id: str='touch_or_overlap_pairs') -> CheckResult:
    """Check touching/overlapping pair count between two groups."""
    as_ = _find_instances(schema, fn_a)
    bs_ = _find_instances(schema, fn_b)
    if not as_ or not bs_:
        return fail(check_id, 'groups touch/overlap enough times', min_pairs, {'a': len(as_), 'b': len(bs_)}, 'cells[0].instances', 'missing_key')
    pairs = 0
    for ai, a in enumerate(as_):
        a_bbox = a.get('bbox')
        if not isinstance(a_bbox, list) or len(a_bbox) != 4:
            return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', a_bbox, {'group': 'a', 'index': ai}, 'invalid_type')
        for bi, b in enumerate(bs_):
            if a is b:
                continue
            b_bbox = b.get('bbox')
            if not isinstance(b_bbox, list) or len(b_bbox) != 4:
                return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b_bbox, {'group': 'b', 'index': bi}, 'invalid_type')
            if _bbox_overlap(a_bbox, b_bbox):
                pairs += 1
    if pairs < int(min_pairs):
        return fail(check_id, 'groups touch/overlap enough times', min_pairs, pairs, {'fn_a': fn_a, 'fn_b': fn_b})
    return ok(check_id, 'groups touch/overlap enough times', min_pairs, pairs)

def check_min_distance_between_groups(schema: dict[str, Any], fn_a: str, fn_b: str, lo: float, hi: float, check_id: str='min_distance_between_groups') -> CheckResult:
    """Check minimum bbox distance between two groups is in range."""
    as_ = _find_instances(schema, fn_a)
    bs_ = _find_instances(schema, fn_b)
    if not as_ or not bs_:
        return fail(check_id, 'min distance between groups in range', [lo, hi], None, 'cells[0].instances', 'missing_key')
    dists: list[float] = []
    for ai, a in enumerate(as_):
        a_bbox = a.get('bbox')
        if not isinstance(a_bbox, list) or len(a_bbox) != 4:
            return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', a_bbox, {'group': 'a', 'index': ai}, 'invalid_type')
        for bi, b in enumerate(bs_):
            if a is b:
                continue
            b_bbox = b.get('bbox')
            if not isinstance(b_bbox, list) or len(b_bbox) != 4:
                return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b_bbox, {'group': 'b', 'index': bi}, 'invalid_type')
            dists.append(_bbox_dist(a_bbox, b_bbox))
    if not dists:
        return fail(check_id, 'min distance between groups in range', [lo, hi], None, 'instances.bbox', 'missing_key')
    d = min(dists)
    if not _between(d, lo, hi):
        return fail(check_id, 'min distance between groups in range', [lo, hi], d)
    return ok(check_id, 'min distance between groups in range', [lo, hi], d)

def check_uniform_spacing_by_centroid(schema: dict[str, Any], function_name: str, axis: str='x', tol: float=0.001, check_id: str='uniform_spacing_by_centroid') -> CheckResult:
    """Check centroid spacing is uniform along selected axis."""
    if not _schema_has_top_instances_container(schema):
        return _schema_insufficient_warning(check_id, 'uniform centroid spacing', 'cells[0].instances exists', None, 'cells[0].instances', 'schema missing usable cells[0].instances list; downgraded to advisory')
    xs = _effective_instances(schema, function_name)
    if len(xs) < 3:
        return fail(check_id, 'uniform spacing needs >=3 instances', '>=3', len(xs), 'cells[0].instances', 'missing_key')
    idx = _axis_to_index(axis)
    if idx is None:
        return fail(check_id, 'uniform spacing axis', 'x or y', axis, 'axis', 'invalid_type')
    coords: list[float] = []
    for i in xs:
        anchor = _instance_anchor_xy(i)
        if anchor is None:
            continue
        coords.append(float(anchor[idx]))
    coords = sorted(coords)
    if len(coords) < 3:
        return fail(check_id, 'uniform spacing needs >=3 anchors', '>=3', len(coords), 'instances.anchor', 'missing_key')
    levels = _cluster_1d(coords, tol=float(tol))
    if len(levels) < 3:
        return fail(check_id, 'uniform spacing needs >=3 coordinate levels', '>=3', len(levels), {'axis': axis, 'coords': coords, 'levels': levels}, 'missing_key')
    gaps = [levels[i + 1] - levels[i] for i in range(len(levels) - 1)]
    if any((abs(g - gaps[0]) > tol for g in gaps[1:])):
        return fail(check_id, 'uniform centroid spacing', f'tol={tol}', gaps, {'axis': axis, 'coords': coords, 'levels': levels})
    return ok(check_id, 'uniform centroid spacing', f'tol={tol}', gaps)

def check_collinear_centroids(schema: dict[str, Any], function_name: str, axis: str='x', tol: float=0.001, check_id: str='collinear_centroids') -> CheckResult:
    """Check centroids are collinear along selected axis."""
    xs = _find_instances(schema, function_name)
    if len(xs) < 2:
        return fail(check_id, 'collinear centroids needs >=2 instances', '>=2', len(xs), 'cells[0].instances', 'missing_key')
    idx = _axis_to_index(axis)
    if idx is None:
        return fail(check_id, 'collinear axis', 'x or y', axis, 'axis', 'invalid_type')
    vals = [_bbox_center(i['bbox'])[idx] for i in xs]
    if any((abs(v - vals[0]) > tol for v in vals[1:])):
        return fail(check_id, 'collinear centroids', f'same {axis}', vals, {'axis': axis})
    return ok(check_id, 'collinear centroids', f'same {axis}', vals)

def check_monotonic_area_by_x(schema: dict[str, Any], function_name: str, decreasing: bool=True, check_id: str='monotonic_area_by_x') -> CheckResult:
    """Check areas are monotonic when ordered by centroid x."""
    xs = _find_instances(schema, function_name)
    if len(xs) < 2:
        return fail(check_id, 'monotonic area needs >=2 instances', '>=2', len(xs), 'cells[0].instances', 'missing_key')
    ordered = sorted(xs, key=lambda i: _bbox_center(i['bbox'])[0])
    areas = [i.get('area') for i in ordered]
    if any((a is None for a in areas)):
        return fail(check_id, 'monotonic area by x', 'all areas defined', areas, 'instances.area', 'missing_key')
    eps = 1e-12
    if decreasing:
        ok_flag = all((float(areas[i]) + eps >= float(areas[i + 1]) for i in range(len(areas) - 1)))
    else:
        ok_flag = all((float(areas[i]) <= float(areas[i + 1]) + eps for i in range(len(areas) - 1)))
    if not ok_flag:
        return fail(check_id, 'monotonic area by x', 'decreasing' if decreasing else 'increasing', areas)
    return ok(check_id, 'monotonic area by x', 'decreasing' if decreasing else 'increasing', areas)

def check_keepout_covers_functions_with_margin(schema: dict[str, Any], keepout_fn: str, target_fns: list[str], margin: float, keepout_index: int=0, check_id: str='keepout_covers_functions_with_margin') -> CheckResult:
    """Check keepout bbox covers union of target function bboxes with margin."""
    keepouts = _find_instances(schema, keepout_fn)
    if keepout_index >= len(keepouts):
        return fail(check_id, 'keepout exists', keepout_fn, None, 'cells[0].instances', 'missing_key')
    kb = keepouts[keepout_index].get('bbox')
    if not isinstance(kb, list) or len(kb) != 4:
        return fail(check_id, 'keepout bbox valid', '[x0,y0,x1,y1]', kb, 'keepout.bbox', 'invalid_type')
    boxes = []
    for fn in target_fns:
        boxes.extend([x.get('bbox') for x in _find_instances(schema, fn)])
    boxes = [b for b in boxes if isinstance(b, list) and len(b) == 4]
    if not boxes:
        return fail(check_id, 'target boxes exist', target_fns, None, 'cells[0].instances', 'missing_key')
    ub = [min((b[0] for b in boxes)), min((b[1] for b in boxes)), max((b[2] for b in boxes)), max((b[3] for b in boxes))]
    if not _bbox_contains(kb, ub, margin=margin):
        return fail(check_id, 'keepout covers targets with margin', margin, {'keepout_bbox': kb, 'target_union_bbox': ub}, {'keepout_bbox': kb, 'target_union_bbox': ub})
    return ok(check_id, 'keepout covers targets with margin', margin, {'keepout_bbox': kb, 'target_union_bbox': ub})

def check_instances_chain_aligned_and_touching(schema: dict[str, Any], function_name: str, expected_count: int, axis: str='x', orth_tol: float=0.001, gap_lo: float=-0.001, gap_hi: float | None=None, check_id: str='instances_chain_aligned_and_touching') -> CheckResult:
    """Check instances form an axis-ordered chain with controlled consecutive gap.

    Default behavior is relaxed: enforce non-overlap/touching (`gap_lo`) but allow
    any positive spacing unless `gap_hi` is explicitly provided.
    """
    insts, selected_by = _instances_for_expected_count(schema, function_name, int(expected_count))
    if len(insts) != int(expected_count):
        return fail(check_id, 'instance chain count', int(expected_count), len(insts), {'selected_by': selected_by, 'total_instances': len(_top_instances(schema))})
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'instance chain axis', 'x or y', axis, 'axis', 'invalid_type')
    ay = 1 - ax
    rows: list[dict[str, Any]] = []
    for ins in insts:
        b = ins.get('bbox')
        if not isinstance(b, list) or len(b) != 4:
            return fail(check_id, 'instance chain bbox validity', '[x0,y0,x1,y1]', b, 'instances.bbox', 'invalid_type')
        anchor = _instance_anchor_xy(ins)
        if anchor is None:
            return fail(check_id, 'instance chain anchor validity', '(x,y)', anchor, 'instances.transform|bbox', 'invalid_type')
        rows.append({'bbox': b, 'cx': float(anchor[ax]), 'cy': float(anchor[ay])})
    rows.sort(key=lambda r: r['cx'])
    orth_vals = [r['cy'] for r in rows]
    if max(orth_vals) - min(orth_vals) > float(orth_tol):
        return fail(check_id, 'instance chain orth-axis alignment', {'spread<=': float(orth_tol)}, {'spread': max(orth_vals) - min(orth_vals), 'values': orth_vals}, 'instances.centroid', 'mismatch')
    gaps: list[float] = []
    for i in range(len(rows) - 1):
        b0 = rows[i]['bbox']
        b1 = rows[i + 1]['bbox']
        if ax == 0:
            gap = float(b1[0]) - float(b0[2])
        else:
            gap = float(b1[1]) - float(b0[3])
        gaps.append(gap)
    gap_hi_eff = float(gap_hi) if gap_hi is not None else float('inf')
    bad = [g for g in gaps if not _between(float(g), float(gap_lo), float(gap_hi_eff), inclusive=True)]
    if bad:
        gap_range: list[float | str] = [float(gap_lo), float(gap_hi_eff) if math.isfinite(float(gap_hi_eff)) else 'inf']
        return fail(check_id, 'instance chain touching/abutment', {'gap_range': gap_range}, gaps, {'bad_gaps': bad, 'axis': axis, 'selected_by': selected_by}, 'mismatch')
    return ok(check_id, 'instance chain aligned and touching', {'count': int(expected_count), 'axis': axis}, {'gaps': gaps, 'selected_by': selected_by})

def check_instances_non_overlap_all(schema: dict[str, Any], function_name: str | None=None, tol: float=1e-06, check_id: str='instances_non_overlap_all') -> CheckResult:
    """Check all selected instances are pairwise non-overlapping (strict bbox interior)."""
    insts = _find_instances(schema, function_name) if function_name else _find_instances(schema, None)
    if not insts:
        return fail(check_id, 'instances non-overlap', '>=1 instance', 0, 'cells[0].instances', 'missing_key')
    boxes: list[list[float]] = []
    for idx, ins in enumerate(insts):
        b = ins.get('bbox')
        if not isinstance(b, list) or len(b) != 4:
            return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', b, {'index': idx}, 'invalid_type')
        boxes.append([float(b[0]), float(b[1]), float(b[2]), float(b[3])])
    if len(boxes) == 1:
        return ok(check_id, 'instances non-overlap', 'no strict interior overlap', 1)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if _strict_bbox_overlap(boxes[i], boxes[j], tol=float(tol)):
                return fail(check_id, 'instances non-overlap', 'no strict interior overlap', {'pair': [i, j], 'bbox_i': boxes[i], 'bbox_j': boxes[j]}, 'instances.bbox', 'mismatch')
    return ok(check_id, 'instances non-overlap', 'no strict interior overlap', len(boxes))

def check_instances_unique_cell_names_count(schema: dict[str, Any], function_name: str, expected_count: int, check_id: str='instances_unique_cell_names_count') -> CheckResult:
    """Check count of distinct instance cell_name for a given function."""
    if not _schema_has_top_instances_container(schema):
        return _schema_insufficient_warning(check_id, 'unique cell_name count', int(expected_count), None, 'cells[0].instances', 'schema missing usable cells[0].instances list; downgraded to advisory')
    insts = _effective_instances(schema, function_name)
    names = sorted({str(x.get('cell_name', '')).strip() for x in insts if str(x.get('cell_name', '')).strip()})
    if len(names) != int(expected_count):
        return fail(check_id, 'unique cell_name count', int(expected_count), len(names), {'names': names})
    return ok(check_id, 'unique cell_name count', int(expected_count), {'names': names})

def check_instances_grid_levels(schema: dict[str, Any], function_name: str | None, expected_rows: int, expected_cols: int, tol: float=0.001, check_id: str='instances_grid_levels') -> CheckResult:
    """Check selected instances form a row-major grid shape.

    This check enforces:
    - total instance count == expected_rows * expected_cols
    - instances can be partitioned into expected_rows contiguous Y-sorted rows
    - each row has expected_cols instances and monotonic X order

    It does NOT require columns to have identical absolute X coordinates across rows,
    which is important for parameter sweeps where cell size varies by row.
    """
    if not _schema_has_top_instances_container(schema):
        return _schema_insufficient_warning(check_id, 'grid row/column grouping', {'rows': int(expected_rows), 'cols': int(expected_cols)}, None, 'cells[0].instances', 'schema missing usable cells[0].instances list; downgraded to advisory')
    expected_total = int(expected_rows) * int(expected_cols)
    insts, selected_by = _instances_for_expected_count(schema, function_name, expected_total)
    rows: list[tuple[float, float]] = []
    for ins in insts:
        anchor = _instance_anchor_xy(ins)
        if anchor is None:
            continue
        rows.append((float(anchor[0]), float(anchor[1])))
    if len(rows) != expected_total:
        return fail(check_id, 'grid instance total count', expected_total, len(rows), {'selected_by': selected_by, 'total_instances': len(_top_instances(schema))}, 'mismatch')
    points = sorted(rows, key=lambda r: (float(r[1]), float(r[0])))
    grouped_rows: list[list[tuple[float, float]]] = []
    for i in range(int(expected_rows)):
        start = i * int(expected_cols)
        end = start + int(expected_cols)
        grouped_rows.append(points[start:end])
    if any((len(g) != int(expected_cols) for g in grouped_rows)):
        return fail(check_id, 'grid row partition', {'rows': int(expected_rows), 'cols': int(expected_cols)}, {'group_sizes': [len(g) for g in grouped_rows], 'selected_by': selected_by}, 'instances.anchor', 'mismatch')
    row_centers = [sum((float(y) for _, y in g)) / float(len(g)) for g in grouped_rows]
    row_spreads = [max((float(y) for _, y in g)) - min((float(y) for _, y in g)) for g in grouped_rows]
    row_gaps = [row_centers[i + 1] - row_centers[i] for i in range(len(row_centers) - 1)]
    if any((float(g) <= float(tol) for g in row_gaps)):
        return fail(check_id, 'grid row ordering', {'strictly_increasing_row_centers': True}, {'row_centers': row_centers, 'row_gaps': row_gaps, 'selected_by': selected_by}, 'instances.anchor', 'mismatch')
    if row_gaps:
        min_row_gap = min((float(g) for g in row_gaps))
        allowed_row_spread = max(float(tol), 0.4 * float(min_row_gap))
    else:
        allowed_row_spread = float(tol)
    bad_row_spreads = [s for s in row_spreads if float(s) > float(allowed_row_spread)]
    if bad_row_spreads:
        return fail(check_id, 'grid row separability', {'max_row_spread<=': float(allowed_row_spread)}, {'row_spreads': row_spreads, 'row_centers': row_centers, 'selected_by': selected_by}, 'instances.anchor', 'mismatch')
    row_xs: list[list[float]] = []
    for g in grouped_rows:
        xs = sorted((float(x) for x, _ in g))
        row_xs.append(xs)
    bad_rows = []
    for ridx, xs in enumerate(row_xs):
        if any((float(xs[i + 1] - xs[i]) <= float(tol) for i in range(len(xs) - 1))):
            bad_rows.append({'row_index': int(ridx), 'xs': xs})
    if bad_rows:
        return fail(check_id, 'grid row x-ordering', {'strictly_increasing_x_per_row': True}, {'bad_rows': bad_rows, 'selected_by': selected_by}, 'instances.anchor', 'mismatch')
    xs_levels = _cluster_1d([r[0] for r in rows], tol=float(tol))
    ys_levels = _cluster_1d([r[1] for r in rows], tol=float(tol))
    return ok(check_id, 'grid row/column grouping', {'rows': int(expected_rows), 'cols': int(expected_cols)}, {'rows': int(expected_rows), 'cols': int(expected_cols), 'row_centers': row_centers, 'row_spreads': row_spreads, 'row_xs': row_xs, 'x_levels': xs_levels, 'y_levels': ys_levels, 'selected_by': selected_by})

def check_instances_port_axis_aligned(schema: dict[str, Any], function_name: str | None, port_name: str, axis: str, tol: float=0.001, expected_count: int | None=None, check_id: str='instances_port_axis_aligned') -> CheckResult:
    """Check selected instances have a named port aligned on one axis (same x or same y)."""
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'instances port axis aligned', 'axis in {x,y}', axis, 'axis', 'invalid_type')
    insts = _effective_instances(schema, function_name) if function_name else _effective_instances(schema, None)
    if expected_count is not None and len(insts) != int(expected_count):
        return fail(check_id, 'instances selected count', int(expected_count), len(insts), {'function_name': function_name}, 'mismatch')
    if len(insts) < 2:
        return fail(check_id, 'instances port axis aligned', '>=2 instances', len(insts), {'function_name': function_name}, 'missing_key')
    coords: list[float] = []
    missing: list[str] = []
    for idx, inst in enumerate(insts):
        p = _instance_port(inst, port_name)
        if not isinstance(p, dict):
            missing.append(str(inst.get('cell_name') or inst.get('function_name') or f'inst_{idx}'))
            continue
        c = p.get('center')
        if not (isinstance(c, list) and len(c) == 2 and isinstance(c[0], (int, float)) and isinstance(c[1], (int, float))):
            missing.append(str(inst.get('cell_name') or inst.get('function_name') or f'inst_{idx}'))
            continue
        coords.append(float(c[ax]))
    if missing:
        return fail(check_id, 'instances have named port with valid center', {'port_name': str(port_name)}, {'missing_or_invalid': missing}, {'function_name': function_name}, 'missing_key')
    if len(coords) < 2:
        return fail(check_id, 'instances port axis aligned', '>=2 valid port coords', len(coords), {'port_name': str(port_name)}, 'missing_key')
    span = float(max(coords) - min(coords))
    if span > float(tol):
        return fail(check_id, 'instances port axis aligned', 0.0, {'span': span, 'coords': coords}, {'axis': str(axis), 'tol': float(tol), 'port_name': str(port_name)}, 'mismatch')
    return ok(check_id, 'instances port axis aligned', 0.0, {'span': span, 'coords': coords}, {'axis': str(axis), 'tol': float(tol), 'port_name': str(port_name)})

def check_instances_edge_spacing_uniform(schema: dict[str, Any], function_name: str | None, axis: str, expected_spacing: float, tol: float=0.001, expected_count: int | None=None, check_id: str='instances_edge_spacing_uniform') -> CheckResult:
    """Check uniform edge-to-edge spacing between consecutive instance bboxes along axis."""
    ax = _axis_to_index(axis)
    if ax is None:
        return fail(check_id, 'instances edge spacing', 'axis in {x,y}', axis, 'axis', 'invalid_type')
    insts = _effective_instances(schema, function_name) if function_name else _effective_instances(schema, None)
    if expected_count is not None and len(insts) != int(expected_count):
        return fail(check_id, 'instances selected count', int(expected_count), len(insts), {'function_name': function_name}, 'mismatch')
    if len(insts) < 2:
        return fail(check_id, 'instances edge spacing', '>=2 instances', len(insts), {'function_name': function_name}, 'missing_key')
    boxes: list[list[float]] = []
    for inst in insts:
        b = _bbox_from_any_row(inst)
        if b is None:
            return fail(check_id, 'instance bbox valid', '[x0,y0,x1,y1]', None, {'function_name': function_name}, 'missing_key')
        boxes.append(b)
    if ax == 0:
        boxes_sorted = sorted(boxes, key=lambda b: float(b[0]))
        spacings = [float(boxes_sorted[i + 1][0]) - float(boxes_sorted[i][2]) for i in range(len(boxes_sorted) - 1)]
    else:
        boxes_sorted = sorted(boxes, key=lambda b: float(b[1]))
        spacings = [float(boxes_sorted[i + 1][1]) - float(boxes_sorted[i][3]) for i in range(len(boxes_sorted) - 1)]
    bad = [s for s in spacings if abs(float(s) - float(expected_spacing)) > float(tol)]
    if bad:
        return fail(check_id, 'instances edge spacing uniform', float(expected_spacing), spacings, {'axis': str(axis), 'tol': float(tol), 'bad': bad}, 'mismatch')
    return ok(check_id, 'instances edge spacing uniform', float(expected_spacing), spacings, {'axis': str(axis), 'tol': float(tol)})

def check_instances_grid_pitch_exact(schema: dict[str, Any], function_name: str | None, expected_rows: int, expected_cols: int, pitch_x: float | None=None, pitch_y: float | None=None, tol: float=0.001, check_id: str='instances_grid_pitch_exact') -> CheckResult:
    """Check selected instances form expected rows/cols with stable row/col pitch (and optional targets)."""
    insts, selected_by = _instances_for_expected_count(schema, function_name, int(expected_rows) * int(expected_cols))
    if len(insts) != int(expected_rows) * int(expected_cols):
        return fail(check_id, 'grid total count', int(expected_rows) * int(expected_cols), len(insts), {'selected_by': selected_by}, 'mismatch')
    anchors: list[tuple[float, float]] = []
    for ins in insts:
        anchor = _instance_anchor_xy(ins)
        if anchor is None:
            return fail(check_id, 'instance anchor valid', '(x,y)', None, 'instances.transform|bbox', 'missing_key')
        anchors.append((float(anchor[0]), float(anchor[1])))
    xs = _cluster_1d([a[0] for a in anchors], tol=float(tol))
    ys = _cluster_1d([a[1] for a in anchors], tol=float(tol))
    if len(xs) != int(expected_cols) or len(ys) != int(expected_rows):
        return fail(check_id, 'grid x/y levels', {'rows': int(expected_rows), 'cols': int(expected_cols)}, {'x_levels': xs, 'y_levels': ys}, {'tol': float(tol), 'selected_by': selected_by}, 'mismatch')
    x_diffs = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    y_diffs = [ys[i + 1] - ys[i] for i in range(len(ys) - 1)]
    bad_x_uniform = [d for d in x_diffs if abs(float(d) - float(x_diffs[0])) > float(tol)] if x_diffs else []
    bad_y_uniform = [d for d in y_diffs if abs(float(d) - float(y_diffs[0])) > float(tol)] if y_diffs else []
    if bad_x_uniform or bad_y_uniform:
        return fail(check_id, 'grid uniform pitch per axis', {'uniform_x': True, 'uniform_y': True}, {'x_diffs': x_diffs, 'y_diffs': y_diffs}, {'tol': float(tol), 'selected_by': selected_by}, 'mismatch')
    bad_x = []
    bad_y = []
    if pitch_x is not None:
        bad_x = [d for d in x_diffs if abs(float(d) - float(pitch_x)) > float(tol)]
    if pitch_y is not None:
        bad_y = [d for d in y_diffs if abs(float(d) - float(pitch_y)) > float(tol)]
    expected_pitch_payload = {'pitch_x': None if pitch_x is None else float(pitch_x), 'pitch_y': None if pitch_y is None else float(pitch_y)}
    if bad_x or bad_y:
        return warn(check_id, 'grid target pitch reference', expected_pitch_payload, {'x_diffs': x_diffs, 'y_diffs': y_diffs, 'bad_x': bad_x, 'bad_y': bad_y}, {'tol': float(tol), 'selected_by': selected_by}, 'warning_grid_pitch_reference_mismatch', 'grid topology passes but target pitch reference mismatches extracted coordinates')
    return ok(check_id, 'grid exact pitch', expected_pitch_payload, {'x_diffs': x_diffs, 'y_diffs': y_diffs}, {'tol': float(tol), 'selected_by': selected_by})

__all__ = CATEGORY_FUNCTIONS
