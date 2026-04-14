# Probe Reliability Suite 100 (Diverse)

## Paper-Ready Rationale
- To measure probe robustness beyond a narrow routing subset, we curate a diverse suite from `queries_refined.json` that spans nine query types (geometry, path, override, ports, routing bundle, hierarchy, multi-cross-section, boolean cleanup, and parameter sweep).
- Each query contributes one human-verified gold-pass sample and four controlled gold-fail perturbations, enabling reliable error attribution instead of only coarse pass/fail scoring.
- The fail mutations are designed to cover practically important failure modes: layer mismatch, width deviation, orientation/alignment mistakes, connectivity break, count/spacing violations, and missing transition/override behavior.
- This construction provides broad structural coverage while keeping labels interpretable, making the benchmark suitable for statistically meaningful probe-reliability reporting in the paper.

为避免 probe 可靠性评估过拟合于单一任务形态，我们从 queries_refined.json 中构建了一个多类型 Probe Reliability Suite，覆盖 9 类查询（几何构造、路径横截面、参数覆写、端口管理、bundle 路由、层级复用、多截面过渡、布尔清理与参数扫描）。每个查询配置 1 个人工验证的 gold-pass 样本与 4 个可解释的 gold-fail 扰动样本，从而形成 100 样本评估集。失败扰动针对工程上高频且可归因的错误模式（如 layer mismatch、width deviation、port orientation/alignment error、connectivity break、count/spacing violation、missing transition/override）进行受控注入。该设计在保持标签可解释性的同时显著提升了结构多样性，使 probe 可靠性指标更能反映真实端到端场景中的泛化能力。

## Composition
- Queries: 20
- Samples: 100
- boolean_cleanup_manufacturability: 2 queries (10 samples)
- geometry_primitive_composition: 2 queries (10 samples)
- hierarchical_design_reuse: 2 queries (10 samples)
- multi_cross_section_transition: 2 queries (10 samples)
- parameter_override_modeling: 2 queries (10 samples)
- parameter_sweep_selection: 3 queries (15 samples)
- path_cross_section_composition: 3 queries (15 samples)
- port_connection_management: 2 queries (10 samples)
- routing_bundle_planning: 2 queries (10 samples)

## Difficulty Mix
- easy: 6 queries (30 samples)
- hard: 1 queries (5 samples)
- medium: 13 queries (65 samples)

## Variant Operations
- area_out_of_range: 1 samples
- area_ratio_error: 1 samples
- component_type_error: 1 samples
- connectivity_break: 11 samples
- count_error: 7 samples
- crossing_error: 2 samples
- gold_pass: 20 samples
- hierarchy_error: 3 samples
- layer_mismatch: 19 samples
- layer_missing: 3 samples
- length_out_of_range: 2 samples
- missing_detour: 1 samples
- missing_override: 2 samples
- missing_transition: 3 samples
- offset_error: 1 samples
- pitch_error: 2 samples
- placement_error: 5 samples
- port_count_error: 1 samples
- port_direction_error: 2 samples
- sequence_error: 1 samples
- shape_ratio_error: 1 samples
- spacing_error: 1 samples
- width_deviation: 10 samples

## Selected Query IDs
- `gpc_q02_connected_area_aspect`: type=`geometry_primitive_composition`, query_id=2, difficulty=easy
- `gpc_q03_two_rect_sep_ratio`: type=`geometry_primitive_composition`, query_id=3, difficulty=medium
- `pcc_q01_waveguide_len_width_layer`: type=`path_cross_section_composition`, query_id=1, difficulty=easy
- `pcc_q03_core_with_cladding_offset`: type=`path_cross_section_composition`, query_id=3, difficulty=medium
- `pcc_q05_terminal_width_middle_wide`: type=`path_cross_section_composition`, query_id=5, difficulty=medium
- `pom_q01_bend_override`: type=`parameter_override_modeling`, query_id=1, difficulty=medium
- `pom_q09_straight_override`: type=`parameter_override_modeling`, query_id=9, difficulty=medium
- `pcm_q04_straight_origin_to_x100`: type=`port_connection_management`, query_id=4, difficulty=easy
- `pcm_q11_four_ports_left_right`: type=`port_connection_management`, query_id=11, difficulty=medium
- `rbp_q01_bus4_straight`: type=`routing_bundle_planning`, query_id=1, difficulty=medium
- `rbp_q05_bus8_fanout`: type=`routing_bundle_planning`, query_id=5, difficulty=medium
- `hdr_q01_grid_3x3_refs`: type=`hierarchical_design_reuse`, query_id=1, difficulty=easy
- `hdr_q02_param_sweep_5_instances`: type=`hierarchical_design_reuse`, query_id=2, difficulty=medium
- `mct_q01_narrow_wide_narrow_taper`: type=`multi_cross_section_transition`, query_id=1, difficulty=easy
- `mct_q07_bend_transition`: type=`multi_cross_section_transition`, query_id=7, difficulty=medium
- `bcm_q02_conformal_halo`: type=`boolean_cleanup_manufacturability`, query_id=2, difficulty=easy
- `bcm_q04_cross_with_via`: type=`boolean_cleanup_manufacturability`, query_id=4, difficulty=medium
- `pss_q01_3x2_sweep_reticle`: type=`parameter_sweep_selection`, query_id=1, difficulty=medium
- `pss_q05_five_tapers_sequence`: type=`parameter_sweep_selection`, query_id=5, difficulty=medium
- `pss_q03_obstacle_detour_min_offset`: type=`parameter_sweep_selection`, query_id=3, difficulty=hard
