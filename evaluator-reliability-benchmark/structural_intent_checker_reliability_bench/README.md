# Probe Reliability Experiment

This folder contains a compact, query-conditioned reliability suite for evaluating
model-generated probe evaluators.

## Scope

- Benchmark source: `flow/benchmark/queries_refined.json`
- Selected subset size: 3 queries (all from `path_cross_section_composition`)
- Per query: 1 gold-pass code + 3 gold-fail variants
- Total samples: 12

## Covered fail categories

- `layer_mismatch`
- `width_deviation`
- `port_orientation_mismatch`
- `connectivity_break`
- `length_out_of_range`

## Layout

- `suite/probe_reliability_suite_small.json`: suite file for `run_probe_reliability_suite.py`
- `cases/*/*.py`: gold-pass and gold-fail code variants
- `results/*`: generated validation artifacts and summary
- `scripts/validate_gold_samples.py`: deterministic validator for pass/fail labels

## Run (IMPORTANT)

Always use the conda gdsfactory interpreter:

```powershell
& 'E:\conda_envs\gdsfactory\python.exe' flow\probe_reliability_experiment\scripts\validate_gold_samples.py
```

Then run probe reliability suite:

```powershell
& 'E:\conda_envs\gdsfactory\python.exe' flow\run_probe_reliability_suite.py `
  --suite-file flow\probe_reliability_experiment\suite\probe_reliability_suite_small.json `
  --provider deepseek `
  --probe-model deepseek-chat `
  --out-json flow\probe_reliability_experiment\results\probe_reliability_run.json `
  --out-md flow\probe_reliability_experiment\results\probe_reliability_run.md
```

