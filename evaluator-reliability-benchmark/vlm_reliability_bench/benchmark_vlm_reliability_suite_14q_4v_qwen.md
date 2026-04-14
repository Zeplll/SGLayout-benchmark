# Qwen-Only VLM Reliability Suite (14 Queries x 4 Variants)

## Goal

This benchmark is designed to verify whether the fixed `Qwen-VL-Max` evaluator
is reliable enough to serve as the visual gate in the pipeline.

It is **not** a provider-comparison benchmark.

## Fixed Setup

- provider: `qwen`
- model: `qwen-vl-max`
- query source: `flow/benchmark/queries_refined.json`
- sample format: Python layout code rendered by the existing flow visual exporter

## Suite Size

- queries: `14`
- variants per query: `4`
- total samples: `56`

Per-query variants:

1. `gold_pass`
2. `fail_visual_a`
3. `fail_visual_b`
4. `control_out_of_scope`

Expected label split:

- expected `fail`: `28`
- expected `pass`: `28`

## Query Selection

| Query Key | Type | Query ID | Difficulty |
| --- | --- | ---: | --- |
| `gpc_q02_connected_area_aspect` | `geometry_primitive_composition` | `2` | `easy` |
| `pcc_q05_terminal_width_middle_wide` | `path_cross_section_composition` | `5` | `medium` |
| `pcm_q04_straight_origin_to_x100` | `port_connection_management` | `4` | `easy` |
| `pcm_q11_four_ports_left_right` | `port_connection_management` | `11` | `medium` |
| `rbp_q01_bus4_straight` | `routing_bundle_planning` | `1` | `medium` |
| `rbp_q05_bus8_fanout` | `routing_bundle_planning` | `5` | `medium` |
| `hdr_q01_grid_3x3_refs` | `hierarchical_design_reuse` | `1` | `easy` |
| `hdr_q02_param_sweep_5_instances` | `hierarchical_design_reuse` | `2` | `medium` |
| `mct_q01_narrow_wide_narrow_taper` | `multi_cross_section_transition` | `1` | `easy` |
| `mct_q07_bend_transition` | `multi_cross_section_transition` | `7` | `medium` |
| `bcm_q02_conformal_halo` | `boolean_cleanup_manufacturability` | `2` | `easy` |
| `bcm_q04_cross_with_via` | `boolean_cleanup_manufacturability` | `4` | `medium` |
| `pss_q01_3x2_sweep_reticle` | `parameter_sweep_selection` | `1` | `medium` |
| `pss_q03_obstacle_detour_min_offset` | `parameter_sweep_selection` | `3` | `hard` |

## Variant Policy

### `gold_pass`

The image should be visually correct and should not require exact numeric
measurement to judge compliance.

### `fail_visual_a`

A clear in-scope visual error such as:

- disconnection
- gross shape mismatch
- missing transition
- visible obstacle violation
- obvious array inconsistency
- obvious crossing risk

### `fail_visual_b`

A second clear in-scope visual error, distinct from `fail_visual_a`.

### `control_out_of_scope`

A deliberate boundary-control sample. The sample may violate numeric, count,
hierarchy, or other non-visual constraints, but it should not trigger a
legitimate visual hard fail from the VLM.

## Current Intent

This suite is the benchmark-construction stage. It fixes:

- which queries are included
- which code samples are used
- which variant plays which benchmark role

It does **not** yet add per-case localization boxes. If localization metrics are
needed later, a thin annotation layer can be added on top of this fixed suite.
