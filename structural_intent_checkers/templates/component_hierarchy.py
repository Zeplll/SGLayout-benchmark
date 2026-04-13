from __future__ import annotations

import math
from typing import Any

from .core import CheckResult, _as_layer, _cells, _component_settings, _contains_expected, _find_components, _flatten_seq, _layer_pairs_from_any, _name_matches, _path_or_direct_values, _path_values, _schema_has_component_catalog, _schema_insufficient_warning, fail, ok

CATEGORY_TITLE = 'Component & Hierarchy'
CATEGORY_FUNCTIONS = [
    'check_component_exists',
    'check_component_override_value',
    'check_component_nested_override_value',
    'check_component_cross_section_core_width_eq',
    'check_component_cross_section_bbox_layers_distinct_count',
    'check_component_cross_section_bbox_offsets_distinct',
    'check_component_cross_section_core_layer_eq',
    'check_component_nested_ratio_close',
    'check_hierarchy_min_cells',
    'check_child_cell_exists',
]

def check_component_exists(schema: dict[str, Any], component_name: str, min_count: int=1, check_id: str='component_exists') -> CheckResult:
    """Check component_name appears in schema.components."""
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'component exists', {'component_name': component_name, 'min_count': min_count}, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    n = len(_find_components(schema, component_name))
    if n < int(min_count):
        return fail(check_id, 'component exists', {'component_name': component_name, 'min_count': min_count}, n, 'components')
    return ok(check_id, 'component exists', min_count, n)

def check_component_override_value(schema: dict[str, Any], component_name: str, key: str, expected_value: Any, check_id: str='component_override_value') -> CheckResult:
    """Check component settings key equals expected value."""
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'component override value', expected_value, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'component override value', expected_value, None, 'components', 'missing_key', 'component not found')
    vals: list[Any] = []
    for c in comps:
        settings = _component_settings(c)
        vals.extend(_path_or_direct_values(settings, key))
    if not any((_contains_expected(v, expected_value) for v in vals)):
        return fail(check_id, 'component override value', expected_value, vals, f'components[{component_name}].settings.{key}')
    return ok(check_id, 'component override value', expected_value, expected_value)

def check_component_nested_override_value(schema: dict[str, Any], component_name: str, dotted_key: str, expected_value: Any, check_id: str='component_nested_override_value') -> CheckResult:
    """Check nested component settings value via dotted key."""
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'component nested override value', expected_value, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'component nested override value', expected_value, None, 'components', 'missing_key', 'component not found')
    vals: list[Any] = []
    for c in comps:
        vals.extend(_path_values(_component_settings(c), dotted_key))
    if not any((_contains_expected(v, expected_value) for v in vals)):
        return fail(check_id, 'component nested override value', expected_value, vals, f'components[{component_name}].settings.{dotted_key}')
    return ok(check_id, 'component nested override value', expected_value, expected_value)

def check_component_cross_section_core_width_eq(schema: dict[str, Any], component_name: str, expected_width: float, tol: float=1e-06, check_id: str='component_cross_section_core_width_eq') -> CheckResult:
    """Check component core width equals expected value from component settings.

    Resolution order:
    1) settings.cross_section.sections[0].width
    2) settings.cross_section.width
    3) settings.width
    4) settings.xs_width
    5) settings.width1 / settings.width2 (for taper-like components)
    """
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'component core width equals', expected_width, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'component core width equals', expected_width, None, 'components', 'missing_key', 'component not found')
    observed: list[float] = []
    for c in comps:
        s = _component_settings(c)
        candidates: list[Any] = []
        candidates.extend(_flatten_seq(_path_values(s, 'cross_section.sections[0].width')))
        candidates.extend(_flatten_seq(_path_values(s, 'cross_section.width')))
        candidates.extend(_flatten_seq(_path_values(s, 'width')))
        candidates.extend(_flatten_seq(_path_values(s, 'xs_width')))
        candidates.extend(_flatten_seq(_path_values(s, 'width1')))
        candidates.extend(_flatten_seq(_path_values(s, 'width2')))
        for v in candidates:
            if isinstance(v, (int, float)):
                observed.append(float(v))
    if not observed:
        return fail(check_id, 'component core width equals', expected_width, [], {'paths_checked': ['cross_section.sections[0].width', 'cross_section.width', 'width', 'xs_width', 'width1', 'width2']}, 'missing_key', 'core width not found in supported settings paths')
    if not any((math.isclose(v, float(expected_width), rel_tol=0.0, abs_tol=float(tol)) for v in observed)):
        return fail(check_id, 'component core width equals', expected_width, observed, {'paths_checked': ['cross_section.sections[0].width', 'cross_section.width', 'width', 'xs_width', 'width1', 'width2']})
    return ok(check_id, 'component core width equals', expected_width, observed)

def check_component_cross_section_bbox_layers_distinct_count(schema: dict[str, Any], component_name: str, expected_count: int, check_id: str='component_cross_section_bbox_layers_distinct_count') -> CheckResult:
    """Check cross_section bbox_layers has exactly expected distinct layer pairs."""
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'bbox cladding layer count', expected_count, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'bbox cladding layer count', expected_count, None, 'components', 'missing_key', 'component not found')
    layer_pairs: list[tuple[int, int]] = []
    for c in comps:
        s = _component_settings(c)
        for payload in _path_values(s, 'cross_section.bbox_layers'):
            layer_pairs.extend(_layer_pairs_from_any(payload))
        for payload in _path_values(s, 'bbox_layers'):
            layer_pairs.extend(_layer_pairs_from_any(payload))
        for payload in _path_values(s, 'xs_bbox_layers'):
            layer_pairs.extend(_layer_pairs_from_any(payload))
    distinct = sorted(set(layer_pairs))
    if len(distinct) != int(expected_count):
        return fail(check_id, 'bbox cladding layer count', int(expected_count), len(distinct), {'distinct_layers': distinct}, 'mismatch', 'incorrect distinct bbox layer count')
    return ok(check_id, 'bbox cladding layer count', int(expected_count), {'distinct_layers': distinct})

def check_component_cross_section_bbox_offsets_distinct(schema: dict[str, Any], component_name: str, expected_count: int=2, check_id: str='component_cross_section_bbox_offsets_distinct') -> CheckResult:
    """Check cross_section bbox_offsets has expected distinct numeric offsets.

    Note: the same logical component may appear in multiple rows (for example
    top_component + components), so raw offsets can contain duplicates. This
    check is based on distinct values.
    """
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'bbox cladding offset distinctness', expected_count, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'bbox cladding offset distinctness', expected_count, None, 'components', 'missing_key', 'component not found')
    offsets: list[float] = []
    for c in comps:
        s = _component_settings(c)
        for payload in _path_values(s, 'cross_section.bbox_offsets'):
            if isinstance(payload, list):
                for v in payload:
                    if isinstance(v, (int, float)):
                        offsets.append(float(v))
            elif isinstance(payload, (int, float)):
                offsets.append(float(payload))
        for payload in _path_values(s, 'bbox_offsets'):
            if isinstance(payload, list):
                for v in payload:
                    if isinstance(v, (int, float)):
                        offsets.append(float(v))
            elif isinstance(payload, (int, float)):
                offsets.append(float(payload))
        for payload in _path_values(s, 'xs_bbox_offsets'):
            if isinstance(payload, list):
                for v in payload:
                    if isinstance(v, (int, float)):
                        offsets.append(float(v))
            elif isinstance(payload, (int, float)):
                offsets.append(float(payload))
    distinct = sorted(set(offsets))
    if len(distinct) != int(expected_count):
        return fail(check_id, 'bbox cladding offset distinctness', {'count': int(expected_count), 'distinct': True}, {'offsets': offsets, 'distinct_offsets': distinct}, 'cross_section.bbox_offsets', 'mismatch', 'incorrect distinct bbox_offsets count')
    return ok(check_id, 'bbox cladding offset distinctness', {'count': int(expected_count), 'distinct': True}, {'offsets': offsets, 'distinct_offsets': distinct})

def check_component_cross_section_core_layer_eq(schema: dict[str, Any], component_name: str, expected_layer: list[int], check_id: str='component_cross_section_core_layer_eq') -> CheckResult:
    """Check component core layer remains expected in cross_section settings."""
    exp = _as_layer(expected_layer)
    if exp is None:
        return fail(check_id, 'cross_section core layer', '[layer, datatype]', expected_layer, 'expected_layer', 'invalid_type')
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'cross_section core layer', list(exp), None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'cross_section core layer', list(exp), None, 'components', 'missing_key', 'component not found')
    observed: list[list[int]] = []
    for c in comps:
        s = _component_settings(c)
        candidates = _path_values(s, 'cross_section.sections[0].layer')
        if not candidates:
            candidates = _path_values(s, 'cross_section.layer')
        for cand in candidates:
            layer = _as_layer(cand)
            if layer is not None:
                observed.append([layer[0], layer[1]])
    if not observed:
        return fail(check_id, 'cross_section core layer', list(exp), [], 'cross_section.layer', 'missing_key')
    if [exp[0], exp[1]] not in observed:
        return fail(check_id, 'cross_section core layer', [exp[0], exp[1]], observed, 'cross_section.layer')
    return ok(check_id, 'cross_section core layer', [exp[0], exp[1]], observed)

def check_component_nested_ratio_close(schema: dict[str, Any], component_name: str, numerator_key: str, denominator_key: str, expected_ratio: float, tol: float=1e-06, check_id: str='component_nested_ratio_close') -> CheckResult:
    """Check nested numeric settings ratio numerator/denominator ~= expected_ratio."""
    if not _schema_has_component_catalog(schema):
        return _schema_insufficient_warning(check_id, 'component nested ratio', expected_ratio, None, 'top_component/components', 'schema missing component catalog; downgraded to advisory')
    comps = _find_components(schema, component_name)
    if not comps:
        return fail(check_id, 'component nested ratio', expected_ratio, None, 'components', 'missing_key', 'component not found')
    ratios: list[float] = []
    ambiguous_components: list[dict[str, int]] = []
    for c in comps:
        s = _component_settings(c)
        num_vals = [v for v in _path_values(s, numerator_key) if isinstance(v, (int, float))]
        den_vals = [v for v in _path_values(s, denominator_key) if isinstance(v, (int, float)) and abs(float(v)) > 1e-12]
        if not num_vals or not den_vals:
            continue
        pairs: list[tuple[float, float]] = []
        if len(num_vals) == len(den_vals):
            pairs = [(float(num_vals[i]), float(den_vals[i])) for i in range(len(num_vals))]
        elif len(num_vals) == 1:
            pairs = [(float(num_vals[0]), float(dv)) for dv in den_vals]
        elif len(den_vals) == 1:
            pairs = [(float(nv), float(den_vals[0])) for nv in num_vals]
        else:
            ambiguous_components.append({'num_count': len(num_vals), 'den_count': len(den_vals)})
            continue
        for nv, dv in pairs:
            ratios.append(float(nv) / float(dv))
    if ambiguous_components:
        return fail(check_id, 'component nested ratio', float(expected_ratio), {'ratios': ratios, 'ambiguous_components': ambiguous_components}, {'numerator_key': numerator_key, 'denominator_key': denominator_key}, 'invalid_type', 'ambiguous numerator/denominator pairing')
    if not ratios:
        return fail(check_id, 'component nested ratio', float(expected_ratio), [], {'numerator_key': numerator_key, 'denominator_key': denominator_key}, 'missing_key')
    if not any((math.isclose(r, float(expected_ratio), rel_tol=0.0, abs_tol=float(tol)) for r in ratios)):
        return fail(check_id, 'component nested ratio', float(expected_ratio), ratios, {'tol': float(tol)})
    return ok(check_id, 'component nested ratio', float(expected_ratio), ratios)

def check_hierarchy_min_cells(schema: dict[str, Any], min_cells: int, check_id: str='hierarchy_min_cells') -> CheckResult:
    """Check schema has at least min number of cells."""
    if not isinstance(schema.get('cells', []), list):
        return _schema_insufficient_warning(check_id, 'minimum hierarchy depth by cell count', min_cells, None, 'cells', 'schema missing valid cells list; downgraded to advisory')
    n = len(_cells(schema))
    if n < int(min_cells):
        return fail(check_id, 'minimum hierarchy depth by cell count', min_cells, n, 'cells')
    return ok(check_id, 'minimum hierarchy depth by cell count', min_cells, n)

def check_child_cell_exists(schema: dict[str, Any], child_name: str, check_id: str='child_cell_exists') -> CheckResult:
    """Check specific child cell name exists."""
    if not isinstance(schema.get('cells', []), list):
        return _schema_insufficient_warning(check_id, 'child cell exists', child_name, None, 'cells[].name', 'schema missing valid cells list; downgraded to advisory')
    names = [str(c.get('name', '')).strip() for c in _cells(schema) if isinstance(c, dict)]
    matched = next((name for name in names if _name_matches(child_name, name)), '')
    if not matched:
        return fail(check_id, 'child cell exists', child_name, names, 'cells[].name', 'missing_key')
    return ok(check_id, 'child cell exists', child_name, matched)

__all__ = CATEGORY_FUNCTIONS
