# santaelf

Santa 2026 — The Elf Calculator. Owner: Shubhi Dixit.

## Confirmed baseline

Kaggle best observed on 27 November 2026: **127,662** instructions, notebook version `374525447`.
Source: https://www.kaggle.com/code/shubhidixit06/santa-2026-multi-engine-frontier-lb-127-662
Copied upstream: Ertuğrul Özer, https://www.kaggle.com/code/ozertuu/santa-2026-multi-engine-frontier-lb-127-648 . Preserve upstream license/attribution when importing source or programs; original source is not included here yet.

## Execution

Python 3.10+, standard library only:

```sh
python -m unittest discover -s tests -v
python -m sleigh.run --puzzles data/puzzles.csv --baseline data/baseline.csv --out artifacts/S001
```

S001 implements integer replay, SSA graphs, single-operation alternate recipes, duplicate-value rewiring, dead graph pruning, register allocation, per-puzzle incumbents, checkpoints, CSV round-trip verification and receipts. This is the first foundation, not the complete proposed research system. Multi-output depth 2–4 search, C++ acceleration, shared-intermediate mining and a second verifier remain planned.

No new competition score has been measured yet. Synthetic tests are not competition evidence. Consult `docs/MASTER_PLAN.md`, `experiments/STATUS.md` and `experiments/scores.csv`.

Never commit credentials. Keep notebooks private. Record every real score with exact source/version and verification status. Never present aspirational milestones as measured outcomes.
