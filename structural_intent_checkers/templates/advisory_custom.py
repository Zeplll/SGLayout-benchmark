from __future__ import annotations

from typing import Any, Callable

from .core import CheckResult, ok, warn

CATEGORY_TITLE = 'Advisory & Custom'
CATEGORY_FUNCTIONS = [
    'warn',
    'check_custom',
]

def check_custom(schema: dict[str, Any], check_id: str, desc: str, fn: Callable[[dict[str, Any]], tuple[bool, Any, Any, Any, str, str]]) -> CheckResult:
    """Run user-provided custom check for uncovered constraints.

    Policy: custom checks are advisory-only. They must not produce hard blockers.
    """
    try:
        passed, expected, observed, evidence, reason_type, reason = fn(schema)
    except Exception as exc:
        return warn(check_id, desc, None, None, {'error': str(exc)}, 'warning_custom_runtime', f'custom check runtime warning: {exc}')
    if passed:
        return ok(check_id, desc, expected, observed, evidence)
    reason_type_s = str(reason_type or '').strip()
    if not reason_type_s.lower().startswith('warning_custom'):
        reason_type_s = 'warning_custom_soft_fail'
    reason_s = str(reason or '').strip() or 'custom check warning'
    return warn(check_id, desc, expected, observed, evidence, reason_type_s, reason_s)

__all__ = CATEGORY_FUNCTIONS
