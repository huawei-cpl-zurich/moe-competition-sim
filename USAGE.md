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

## Run

```bash
python dynamic_lb_simulator.py
```

The default script evaluates the full experiment grid when all corresponding traces are available.
For the committed sample traces only, use `quickstart.py`.

## Add A New Simulator Test

`dynamic_lb_simulator.py` builds its test grid in the `if __name__ == "__main__"` block. To add a
new test case, update that grid rather than changing the simulator internals.

1. Add the trace file under the expected layout:

   ```text
   trace/<model>/<dataset>.npy
   ```

   The filename stem is the dataset name used in the script. For example,
   `trace/DS-R1/MyTrace.npy` is selected with `dataset = "MyTrace"` and `model = "DS-R1"`.

2. Add the dataset, model, or EP value to the loops near the bottom of
   `dynamic_lb_simulator.py`:

   ```python
   for ds in ["Mix", "ShareGPT", "WildChat", "LmSys"]:
       for md in ["DS-R1", "Qwen3"]:
           for ep in [32, 64, 128, 256]:
   ```

   If the new case should not run for every model or EP value, add or adjust the filter immediately
   below those loops.

3. Set model-specific dimensions for any new model:

   ```python
   n_layers = 58 if md == "DS-R1" else 94
   n_experts = 256 if md == "DS-R1" else 128
   ```

   These values must match the trace shape `(iterations, n_layers, n_experts)`.

4. Choose the algorithms to run:

   ```python
   algo_set = ["Default", "DS-EPLB"]
   ```

   Add another method only after registering it in `DynamicAlg.method` with the same algorithm name.

5. Keep outputs out of git. The simulator writes figures and raw arrays under `output/`, which is
   ignored by the repository.

Before launching a full grid, run a narrow test by temporarily limiting the loop values to one
dataset, model, and EP. Then run:

```bash
python dynamic_lb_simulator.py
```
