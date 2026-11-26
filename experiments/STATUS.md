# S001 execution status

Implemented: Python exact replay; SSA extraction; target roots; dead-node elimination; alternate single-operation recipes using earlier values; prior-value rewiring; register reuse; per-puzzle portfolio selection; checkpoint writing; source hashes; exported CSV replay; receipts.

Validation: 5 unit tests passed, including 100 randomized valid-program preservation cases, 5-to-3 instruction shared-target example, source/destination overlap, illegal arithmetic/register cases and initial target/dead-code cleanup.

Not implemented yet: C++ reference verifier; depth 2–4 multi-output neighborhood search; alternate topological schedules; target-cluster destroy/repair; factorization/mining; resuming from checkpoints (current checkpoints preserve output but runner does not auto-resume).

Real-data status: authenticated Kaggle browser baseline output located. Local executor has no Kaggle credentials; no baseline bytes or puzzle bytes imported yet. No real-data score reduction claimed. Next: run inside private Kaggle notebook using its attached competition data and baseline output, then validate and record measured result.
