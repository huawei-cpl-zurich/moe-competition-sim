# MoE Competition Simulator

This repository contains the simulator code for the MoE dynamic load-balancing competition.
It includes `LmSys.npy` sample traces for `DS-R1` and `Qwen3`; larger traces and generated
outputs remain excluded.

## Install

```bash
python -m pip install -r requirements.txt
```

## Quick Start

```bash
git lfs pull
python quickstart.py
```

The default quick-start run evaluates `Qwen3 / LmSys / EP32` with the committed sample trace and
prints PAR, total transit, estimated transmission time, estimated total time, and score. Use
`--model DS-R1` for the DS-R1 sample or `--all-samples` for both committed traces.

## Trace Layout

The committed sample traces use this layout:

```text
trace/
  DS-R1/
    LmSys.npy
  Qwen3/
    LmSys.npy
```

Additional local traces can use the same directory structure, but they are ignored by git.

## Reference Submissions

The `submissions/` directory contains participant-style examples:

```text
submissions/
  smoke/submission.py
  hot_expert_baseline/submission.py
```

## Adding a Partition Algorithm

New partition or rebalance algorithms are wired through the simulator's algorithm registry and the
dynamic simulator method table.

1. Implement the algorithm under `eplb_algorithms/`, or import it from there if the implementation
   lives in another module.
2. Register the algorithm enum/name in `eplb_algorithms/__init__.py` so
   `EplbAlgorithm[algorithm]` can resolve it.
3. Return a deployment table with the same shape as the current simulator deployment table:
   `(n_layers, n_devices, n_exp_per_dev)`.
4. Add the method to `DynamicAlg.method` in `dynamic_lb_simulator.py`, using the same callable
   shape as the existing `DS-EPLB` entry.
5. Add the algorithm name to `algo_set` for the cases that should evaluate it.
6. Add any algorithm-specific interval or default handling in `run()` so collection cadence and
   redundant expert counts are configured before workers launch.

The rebalance callable receives the recent hotness window and should return four values:

- `change`: `bool` indicating whether a redeployment should be applied.
- `layers_priority`: array-like layer indices in the order they should be redeployed.
- `deployment_table`: `np.ndarray` shaped like the current deployment table.
- fourth return value: ignored by the simulator and kept only for compatibility with algorithms
  that expose extra metadata.

Existing trace files are loaded with `np.load()` by the simulator. Missing traces in the default
experiment grid are skipped before a case is configured; load errors for files that do exist should
be treated as real data problems.

## Run

```bash
python dynamic_lb_simulator.py
```

The default script evaluates the full experiment grid when all corresponding traces are available.
For the committed sample traces only, use `quickstart.py`.
