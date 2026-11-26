# santaelf

Santa 2026 — The Elf Calculator. Shubhi Dixit's implementation and experiment record.

## Current evidence — 27 November 2026

Historical Kaggle submitted best: **127662**, version 374525447. Current verified candidate: **127648**, replayed on all 1000 puzzles by Python and independent C++ verifiers. The 14-step reduction comes from updated public input data, not original optimizer gains. Submission confirmation is tracked separately in experiments/STATUS.md.

Our S001 full pass, S001B 40-puzzle bridge pilot, S002 39-puzzle joint recipe pilot and S003 20-puzzle shared-intermediate pilot produced **zero additional savings**. Wider S001C search was interrupted after at least 51 puzzles. The 124000–125000 goal is not achieved.

## Implemented

- Exact positive-integer replay, bounds and register validation.
- SSA graphs, target coverage roots, dead graph pruning and register allocation.
- Alternative one-operation recipes and duplicate value rewiring.
- Bounded two-step bridge synthesis with a time budget.
- Joint finite-value MILP recipe selection with cycle prevention (SciPy required).
- Shared intermediate candidate pool from target GCDs, differences and exact ratios.
- Per-puzzle incumbent selection, checkpoints, file hashes and serialized CSV verification.
- Separate C++ exact arithmetic verifier and Python transport.

These are bounded heuristics, not a complete implementation of the research plan or globally optimal arithmetic synthesis. Seven unit tests, 130 randomized core/bridge cases, 30 randomized joint solver cases and synthetic shortening fixtures passed. Complete competition bank replay passed in Python and C++.

## Run

Python 3.10+, standard library for core, SciPy for joint search:

```sh
python -m unittest discover -s tests -v
python -m sleigh.run --puzzles data/puzzles.csv --baseline data/baseline.csv --out artifacts/S001
g++ -std=c++20 -O2 src/verify.cpp -o verify_cpp
```

`S001_notebook_cell.py` is the standalone Kaggle cell running the full core pass and pilots from attached inputs. `kaggle_run.py`, `kaggle_bridge.py`, `kaggle_joint.py` and `kaggle_shared.py` preserve individual run code. Run experiments in a private notebook. First notebook: **Mistletoe & Moonlight — S001**. Use our own unique names, retaining upstream attribution.

## Plan and records

- [Master plan](docs/MASTER_PLAN.md)
- [Execution status and limitations](experiments/STATUS.md)
- [Score ledger](experiments/scores.csv)

Upstream baseline copied from Ertuğrul Özer: https://www.kaggle.com/code/ozertuu/santa-2026-multi-engine-frontier-lb-127-648 . Attached dataset: https://www.kaggle.com/datasets/ozertuu/santa-2026-verified-programs . Preserve upstream licensing when importing code/programs. No upstream source or competition data is committed here.

Never commit credentials. Preserve puzzle-level incumbents. Distinguish local scores, Kaggle scores, and aspirational targets.

## Staged foundation update

The originally missing C++ search and connected-region engine are now implemented in `src/engines/exact_rewrite.cpp` and `sleigh/foundation.py`. All requested profiler fields and the exact disjoint 40-puzzle selection are implemented. See [acceptance checklist](docs/FOUNDATION_ACCEPTANCE.md) and [raw measured results](experiments/foundation_measured/receipt.json). Nine configurations tested 1080 regions with no savings. Both verifiers compared every register after every instruction across the complete 1000-puzzle bank. Fourteen tests pass. The deeper connected-region pilot is recorded separately and must not be conflated with the completed foundation sweep.

Final longer-budget results: S006 tested 876 larger connected regions (80 trials) without savings. S007 tested 8 joint models with 25-second limits: 6 finite-pool optima and 2 timeouts, no savings. Final full-bank dual replay and register traces still confirm 127648. No duplicate submission was made; 124000–125000 remains unachieved. Refer to STATUS.md for the specific limits and incomplete roadmap items.
