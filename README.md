# SGLayout Benchmark

An open 112-task benchmark for **specification-driven parameterized layout generation**.

This benchmark evaluates whether a model can translate natural-language layout requirements into structurally correct, visually plausible, and manufacturable layouts. The benchmark does **not** assume a unique hidden reference layout for each task. Instead, every task is paired with an executable evaluation protocol.

We evaluate SGLayout on a curated benchmark of 112 parameterized layout generation tasks implemented in GDSFactory. The benchmark is constructed from representative practical scenarios in programmatic photonic layout design. We retain only tasks that admit executable text-to-layout specifications and can be evaluated end-to-end by the framework.

A sample is counted as solved only if the generated code passes the full staged pipeline: **sandbox execution**, **structural intent checking**, **VLM-based assessment**, and **DRC review**.

## What this repository contains

- **112 natural-language queries**
- **One structural intent checker per query**
- **Reusable checker template functions**
- **Evaluator reliability benchmarks** 

## Task taxonomy

We characterize the benchmark along two orthogonal axes: semantic group and complexity level.

### Semantic groups

- **Geometric Shape Synthesis**  
  custom polygon construction for non-standard device footprints, including boolean operations for manufacturability cleanup
- **Connectivity and Routing Construction**  
  path cross-section composition, port-aware placement and connection, bundle routing, and transition generation
- **Hierarchical and Parametric Composition**  
  parameter override, hierarchical design reuse, and parameter sweep and selection

### Complexity levels

- **Level 1 (26 tasks)**: single-device or single-link tasks with mostly local constraints and limited inter-instance coupling
- **Level 2 (46 tasks)**: multi-instance composition tasks where placement, connectivity, routing, or parameterization must be coordinated jointly
- **Level 3 (40 tasks)**: hierarchy-heavy or globally coupled tasks with multiple interacting intents or simultaneous structural and geometric constraints

### Benchmark distribution

| Semantic Group | Total | Level 1 | Level 2 | Level 3 |
| --- | ---: | ---: | ---: | ---: |
| Geometric Shape Synthesis | 26 | 9 | 14 | 3 |
| Connectivity and Routing Construction | 56 | 13 | 28 | 15 |
| Hierarchical and Parametric Composition | 30 | 4 | 4 | 22 |
| Total | 112 | 26 | 46 | 40 |

### Realized layout-scale statistics of the benchmark

| Level | Stat | Inst. | Ports | Paths | Polys | Schema entries | Schema size (KB) | BBox area (um^2) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1 (`n=26`) | Mean | 5.92 | 1.46 | 1.12 | 5.62 | 14.12 | 6.70 | 2628.45 |
|  | Median | 2.00 | 2.00 | 1.00 | 3.00 | 7.50 | 3.82 | 761.95 |
|  | Max | 58.00 | 4.00 | 7.00 | 33.00 | 89.00 | 45.18 | 23082.56 |
| L2 (`n=46`) | Mean | 7.40 | 3.40 | 3.24 | 8.36 | 22.40 | 10.11 | 7039.74 |
|  | Median | 4.00 | 2.00 | 3.00 | 5.00 | 18.00 | 7.48 | 1600.00 |
|  | Max | 37.00 | 20.00 | 12.00 | 48.00 | 67.00 | 36.61 | 40270.12 |
| L3 (`n=40`) | Mean | 18.05 | 3.30 | 5.25 | 13.90 | 40.50 | 16.96 | 11972.77 |
|  | Median | 8.50 | 2.00 | 3.00 | 8.00 | 22.00 | 9.08 | 1811.14 |
|  | Max | 98.00 | 16.00 | 48.00 | 98.00 | 246.00 | 162.27 | 96510.75 |
| Overall (`n=112`) | Mean | 10.89 | 2.91 | 3.47 | 9.71 | 26.98 | 11.78 | 7784.14 |
|  | Median | 5.00 | 2.00 | 2.00 | 5.00 | 18.00 | 7.15 | 1590.28 |
|  | Max | 98.00 | 20.00 | 48.00 | 98.00 | 246.00 | 162.27 | 96510.75 |

This table complements the semantic Level-1/2/3 categorization with quantitative realized-layout scale indicators, including hierarchical instance count, exposed ports, path objects, flattened polygons, derived schema entries, schema size, and realized bounding-box area.
1. `Instances` denote the recursively expanded hierarchical instance count in the realized layout, summing all placed instance nodes reachable from the top component.
2. `Ports` denote the top-level exposed ports of the final layout.
3. `Paths` denote the number of schema-recorded path objects.
4. `Polygons` denote the number of top-level flattened polygons in the realized geometry.
5. `Schema entries` denote a derived schema-aligned layout-object count, computed as `hierarchical instances + exposed ports + paths + flattened polygons`.
6. `Schema size (KB)` denotes the serialized schema footprint, measured as the UTF-8 JSON size of the extracted schema.
7. `BBox area` is computed from the top-level union bounding box of the realized layout as `width x height`.

## Repository layout

```text
sglayout-benchmark/
|-- README.md
|-- queries.jsonl
|-- structural_intent_checkers/
|   |-- __init__.py
|   |-- TEMPLATE_FUNCTIONS.md
|   |-- common/
|   |   |-- __init__.py
|   |   `-- manual_common.py
|   |-- templates/
|   |   |-- __init__.py
|   |   |-- core.py
|   |   |-- advisory_custom.py
|   |   |-- component_hierarchy.py
|   |   |-- instance_metrics.py
|   |   |-- instance_relations.py
|   |   |-- paths_routing.py
|   |   |-- polygon_geometry.py
|   |   |-- ports.py
|   |   `-- schema_layer_basics.py
|   |-- geometric_shape_synthesis/
|   |   |-- __init__.py
|   |   |-- query_001.py
|   |   |-- ...
|   |   `-- query_026.py
|   |-- connectivity_and_routing_construction/
|   |   |-- __init__.py
|   |   |-- query_001.py
|   |   |-- ...
|   |   `-- query_056.py
|   `-- hierarchical_and_parametric_composition/
|       |-- __init__.py
|       |-- query_001.py
|       |-- ...
|       `-- query_030.py
`-- evaluator-reliability-benchmark/
  |-- structural_intent_checker_reliability_bench/
  |   |-- cases100_diverse/
  |   `-- cases100_diverse.json
  `-- vlm_reliability_bench/
    |-- cases56/
    |-- cases56.json
    `-- cases56_renders/
```

## Structural intent checker provenance

Each structural intent checker in this repository was:

1. initially generated by structural-checking agent,
2. manually reviewed and corrected where necessary,
3. validated as a reliable oracle-like evaluator for benchmark use.

These files should therefore be interpreted as **AI-generated, human-verified executable evaluators** rather than hand-written ground-truth programs.

## Evaluation protocol

Each task is evaluated through a full staged pipeline:

1. **Structural intent checker**  
   verifies topology, hierarchy, parameters, path semantics, and other query-specific structural constraints
2. **VLM-based visual assessment**  
   checks image-level intent that is difficult to capture with purely symbolic assertions
3. **DRC review**  
  checks manufacturability and design-rule compliance

This makes the release an **executable-evaluation benchmark**.

## Reliability benchmark assets

All evaluator reliability assets are consolidated under `evaluator-reliability-benchmark/`.

### Structural reliability benchmark (fixed provider)

Directory: `evaluator-reliability-benchmark/structural_intent_checker_reliability_bench/`

- **Fixed setup**: provider=`qwen`, model=`qwen-3-coder-plus`
- **Diverse suite**: 20 queries x (1 gold-pass + 4 controlled fail) = **100 samples**
- **Coverage**: All query families, with broad structural diversity and interpretable fail modes
- **Design intent**: evaluate probe robustness beyond narrow routing-only subsets, and support error attribution rather than coarse pass/fail counting
- **Representative fail classes**: layer mismatch, width deviation, connectivity break, count/spacing violations, missing transition/override, placement/pitch/offset-related faults
- **Difficulty mix**: easy 30, medium 65, hard 5

The folder also documents a compact query-conditioned setup (3 queries x 4 variants = 12 samples) intended for deterministic sanity checks of pass/fail labeling behavior.

### VLM reliability benchmark (fixed provider)

Directory: `evaluator-reliability-benchmark/vlm_reliability_bench/`

- **Fixed setup**: provider=`qwen`, model=`qwen-vl-max`
- **Suite size**: 14 queries x 4 variants = **56 samples**
- **Purpose**: validate whether the fixed Qwen VLM is reliable enough to act as the visual gate in the pipeline (not a provider-comparison benchmark)
- **Variant contract (gold_pass)**: visually correct, expected pass
- **Variant contract (fail_visual_a)**: clear in-scope visual fail, expected fail
- **Variant contract (fail_visual_b)**: second distinct in-scope visual fail, expected fail
- **Variant contract (control_out_of_scope)**: boundary-control non-visual failure case, expected pass
- **Expected label split**: 28 pass / 28 fail

This suite is decision-focused; localization boxes and richer spatial annotations are intentionally left for potential follow-up experiments.

## Template functions

The directory `structural_intent_checkers/templates/` contains the reusable template-function library shared by the released checkers. A readable signature catalog is provided in:

- `structural_intent_checkers/TEMPLATE_FUNCTIONS.md`

## Notes

- The query set is intentionally open-ended: multiple layouts may satisfy the same query.
- Passing a task means satisfying the executable evaluators, not reproducing one hidden artifact.
- The released structural intent checkers are intended to be inspectable, auditable, and reusable for future benchmark extensions.
