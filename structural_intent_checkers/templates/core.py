from __future__ import annotations

import inspect
import math
import re
from dataclasses import dataclass
from typing import Any, Callable, Iterable

@dataclass
class CheckResult:
    check_id: str
    desc: str
    passed: bool
    expected: Any = None
    observed: Any = None
    evidence: Any = None
    reason_type: str = 'mismatch'
    reason: str = ''

    def __getitem__(self, key: str) -> Any:
        if key == 'status':
            return 'PASS' if self.passed else 'FAIL'
        if hasattr(self, key):
            return getattr(self, key)
        raise KeyError(key)

    def get(self, key: str, default: Any=None) -> Any:
        try:
            return self[key]
        except KeyError:
            return default

    def to_failure(self) -> dict[str, Any]:
        return {'check_id': self.check_id, 'desc': self.desc, 'expected': self.expected, 'observed': self.observed, 'evidence': self.evidence, 'reason_type': self.reason_type, 'reason': self.reason}

    def to_warning(self) -> dict[str, Any]:
        return {'check_id': self.check_id, 'desc': self.desc, 'expected': self.expected, 'observed': self.observed, 'evidence': self.evidence, 'reason_type': self.reason_type, 'reason': self.reason}

def ok(check_id: str, desc: str, expected: Any=None, observed: Any=None, evidence: Any=None) -> CheckResult:
    return CheckResult(check_id, desc, True, expected, observed, evidence, 'none', '')

def fail(check_id: str, desc: str, expected: Any=None, observed: Any=None, evidence: Any=None, reason_type: str='mismatch', reason: str='') -> CheckResult:
    return CheckResult(check_id, desc, False, expected, observed, evidence, reason_type, reason)

def warn(check_id: str, desc: str, expected: Any=None, observed: Any=None, evidence: Any=None, reason_type: str='warning', reason: str='[WARNING] Non-blocking warning.') -> CheckResult:
    return CheckResult(check_id, desc, True, expected, observed, evidence, reason_type, reason)

def _coerce_check_result(item: Any, index: int) -> CheckResult:
    if isinstance(item, CheckResult):
        return item
    if isinstance(item, dict):
        check_id = str(item.get('check_id') or f'coerced_check_{index}')
        desc = str(item.get('desc') or 'coerced check result')
        passed: bool
        passed_raw = item.get('passed')
        if isinstance(passed_raw, bool):
            passed = passed_raw
        else:
            status = str(item.get('status', '')).strip().upper()
            if status in {'PASS', 'OK', 'SUCCESS', 'TRUE'}:
                passed = True
            elif status in {'WARN', 'WARNING'}:
                passed = True
            elif status in {'FAIL', 'ERROR', 'FALSE'}:
                passed = False
            else:
                passed = False
        expected = item.get('expected')
        observed = item.get('observed')
        evidence = item.get('evidence')
        default_reason_type = 'warning' if str(item.get('status', '')).strip().upper() in {'WARN', 'WARNING'} else 'none' if passed else 'mismatch'
        default_reason = '[WARNING] Non-blocking warning.' if default_reason_type == 'warning' else '' if passed else 'coerced from dict check result'
        reason_type = str(item.get('reason_type', default_reason_type))
        reason = str(item.get('reason', default_reason))
        return CheckResult(check_id=check_id, desc=desc, passed=passed, expected=expected, observed=observed, evidence=evidence, reason_type=reason_type, reason=reason)
    return CheckResult(check_id=f'invalid_result_{index}', desc='invalid check result type', passed=False, expected='CheckResult or dict', observed=type(item).__name__, evidence={'repr': repr(item)}, reason_type='invalid_type', reason='build_report received unsupported result item')

def build_report(results: Iterable[Any]) -> dict[str, Any]:
    rs = [_coerce_check_result(item, i) for i, item in enumerate(results, start=1)]
    failures = [r.to_failure() for r in rs if not r.passed]
    warnings = [r.to_warning() for r in rs if r.passed and str(r.reason_type or '').startswith('warning')]
    return {'status': 'PASS' if not failures else 'FAIL', 'checks_total': len(rs), 'checks_passed': sum((1 for r in rs if r.passed)), 'checks_failed': len(failures), 'failures': failures, 'warnings': warnings}

def _between(v: float, lo: float, hi: float, inclusive: bool=True) -> bool:
    x = float(v)
    if inclusive:
        return float(lo) <= x <= float(hi)
    return float(lo) < x < float(hi)

def _as_layer(x: Any) -> tuple[int, int] | None:
    if isinstance(x, (list, tuple)) and len(x) == 2:
        a, b = (x[0], x[1])
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return (int(a), int(b))
    return None

def _layer_pairs_from_any(x: Any) -> list[tuple[int, int]]:
    """Normalize layer payload to list[(layer, datatype)].

    Supports:
    - [l, d]
    - (l, d)
    - [[l, d], [l2, d2], ...]
    """
    one = _as_layer(x)
    if one is not None:
        return [one]
    if isinstance(x, (list, tuple)):
        out: list[tuple[int, int]] = []
        for item in x:
            pair = _as_layer(item)
            if pair is not None:
                out.append(pair)
        return out
    return []

def _pick_instances(schema: dict[str, Any], function_name: str | None=None) -> list[dict[str, Any]]:
    return _find_instances(schema, function_name=function_name) if function_name else _top_instances(schema)

def _cells(schema: dict[str, Any]) -> list[dict[str, Any]]:
    c = schema.get('cells', [])
    return c if isinstance(c, list) else []

def _top_instances(schema: dict[str, Any]) -> list[dict[str, Any]]:
    cs = _cells(schema)
    if not cs:
        return []
    return cs[0].get('instances', []) or []

def _ports(schema: dict[str, Any]) -> list[dict[str, Any]]:
    p = schema.get('ports', [])
    return p if isinstance(p, list) else []

def _paths(schema: dict[str, Any]) -> list[dict[str, Any]]:
    p = schema.get('paths', [])
    return p if isinstance(p, list) else []

def _routing_instance_opposite_span(inst: dict[str, Any], angle_tol: float=5.0) -> float | None:
    ports = inst.get('ports')
    if not isinstance(ports, list) or len(ports) < 2:
        return None
    best: float | None = None
    for i in range(len(ports)):
        pi = ports[i]
        ci = pi.get('center') if isinstance(pi, dict) else None
        oi = pi.get('orientation') if isinstance(pi, dict) else None
        if not (isinstance(ci, list) and len(ci) == 2 and isinstance(oi, (int, float))):
            continue
        for j in range(i + 1, len(ports)):
            pj = ports[j]
            cj = pj.get('center') if isinstance(pj, dict) else None
            oj = pj.get('orientation') if isinstance(pj, dict) else None
            if not (isinstance(cj, list) and len(cj) == 2 and isinstance(oj, (int, float))):
                continue
            if abs(_angle_delta_deg(float(oi), float(oj)) - 180.0) > float(angle_tol):
                continue
            dist = math.hypot(float(ci[0]) - float(cj[0]), float(ci[1]) - float(cj[1]))
            if best is None or dist > best:
                best = float(dist)
    return best

def _is_routing_like_instance(inst: dict[str, Any]) -> bool:
    b = inst.get('bbox')
    if not isinstance(b, list) or len(b) != 4:
        return False
    try:
        w = abs(float(b[2]) - float(b[0]))
        h = abs(float(b[3]) - float(b[1]))
    except Exception:
        return False
    if w <= 0.0 or h <= 0.0:
        return False
    aspect = max(w, h) / max(min(w, h), 1e-09)
    fn = str(inst.get('function_name', '') or '').lower()
    cell = str(inst.get('cell_name', '') or '').lower()
    has_two_ports = isinstance(inst.get('ports'), list) and len(inst.get('ports')) >= 2
    opposite_span = _routing_instance_opposite_span(inst)
    keyword_hit = any((token in fn or token in cell for token in ('route', 'extrude', 'path', 'waveguide', 'wire', 'bend', 'sbend', 'taper', 'straight')))
    if opposite_span is not None and aspect >= 3.0:
        return True
    if keyword_hit and has_two_ports and (aspect >= 3.0):
        return True
    if keyword_hit and aspect >= 12.0:
        return True
    return False

def _pathlike_polygon_count(schema: dict[str, Any]) -> int:
    count = 0
    for poly in _polygons(schema):
        b = poly.get('bbox') if isinstance(poly, dict) else None
        area = poly.get('area') if isinstance(poly, dict) else None
        if not (isinstance(b, list) and len(b) == 4 and isinstance(area, (int, float))):
            continue
        try:
            w = abs(float(b[2]) - float(b[0]))
            h = abs(float(b[3]) - float(b[1]))
            a = float(area)
        except Exception:
            continue
        if w <= 0.0 or h <= 0.0 or a <= 0.0:
            continue
        aspect = max(w, h) / max(min(w, h), 1e-09)
        bbox_area = w * h
        fill = a / bbox_area if bbox_area > 0.0 else 0.0
        if aspect >= 5.0 and fill >= 0.5:
            count += 1
    return count

def _routing_trace_fallback_summary(schema: dict[str, Any]) -> dict[str, Any]:
    explicit_paths = len(_paths(schema))
    routing_like_instances = sum((1 for inst in _top_instances(schema) if _is_routing_like_instance(inst)))
    pathlike_polygons = _pathlike_polygon_count(schema)
    fallback_total = max(routing_like_instances, pathlike_polygons)
    return {'explicit_paths': int(explicit_paths), 'routing_like_instances': int(routing_like_instances), 'pathlike_polygons': int(pathlike_polygons), 'fallback_total': int(fallback_total)}

def _polygons(schema: dict[str, Any]) -> list[dict[str, Any]]:
    p_flat = schema.get('flattened_polygons', [])
    if isinstance(p_flat, list) and p_flat:
        return p_flat
    p = schema.get('polygons', [])
    return p if isinstance(p, list) else []

def _components(schema: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    top = schema.get('top_component', {})
    if isinstance(top, dict) and str(top.get('component_name', '')).strip():
        rows.append(top)
    p = schema.get('components', [])
    if isinstance(p, list):
        rows.extend([x for x in p if isinstance(x, dict)])
    return rows

def _component_settings(component_row: dict[str, Any]) -> dict[str, Any]:
    settings = component_row.get('settings')
    if isinstance(settings, dict):
        return settings
    return {}

def _schema_width_candidates(schema: dict[str, Any]) -> list[float]:
    values: list[float] = []
    for p in _ports(schema):
        if not isinstance(p, dict):
            continue
        w = p.get('width')
        if isinstance(w, (int, float)) and float(w) > 0.0:
            values.append(float(w))
    for comp in _components(schema):
        if not isinstance(comp, dict):
            continue
        settings = _component_settings(comp)
        for key in ('width', 'cross_section.width', 'cross_section.sections[].width'):
            for v in _path_values(settings, key):
                if isinstance(v, (int, float)) and float(v) > 0.0:
                    values.append(float(v))
    uniq = sorted({round(float(v), 9) for v in values if float(v) > 0.0})
    return [float(v) for v in uniq]

_HASH_SUFFIX_RE = re.compile('_[0-9a-f]{8,}$', re.IGNORECASE)

_TRAILING_NUMERIC_SUFFIX_RE = re.compile('(?:[_\\-\\s]+\\d+)+$')

_ARRAY_PORT_SUFFIX_RE = re.compile('(.+?)_(\\d+)_(\\d+)$')

def _normalize_name_key(value: Any) -> str:
    s = str(value or '').strip().lower()
    if not s:
        return ''
    return re.sub('[^a-z0-9]+', '', s)

def _name_alias_keys(value: Any) -> set[str]:
    raw = str(value or '').strip().lower()
    if not raw:
        return set()
    variants: set[str] = {raw, _HASH_SUFFIX_RE.sub('', raw)}
    for v in list(variants):
        variants.add(_TRAILING_NUMERIC_SUFFIX_RE.sub('', v))
    keys: set[str] = set()
    for v in variants:
        k = _normalize_name_key(v)
        if k:
            keys.add(k)
    return keys

def _name_matches(target: Any, candidate: Any) -> bool:
    t_keys = _name_alias_keys(target)
    c_keys = _name_alias_keys(candidate)
    if not t_keys or not c_keys:
        return False
    if t_keys & c_keys:
        return True
    for tk in t_keys:
        for ck in c_keys:
            if len(tk) >= 4 and ck.startswith(tk):
                return True
    return False

def _schema_has_top_instances_container(schema: dict[str, Any]) -> bool:
    cells = schema.get('cells', [])
    if not isinstance(cells, list) or not cells:
        return False
    top = cells[0]
    if not isinstance(top, dict):
        return False
    return isinstance(top.get('instances', []), list)

def _schema_has_component_catalog(schema: dict[str, Any]) -> bool:
    top = schema.get('top_component', {})
    if isinstance(top, dict) and str(top.get('component_name', '')).strip():
        return True
    comps = schema.get('components', [])
    return isinstance(comps, list)

def _schema_insufficient_warning(check_id: str, desc: str, expected: Any, observed: Any, evidence: Any, message: str) -> CheckResult:
    return warn(check_id, desc, expected, observed, evidence, 'warning_schema_insufficient', message)

def _find_components(schema: dict[str, Any], component_name: str | None=None) -> list[dict[str, Any]]:
    comps = _components(schema)
    if component_name is None:
        return comps
    target = str(component_name or '').strip()
    if not target:
        return comps
    out: list[dict[str, Any]] = []
    for row in comps:
        if not isinstance(row, dict):
            continue
        name = str(row.get('component_name', '')).strip()
        if _name_matches(target, name):
            out.append(row)
    return out

def _find_instances(schema: dict[str, Any], function_name: str | None=None) -> list[dict[str, Any]]:
    insts = _top_instances(schema)
    if function_name is None:
        return insts
    target = str(function_name or '').strip()
    if not target:
        return insts
    matched: list[dict[str, Any]] = []
    for inst in insts:
        fn = str(inst.get('function_name', '')).strip()
        cell = str(inst.get('cell_name', '')).strip()
        if _name_matches(target, fn) or _name_matches(target, cell):
            matched.append(inst)
    return matched

def _instance_component_name_candidates(inst: dict[str, Any]) -> list[str]:
    out: list[str] = []
    fn = str(inst.get('function_name', '')).strip()
    cell = str(inst.get('cell_name', '')).strip()
    if fn:
        out.append(fn)
    if cell:
        out.append(cell)
        out.append(_HASH_SUFFIX_RE.sub('', cell))
    dedup: list[str] = []
    seen: set[str] = set()
    for x in out:
        k = _normalize_name_key(x)
        if not k or k in seen:
            continue
        seen.add(k)
        dedup.append(x)
    return dedup

def _int_or_none(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float) and float(value).is_integer():
        return int(value)
    if isinstance(value, str):
        text = str(value).strip()
        if not text:
            return None
        if re.fullmatch('[+-]?\\d+', text):
            try:
                return int(text)
            except Exception:
                return None
    return None

def _array_shape_from_settings(settings: dict[str, Any]) -> tuple[int, int] | None:
    rows = _int_or_none(settings.get('rows'))
    cols = _int_or_none(settings.get('columns'))
    if rows is None:
        rows = _int_or_none(settings.get('row'))
    if cols is None:
        cols = _int_or_none(settings.get('cols'))
    if cols is None:
        cols = _int_or_none(settings.get('column'))
    if rows is None or cols is None:
        return None
    if rows <= 0 or cols <= 0:
        return None
    return (int(rows), int(cols))

def _instance_array_shape(schema: dict[str, Any], inst: dict[str, Any]) -> tuple[int, int] | None:
    best: tuple[int, int] | None = None
    for cand in _instance_component_name_candidates(inst):
        for comp in _find_components(schema, cand):
            shape = _array_shape_from_settings(_component_settings(comp))
            if shape is None:
                continue
            if best is None or shape[0] * shape[1] > best[0] * best[1]:
                best = shape
    return best

def _virtual_instances_from_array_ports(inst: dict[str, Any], rows: int, cols: int) -> list[dict[str, Any]]:
    ports = inst.get('ports', [])
    if not isinstance(ports, list) or not ports:
        return []
    expected_total = int(rows) * int(cols)
    if len(ports) < expected_total:
        return []
    indexed: dict[tuple[int, int], dict[str, Any]] = {}
    for p in ports:
        if not isinstance(p, dict):
            continue
        name = str(p.get('name', '')).strip()
        m = _ARRAY_PORT_SUFFIX_RE.match(name)
        if m is None:
            continue
        r = _int_or_none(m.group(2))
        c = _int_or_none(m.group(3))
        if r is None or c is None:
            continue
        if r < 1 or c < 1 or r > int(rows) or (c > int(cols)):
            continue
        center = p.get('center')
        if not isinstance(center, (list, tuple)) or len(center) < 2:
            continue
        try:
            cx = float(center[0])
            cy = float(center[1])
        except Exception:
            continue
        bbox = p.get('bbox')
        if not (isinstance(bbox, list) and len(bbox) == 4):
            bbox = [cx, cy, cx, cy]
        indexed[int(r), int(c)] = {'cell_name': inst.get('cell_name'), 'function_name': inst.get('function_name'), 'bbox': [float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])], 'centroid': [cx, cy], 'virtual_from_array_port': True, 'virtual_index': [int(r), int(c)]}
    if len(indexed) != expected_total:
        return []
    out: list[dict[str, Any]] = []
    for r in range(1, int(rows) + 1):
        for c in range(1, int(cols) + 1):
            row = indexed.get((r, c))
            if row is None:
                return []
            out.append(row)
    return out

def _effective_instances(schema: dict[str, Any], function_name: str | None=None) -> list[dict[str, Any]]:
    insts = _find_instances(schema, function_name=function_name) if function_name else _find_instances(schema, None)
    if not insts:
        return []
    out: list[dict[str, Any]] = []
    for inst in insts:
        shape = _instance_array_shape(schema, inst)
        if shape is None or int(shape[0]) * int(shape[1]) <= 1:
            out.append(inst)
            continue
        virtual = _virtual_instances_from_array_ports(inst, rows=int(shape[0]), cols=int(shape[1]))
        if virtual:
            out.extend(virtual)
            continue
        out.append(inst)
    return out

def _effective_instance_count(schema: dict[str, Any], function_name: str | None=None) -> tuple[int, dict[str, Any]]:
    insts = _find_instances(schema, function_name=function_name) if function_name else _find_instances(schema, None)
    if not insts:
        return (0, {'top_matches': 0, 'array_expansions': []})
    total = 0
    expansions: list[dict[str, Any]] = []
    for inst in insts:
        shape = _instance_array_shape(schema, inst)
        if shape is None or int(shape[0]) * int(shape[1]) <= 1:
            total += 1
            continue
        size = int(shape[0]) * int(shape[1])
        total += size
        expansions.append({'function_name': str(inst.get('function_name', '')), 'cell_name': str(inst.get('cell_name', '')), 'rows': int(shape[0]), 'cols': int(shape[1]), 'expanded_count': int(size)})
    return (total, {'top_matches': len(insts), 'array_expansions': expansions})

def _instance_anchor_xy(inst: dict[str, Any]) -> tuple[float, float] | None:
    """Anchor position for placement-level checks.

    Prefer transform (dx,dy) because centroid shifts with varying geometry sizes.
    Fallback to bbox centroid when transform is unavailable.
    """
    tr = inst.get('transform')
    if isinstance(tr, dict):
        dx = tr.get('dx')
        dy = tr.get('dy')
        if isinstance(dx, (int, float)) and isinstance(dy, (int, float)):
            return (float(dx), float(dy))
    b = inst.get('bbox')
    if isinstance(b, list) and len(b) == 4:
        c = _bbox_center(b)
        return (float(c[0]), float(c[1]))
    return None

def _instance_family_prefix(function_name: str) -> str:
    s = str(function_name or '').strip()
    if not s:
        return ''
    m = re.match('^([A-Za-z_]+(?:_[A-Za-z_]+)*)', s)
    if m is None:
        return s
    return str(m.group(1))

def _instances_for_expected_count(schema: dict[str, Any], function_name: str | None, expected_count: int) -> tuple[list[dict[str, Any]], str]:
    """Resolve instance set for count-sensitive checks with bounded fallback."""
    all_insts = _effective_instances(schema, None)
    if function_name is None:
        return (all_insts, '__all__')
    selected = _effective_instances(schema, function_name)
    if len(selected) == int(expected_count):
        return (selected, str(function_name))
    fam = _instance_family_prefix(str(function_name))
    if fam:
        family_rows = [i for i in all_insts if _name_matches(fam, str(i.get('function_name', '')).strip()) or _name_matches(fam, str(i.get('cell_name', '')).strip())]
        if len(family_rows) == int(expected_count):
            return (family_rows, f'{fam}*')
    return (selected, str(function_name))

def _bbox_w(b: list[float]) -> float:
    return float(b[2]) - float(b[0])

def _bbox_h(b: list[float]) -> float:
    return float(b[3]) - float(b[1])

def _bbox_center(b: list[float]) -> tuple[float, float]:
    return ((float(b[0]) + float(b[2])) / 2.0, (float(b[1]) + float(b[3])) / 2.0)

def _bbox_contains(outer: list[float], inner: list[float], margin: float=0.0) -> bool:
    m = float(margin)
    return float(outer[0]) <= float(inner[0]) - m and float(outer[1]) <= float(inner[1]) - m and (float(outer[2]) >= float(inner[2]) + m) and (float(outer[3]) >= float(inner[3]) + m)

def _bbox_overlap(a: list[float], b: list[float], tol: float=0.001) -> bool:
    dx = min(float(a[2]), float(b[2])) - max(float(a[0]), float(b[0]))
    dy = min(float(a[3]), float(b[3])) - max(float(a[1]), float(b[1]))
    return dx >= -tol and dy >= -tol

def _bbox_dist(a: list[float], b: list[float]) -> float:
    dx = max(float(a[0]) - float(b[2]), float(b[0]) - float(a[2]), 0.0)
    dy = max(float(a[1]) - float(b[3]), float(b[1]) - float(a[3]), 0.0)
    return math.hypot(dx, dy)

def _axis_to_index(axis: str) -> int | None:
    s = str(axis).strip().lower()
    if s == 'x':
        return 0
    if s == 'y':
        return 1
    return None

def _port(schema: dict[str, Any], name: str) -> dict[str, Any] | None:
    for p in _ports(schema):
        if p.get('name') == name:
            return p
    return None

def _instance_port(inst: dict[str, Any], name: str) -> dict[str, Any] | None:
    rows = inst.get('ports')
    if not isinstance(rows, list):
        return None
    for p in rows:
        if not isinstance(p, dict):
            continue
        if str(p.get('name', '')) == str(name):
            return p
    return None

def _nested_get(data: Any, dotted_key: str) -> Any:
    vals = _path_values(data, dotted_key)
    if not vals:
        return None
    if len(vals) == 1:
        return vals[0]
    return vals

_PATH_TOKEN = re.compile('^([^\\[\\]]+)(?:\\[(\\d*)\\])?$')

def _path_values(data: Any, dotted_key: str) -> list[Any]:
    """Resolve dotted/list path on nested dict/list payload.

    Supported syntax:
    - a.b.c
    - a.list[0].x
    - a.list[].x
    """
    if not dotted_key:
        return []
    values: list[Any] = [data]
    for raw_token in dotted_key.split('.'):
        m = _PATH_TOKEN.match(raw_token.strip())
        if m is None:
            return []
        key = str(m.group(1))
        idx_token = m.group(2)
        next_values: list[Any] = []
        for cur in values:
            if not isinstance(cur, dict) or key not in cur:
                continue
            child = cur[key]
            if idx_token is None:
                next_values.append(child)
                continue
            if not isinstance(child, list):
                continue
            if idx_token == '':
                next_values.extend(child)
                continue
            try:
                idx = int(idx_token)
            except Exception:
                continue
            if 0 <= idx < len(child):
                next_values.append(child[idx])
        values = next_values
        if not values:
            break
    return values

def _flatten_seq(values: list[Any]) -> list[Any]:
    out: list[Any] = []
    for v in values:
        if isinstance(v, list):
            out.extend(_flatten_seq(v))
        else:
            out.append(v)
    return out

def _atomic_equal(a: Any, b: Any) -> bool:
    la = _as_layer(a)
    lb = _as_layer(b)
    if la is not None and lb is not None:
        return la == lb
    return a == b

def _contains_expected(value: Any, expected: Any) -> bool:
    if _atomic_equal(value, expected):
        return True
    if isinstance(value, list):
        return any((_contains_expected(v, expected) for v in value))
    if isinstance(value, tuple):
        return any((_contains_expected(v, expected) for v in value))
    return False

def _path_or_direct_values(settings: dict[str, Any], key: str) -> list[Any]:
    if '.' in key or '[' in key:
        return _path_values(settings, key)
    return [settings.get(key)]

def _layerset_to_serializable(values: set[tuple[int, int] | None]) -> list[list[int]]:
    out: list[list[int]] = []
    for pair in sorted([x for x in values if x is not None]):
        out.append([int(pair[0]), int(pair[1])])
    return out

def _polygon_notch_depth(poly: dict[str, Any]) -> tuple[float | None, dict[str, Any]]:
    b = poly.get('bbox')
    pts = poly.get('points')
    if not (isinstance(b, list) and len(b) == 4):
        return (None, {'reason': 'invalid_bbox', 'bbox': b})
    if not (isinstance(pts, list) and pts):
        return (None, {'reason': 'missing_points', 'points': pts})
    try:
        points = [(float(p[0]), float(p[1])) for p in pts if isinstance(p, (list, tuple)) and len(p) >= 2]
    except Exception:
        return (None, {'reason': 'invalid_points', 'points': pts})
    if len(points) < 4:
        return (None, {'reason': 'empty_points', 'points': pts})
    xmin, ymin, xmax, ymax = (float(b[0]), float(b[1]), float(b[2]), float(b[3]))
    eps = 1e-06

    def _merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
        if not intervals:
            return []
        xs = sorted(((float(min(a, c)), float(max(a, c))) for a, c in intervals))
        merged: list[list[float]] = [[xs[0][0], xs[0][1]]]
        for lo, hi in xs[1:]:
            if lo <= merged[-1][1] + eps:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        return [(row[0], row[1]) for row in merged]
    points_closed = list(points)
    if abs(points_closed[0][0] - points_closed[-1][0]) > eps or abs(points_closed[0][1] - points_closed[-1][1]) > eps:
        points_closed.append(points_closed[0])
    segments: list[dict[str, float | str]] = []
    non_axis_segments = 0
    for i in range(len(points_closed) - 1):
        x1, y1 = points_closed[i]
        x2, y2 = points_closed[i + 1]
        if abs(x1 - x2) <= eps and abs(y1 - y2) <= eps:
            continue
        if abs(y1 - y2) <= eps:
            segments.append({'ori': 'h', 'axis': float((y1 + y2) / 2.0), 'lo': float(min(x1, x2)), 'hi': float(max(x1, x2))})
        elif abs(x1 - x2) <= eps:
            segments.append({'ori': 'v', 'axis': float((x1 + x2) / 2.0), 'lo': float(min(y1, y2)), 'hi': float(max(y1, y2))})
        else:
            non_axis_segments += 1
    if not segments:
        return (None, {'reason': 'no_axis_segments', 'bbox': b, 'non_axis_segments': non_axis_segments})

    def _boundary_intervals(side: str) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for s in segments:
            ori = str(s['ori'])
            axis = float(s['axis'])
            lo = float(s['lo'])
            hi = float(s['hi'])
            if side == 'bottom' and ori == 'h' and (abs(axis - ymin) <= eps):
                out.append((lo, hi))
            elif side == 'top' and ori == 'h' and (abs(axis - ymax) <= eps):
                out.append((lo, hi))
            elif side == 'left' and ori == 'v' and (abs(axis - xmin) <= eps):
                out.append((lo, hi))
            elif side == 'right' and ori == 'v' and (abs(axis - xmax) <= eps):
                out.append((lo, hi))
        return _merge_intervals(out)

    def _interior_parallel_segments(side: str) -> list[dict[str, float]]:
        out: list[dict[str, float]] = []
        for s in segments:
            ori = str(s['ori'])
            axis = float(s['axis'])
            lo = float(s['lo'])
            hi = float(s['hi'])
            if side in {'bottom', 'top'}:
                if ori != 'h':
                    continue
                if abs(axis - ymin) <= eps or abs(axis - ymax) <= eps:
                    continue
                out.append({'axis': axis, 'lo': lo, 'hi': hi})
            else:
                if ori != 'v':
                    continue
                if abs(axis - xmin) <= eps or abs(axis - xmax) <= eps:
                    continue
                out.append({'axis': axis, 'lo': lo, 'hi': hi})
        return out
    side_candidates: list[dict[str, Any]] = []
    for side in ('bottom', 'top', 'left', 'right'):
        boundary = _boundary_intervals(side)
        if len(boundary) < 2:
            continue
        gaps: list[tuple[float, float]] = []
        for idx in range(len(boundary) - 1):
            g0 = float(boundary[idx][1])
            g1 = float(boundary[idx + 1][0])
            if g1 - g0 > eps:
                gaps.append((g0, g1))
        if not gaps:
            continue
        interior = _interior_parallel_segments(side)
        gap_depth_rows: list[dict[str, float]] = []
        for g0, g1 in gaps:
            depth_candidates: list[float] = []
            for seg in interior:
                overlap = min(g1, float(seg['hi'])) - max(g0, float(seg['lo']))
                if overlap <= eps:
                    continue
                axis = float(seg['axis'])
                if side == 'bottom':
                    d = axis - ymin
                elif side == 'top':
                    d = ymax - axis
                elif side == 'left':
                    d = axis - xmin
                else:
                    d = xmax - axis
                if d > eps:
                    depth_candidates.append(float(d))
            if depth_candidates:
                gap_depth_rows.append({'gap_lo': float(g0), 'gap_hi': float(g1), 'gap_span': float(g1 - g0), 'depth': float(min(depth_candidates))})
        if not gap_depth_rows:
            continue
        best_gap = max(gap_depth_rows, key=lambda row: (float(row['gap_span']), float(row['depth'])))
        side_candidates.append({'side': side, 'depth': float(best_gap['depth']), 'gap_span': float(best_gap['gap_span']), 'gap': [float(best_gap['gap_lo']), float(best_gap['gap_hi'])], 'boundary_intervals': [[float(a), float(c)] for a, c in boundary]})
    if not side_candidates:
        return (None, {'reason': 'no_notch_detected', 'bbox': b, 'non_axis_segments': non_axis_segments})
    best = max(side_candidates, key=lambda row: (float(row['gap_span']), float(row['depth'])))
    return (float(best['depth']), {'side': str(best['side']), 'depth': float(best['depth']), 'gap_span': float(best['gap_span']), 'gap': best['gap'], 'candidates': side_candidates, 'bbox': b, 'non_axis_segments': non_axis_segments})

def _cluster_1d(values: list[float], tol: float) -> list[float]:
    if not values:
        return []
    out: list[list[float]] = []
    for v in sorted((float(x) for x in values)):
        if not out:
            out.append([v])
            continue
        if abs(v - out[-1][-1]) <= float(tol):
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(g) / len(g) for g in out]

def _bbox_expand(b: list[float], margin: float) -> list[float]:
    m = float(margin)
    return [float(b[0]) - m, float(b[1]) - m, float(b[2]) + m, float(b[3]) + m]

def _strict_bbox_overlap(a: list[float], b: list[float], tol: float=1e-06) -> bool:
    dx = min(float(a[2]), float(b[2])) - max(float(a[0]), float(b[0]))
    dy = min(float(a[3]), float(b[3])) - max(float(a[1]), float(b[1]))
    return dx > float(tol) and dy > float(tol)

def _on_segment(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], eps: float=1e-09) -> bool:
    if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) > float(eps):
        return False
    return min(float(a[0]), float(c[0])) - float(eps) <= float(b[0]) <= max(float(a[0]), float(c[0])) + float(eps) and min(float(a[1]), float(c[1])) - float(eps) <= float(b[1]) <= max(float(a[1]), float(c[1])) + float(eps)

def _segments_intersect(p1: tuple[float, float], p2: tuple[float, float], q1: tuple[float, float], q2: tuple[float, float], eps: float=1e-09) -> bool:

    def _orient(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (float(b[0]) - float(a[0])) * (float(c[1]) - float(a[1])) - (float(b[1]) - float(a[1])) * (float(c[0]) - float(a[0]))
    o1 = _orient(p1, p2, q1)
    o2 = _orient(p1, p2, q2)
    o3 = _orient(q1, q2, p1)
    o4 = _orient(q1, q2, p2)
    if o1 * o2 < -float(eps) and o3 * o4 < -float(eps):
        return True
    if abs(o1) <= float(eps) and _on_segment(p1, q1, p2, eps=float(eps)):
        return True
    if abs(o2) <= float(eps) and _on_segment(p1, q2, p2, eps=float(eps)):
        return True
    if abs(o3) <= float(eps) and _on_segment(q1, p1, q2, eps=float(eps)):
        return True
    if abs(o4) <= float(eps) and _on_segment(q1, p2, q2, eps=float(eps)):
        return True
    return False

def _point_in_polygon(point: tuple[float, float], polygon: list[tuple[float, float]], eps: float=1e-09) -> bool:
    x, y = (float(point[0]), float(point[1]))
    n = len(polygon)
    if n < 3:
        return False
    inside = False
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        a = (float(x1), float(y1))
        b = (float(x2), float(y2))
        if _on_segment(a, (x, y), b, eps=float(eps)):
            return True
        y_cross = (y1 > y) != (y2 > y)
        if not y_cross:
            continue
        x_at_y = float(x1) + (float(y) - float(y1)) * (float(x2) - float(x1)) / (float(y2) - float(y1))
        if x < x_at_y:
            inside = not inside
    return inside

def _polygon_intersects_rect(points: list[tuple[float, float]], rect: list[float], eps: float=1e-09) -> bool:
    x0 = min(float(rect[0]), float(rect[2]))
    y0 = min(float(rect[1]), float(rect[3]))
    x1 = max(float(rect[0]), float(rect[2]))
    y1 = max(float(rect[1]), float(rect[3]))
    rect_norm = [x0, y0, x1, y1]

    def _point_in_rect(pt: tuple[float, float]) -> bool:
        return float(rect_norm[0]) - float(eps) <= float(pt[0]) <= float(rect_norm[2]) + float(eps) and float(rect_norm[1]) - float(eps) <= float(pt[1]) <= float(rect_norm[3]) + float(eps)
    for p in points:
        if _point_in_rect(p):
            return True
    rect_points = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for rp in rect_points:
        if _point_in_polygon(rp, points, eps=float(eps)):
            return True
    poly_edges = [(points[i], points[(i + 1) % len(points)]) for i in range(len(points))]
    rect_edges = [(rect_points[i], rect_points[(i + 1) % len(rect_points)]) for i in range(len(rect_points))]
    for a1, a2 in poly_edges:
        for b1, b2 in rect_edges:
            if _segments_intersect(a1, a2, b1, b2, eps=float(eps)):
                return True
    return False

def _angle_delta_deg(a: float, b: float) -> float:
    da = float(a) % 360.0
    db = float(b) % 360.0
    d = abs(da - db) % 360.0
    return min(d, 360.0 - d)

def _polygons_on_layer(schema: dict[str, Any], layer: list[int]) -> list[dict[str, Any]]:
    target = _as_layer(layer)
    if target is None:
        return []
    out: list[dict[str, Any]] = []
    for p in _polygons(schema):
        got = _as_layer(p.get('layer'))
        if got == target:
            out.append(p)
    return out

def _bbox_from_any_row(row: dict[str, Any]) -> list[float] | None:
    b = row.get('bbox')
    if isinstance(b, list) and len(b) == 4:
        try:
            return [float(b[0]), float(b[1]), float(b[2]), float(b[3])]
        except Exception:
            return None
    return None

def _polygon_area_or_bbox_area(poly: dict[str, Any]) -> float | None:
    area = poly.get('area')
    if isinstance(area, (int, float)) and float(area) > 0.0:
        return float(area)
    b = _bbox_from_any_row(poly)
    if b is None:
        return None
    bbox_area = max(0.0, _bbox_w(b) * _bbox_h(b))
    if bbox_area <= 0.0:
        return None
    return float(bbox_area)

def _ports_by_prefix(schema: dict[str, Any], prefix: str) -> list[dict[str, Any]]:
    px = str(prefix or '').strip().lower()
    out: list[dict[str, Any]] = []
    for p in _ports(schema):
        if not isinstance(p, dict):
            continue
        name = str(p.get('name', '')).strip().lower()
        if px and (not name.startswith(px)):
            continue
        c = p.get('center')
        if isinstance(c, list) and len(c) == 2 and all((isinstance(v, (int, float)) for v in c)):
            out.append(p)
    return out

TEMPLATE_FUNCTIONS = ['warn', 'check_layers_include', 'check_layers_exact', 'check_schema_has_geometry', 'check_top_instances_count_between', 'check_polygons_count_between', 'check_polygon_layer_exists', 'check_instance_layer_exists', 'check_instance_bbox_height_between', 'check_instance_bbox_width_between', 'check_polygon_area_between', 'check_polygon_bbox_area_ratio_between', 'check_polygon_notch_depth_between', 'check_ports_count_eq', 'check_ports_count_between', 'check_port_exists', 'check_port_orientation', 'check_ports_same_axis', 'check_instances_count_eq', 'check_instances_count_between', 'check_bbox_size_between', 'check_instance_area_between', 'check_instance_centroid_near', 'check_instance_bbox_inside', 'check_instance_aspect_ratio_between', 'check_non_overlap', 'check_touch_or_overlap_pairs', 'check_min_distance_between_groups', 'check_uniform_spacing_by_centroid', 'check_collinear_centroids', 'check_monotonic_area_by_x', 'check_component_exists', 'check_component_override_value', 'check_component_nested_override_value', 'check_component_cross_section_core_width_eq', 'check_component_cross_section_bbox_layers_distinct_count', 'check_component_cross_section_bbox_offsets_distinct', 'check_hierarchy_min_cells', 'check_child_cell_exists', 'check_paths_count_between', 'check_path_length_between', 'check_paths_inside_window', 'check_keepout_covers_functions_with_margin', 'check_port_orientation_delta', 'check_ports_count_at_axis_value', 'check_ports_uniform_pitch', 'check_ports_group_shift_by_sorted_axis', 'check_ports_width_eq', 'check_paths_layer_width_between', 'check_instances_chain_aligned_and_touching', 'check_instances_non_overlap_all', 'check_instances_unique_cell_names_count', 'check_instances_grid_levels', 'check_component_cross_section_core_layer_eq', 'check_component_nested_ratio_close', 'check_polygon_bbox_size_between', 'check_polygon_bbox_aspect_ratio_between', 'check_polygon_fill_ratio_between', 'check_polygon_layer_away_from_ports', 'check_two_rects_nonoverlap_gap_between', 'check_two_rects_left_right_area_ratio_min', 'check_paths_layer_exact', 'check_paths_total_length_between', 'check_paths_width_reaches', 'check_paths_has_taper_transition', 'check_ports_side_orientation', 'check_ports_prefix_pitch', 'check_ports_fanout_monotonic', 'check_instances_port_axis_aligned', 'check_instances_edge_spacing_uniform', 'check_instances_grid_pitch_exact', 'check_polygon_conformal_offset_between_layers', 'check_via_bbox_matches_layer_overlap', 'check_custom']

def template_catalog_text() -> str:
    return '\n'.join((f'- {n}' for n in TEMPLATE_FUNCTIONS))

def template_signatures_text() -> str:
    lines: list[str] = []
    for name in TEMPLATE_FUNCTIONS:
        fn = globals().get(name)
        if not callable(fn):
            continue
        try:
            sig = str(inspect.signature(fn))
        except Exception:
            sig = '(...)'
        desc = (inspect.getdoc(fn) or '').strip().splitlines()
        one_liner = desc[0].strip() if desc else ''
        if one_liner:
            lines.append(f'- {name}{sig}: {one_liner}')
        else:
            lines.append(f'- {name}{sig}')
    return '\n'.join(lines)

__all__ = [
    "CheckResult",
    "TEMPLATE_FUNCTIONS",
    "build_report",
    "fail",
    "ok",
    "template_catalog_text",
    "template_signatures_text",
    "warn",
]
