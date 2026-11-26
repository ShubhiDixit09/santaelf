# S001 execution status

Implemented: Python exact replay; SSA extraction; target roots; dead-node elimination; alternate single-operation recipes using earlier values; prior-value rewiring; register reuse; per-puzzle portfolio selection; checkpoint writing; source hashes; exported CSV replay; receipts.

Validation: 7 unit tests passed, including 130 randomized valid-program preservation cases, 5-to-3 instruction shared-target example, source/destination overlap, illegal arithmetic/register cases and initial target/dead-code cleanup.

Added: independent C++ exact replay (compiled, basic fixtures passed); bounded two-operation single-output cone repair with a 5-to-2 synthetic improvement fixture.

Not implemented yet: depth 3–4 multi-output neighborhood search; alternate topological schedules; target-cluster destroy/repair; factorization/mining; resuming from checkpoints (current checkpoints preserve output but runner does not auto-resume).

Real-data status: authenticated Kaggle browser baseline output located. Local executor has no Kaggle credentials; no baseline bytes or puzzle bytes imported yet. No real-data score reduction claimed. Next: run inside private Kaggle notebook using its attached competition data and baseline output, then validate and record measured result.

Kaggle execution launched in renamed private notebook Mistletoe & Moonlight — S001. The live attached public dataset replays at 127648 (14 better than historical best); this is public dataset drift, not original optimizer savings. S001 through puzzle 951 reports zero extra savings. S001B pilot queued for 40 longest programs. Results pending.

Measured: S001B pilot completed 40 puzzles, 0 additional instructions saved, 0.897 seconds, full portfolio 127648. S001 full pass completed without improving the bank (same 127648). Wider S001C search running; do not infer its outcome. Joint MILP recipe selection implemented and passes a 5-to-2 synthetic fixture; real-data pilot pending. This solver uses finite numeric values with cycle-eliminating order constraints, not a globally complete arithmetic search. User goal updated to 124000–125000, aspirational and not achieved. User explicitly requests improve and submit best verified candidate.
