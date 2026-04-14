# VLM Reliability Experiment

This directory contains the fixed-provider VLM reliability benchmark for the
current ICCAD flow.

Scope:

- fixed VLM provider: `qwen`
- fixed VLM model: `qwen-vl-max`
- benchmark size: `14` queries x `4` variants = `56` samples
- benchmark purpose: verify whether the fixed Qwen VLM is reliable enough to
  act as a visual gate, not to compare providers

Suite layout:

- `cases_14q_4v/`: benchmark code samples
- `suite/vlm_reliability_suite_14q_4v_qwen.json`: suite manifest
- `benchmark_vlm_reliability_suite_14q_4v_qwen.md`: benchmark rationale and
  case selection notes

Variant contract:

- `gold_pass.py`: visually correct sample, expected VLM decision = `pass`
- `fail_visual_a.py`: clear in-scope visual fail, expected decision = `fail`
- `fail_visual_b.py`: second clear in-scope visual fail, expected decision = `fail`
- `control_out_of_scope.py`: non-visual or boundary-crossing control, expected
  decision = `pass`

This benchmark is intentionally decision-focused. Localization boxes and richer
per-case spatial annotations can be added later if localization metrics are
needed in a follow-up experiment.
