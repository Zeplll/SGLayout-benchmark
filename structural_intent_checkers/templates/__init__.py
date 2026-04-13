from __future__ import annotations

import inspect
from typing import Any

from .core import *
from .advisory_custom import *
from .component_hierarchy import *
from .instance_metrics import *
from .instance_relations import *
from .paths_routing import *
from .polygon_geometry import *
from .ports import *
from .schema_layer_basics import *

from .advisory_custom import CATEGORY_FUNCTIONS as _advisory_custom_functions
from .advisory_custom import CATEGORY_TITLE as _advisory_custom_title
from .component_hierarchy import CATEGORY_FUNCTIONS as _component_hierarchy_functions
from .component_hierarchy import CATEGORY_TITLE as _component_hierarchy_title
from .instance_metrics import CATEGORY_FUNCTIONS as _instance_metrics_functions
from .instance_metrics import CATEGORY_TITLE as _instance_metrics_title
from .instance_relations import CATEGORY_FUNCTIONS as _instance_relations_functions
from .instance_relations import CATEGORY_TITLE as _instance_relations_title
from .paths_routing import CATEGORY_FUNCTIONS as _paths_routing_functions
from .paths_routing import CATEGORY_TITLE as _paths_routing_title
from .polygon_geometry import CATEGORY_FUNCTIONS as _polygon_geometry_functions
from .polygon_geometry import CATEGORY_TITLE as _polygon_geometry_title
from .ports import CATEGORY_FUNCTIONS as _ports_functions
from .ports import CATEGORY_TITLE as _ports_title
from .schema_layer_basics import CATEGORY_FUNCTIONS as _schema_layer_basics_functions
from .schema_layer_basics import CATEGORY_TITLE as _schema_layer_basics_title

TEMPLATE_FUNCTION_CATEGORIES: list[tuple[str, list[str]]] = [
    (_advisory_custom_title, _advisory_custom_functions),
    (_component_hierarchy_title, _component_hierarchy_functions),
    (_instance_metrics_title, _instance_metrics_functions),
    (_instance_relations_title, _instance_relations_functions),
    (_paths_routing_title, _paths_routing_functions),
    (_polygon_geometry_title, _polygon_geometry_functions),
    (_ports_title, _ports_functions),
    (_schema_layer_basics_title, _schema_layer_basics_functions),
]

TEMPLATE_FUNCTIONS: list[str] = [
    name
    for _, names in TEMPLATE_FUNCTION_CATEGORIES
    for name in names
]

def _signature_line(name: str) -> str:
    fn = globals().get(name)
    if not callable(fn):
        return f'- {name}(...)'
    try:
        sig = str(inspect.signature(fn))
    except Exception:
        sig = '(...)'
    doc = (inspect.getdoc(fn) or '').strip().splitlines()
    one_liner = doc[0].strip() if doc else ''
    if one_liner:
        return f'- {name}{sig}: {one_liner}'
    return f'- {name}{sig}'

def template_catalog_text() -> str:
    lines: list[str] = []
    for title, names in TEMPLATE_FUNCTION_CATEGORIES:
        lines.append(f'[{title}]')
        lines.extend(f'- {name}' for name in names)
    return '\n'.join(lines)

def template_signatures_text() -> str:
    lines: list[str] = []
    for title, names in TEMPLATE_FUNCTION_CATEGORIES:
        lines.append(f'[{title}]')
        for name in names:
            lines.append(_signature_line(name))
    return '\n'.join(lines)

__all__ = [*(name for name, value in globals().items() if not name.startswith('_'))]
