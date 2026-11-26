# S001 execution status

Implemented: Python exact replay; SSA extraction; target roots; dead-node elimination; alternate single-operation recipes using earlier values; prior-value rewiring; register reuse; per-puzzle portfolio selection; checkpoint writing; source hashes; exported CSV replay; receipts.

Validation: 7 unit tests passed, including 130 randomized valid-program preservation cases, 5-to-3 instruction shared-target example, source/destination overlap, illegal arithmetic/register cases and initial target/dead-code cleanup.

Added: independent C++ exact replay (compiled, basic fixtures passed); bounded two-operation single-output cone repair with a 5-to-2 synthetic improvement fixture.

Not implemented yet: depth 3–4 multi-output neighborhood search; alternate topological schedules; target-cluster destroy/repair; factorization/mining; resuming from checkpoints (current checkpoints preserve output but runner does not auto-resume).

Real-data status: authenticated Kaggle browser baseline output located. Local executor has no Kaggle credentials; no baseline bytes or puzzle bytes imported yet. No real-data score reduction claimed. Next: run inside private Kaggle notebook using its attached competition data and baseline output, then validate and record measured result.

Kaggle execution launched in renamed private notebook Mistletoe & Moonlight — S001. The live attached public dataset replays at 127648 (14 better than historical best); this is public dataset drift, not original optimizer savings. S001 through puzzle 951 reports zero extra savings. S001B pilot queued for 40 longest programs. Results pending.

Measured: S001B pilot completed 40 puzzles, 0 additional instructions saved, 0.897 seconds, full portfolio 127648. S001 full pass completed without improving the bank (same 127648). Wider S001C search running; do not infer its outcome. Joint MILP recipe selection implemented and passes a 5-to-2 synthetic fixture; real-data pilot pending. This solver uses finite numeric values with cycle-eliminating order constraints, not a globally complete arithmetic search. User goal updated to 124000–125000, aspirational and not achieved. User explicitly requests improve and submit best verified candidate.

## Final local results for this iteration
- S001: 1000-puzzle pass, 127648, zero original savings.
- S001B: 40-puzzle two-step pilot, 127648, zero original savings, 0.897 seconds.
- S001C: wider two-step run interrupted after at least 51 puzzles with zero savings; not a completed experiment. Added per-puzzle deadline afterward.
- S002: joint cycle-free finite-value recipe MILP, 39 distinct pilot puzzles, 127648, zero original savings, 79.463 seconds. Thirty randomized solver-preservation tests passed locally.
- Independent C++ replay over all 1000 final bank programs confirmed 127648.
- S003: shared intermediate GCD/difference/ratio pool, 20 pilot puzzles, 127648, zero original savings.

Conclusion: these search neighborhoods have not beaten the current public bank. 124000–125000 is unachieved. Do not repeatedly rerun unchanged configurations. The research plan is incomplete: next work requires stronger multi-output synthesis or wider cross-program diversity, measured with ablations. Submission requested for the verified 127648 candidate; Kaggle receipt pending.

## S004 correction: implement promised multi-output region synthesis

User correctly identified that earlier S001 code lacked the promised bounded multi-output region search. Added sleigh/regions.py: extracts contiguous SSA regions (4/6/8 operations), preserves every output consumed outside the region AND all target coverage roots inside it, searches jointly for shorter value-level programs using a bounded beam, replaces dependencies, schedules within 48 registers, then verifies the full program. Abstract search pruning is heuristic; no global optimality claim. Region count, input-count and time limits bound compute. Ten unit tests now pass; 60 additional randomized region-preservation checks passed. Shared three-output synthetic fixture shrinks five operations to three. This fills the specific missing engine, but the full research roadmap remains incomplete.

S004 real-data pilot launched: 39 distinct stratified puzzles, 3 seconds and up to 30 regions per puzzle, beam 32. Result pending. User reports submitting S001 manually; do not duplicate that submission. Exact Kaggle score/version awaiting verification.

Confirmed Kaggle submission: Mistletoe & Moonlight — S001, version ID 374536181, score 127648, Success. Submitted manually by user; no duplicate submission needed.

S004 pilot completed: 39 puzzles, 1113 multi-output regions, baseline 127648, result 127648, zero savings. Expanded input selection to include useful earlier intermediates. Full 1000-puzzle S004 pass launched with 0.3 sec/puzzle, beam 32 and up to 12 regions/puzzle; checkpoint every puzzle. Results pending. No duplicate Kaggle upload planned unless a real improvement is verified.

## S005 staged foundation measured completion

Official puzzles.csv, practice_puzzles.csv and sample_submission.csv were located and SHA256 fingerprinted. Profiled all 1000 puzzles into experiments/foundation_measured/puzzle_profile.csv. Exactly 40 disjoint high-cost/shared/medium/random pilot puzzles are stored in pilot40.json. All nine beam (32/128/512) × seed (17/43/101) configurations ran from the same control; 1080 connected regions total, 35.237 wall seconds, zero savings. These are bounded 100ms-region pilot runs, not exhaustive proofs. Full 1000-program Python/C++ replay and per-instruction register traces agree on 127648; final_validation.json records this. Raw receipts, ablations, manifest and profiler are checked into experiments/foundation_measured/.

S004 broad Python pass finished: 1000 puzzles, 6657 regions, no savings.

S006 deeper pilot launched on same exact 40-puzzle set, two seeds (43/101), beam 512, connected region sizes 8/12/16, replacement depth up to 15, 500ms per region, 12 regions per trial, 4 CPU workers maximum. Per-puzzle emitted programs and receipts are checkpointed. Result pending. No duplicate submission: S001 at 127648 is already confirmed. 124000–125000 unachieved.

## Final measured state of this execution

- S006 deep connected-region pilot finished: 40 puzzles × 2 seeds, 80 trials, 876 regions, 101.345 seconds, zero savings, 127648.
- Diagnostic: the earlier 2-second S002 joint pilot timed out on 38/39 puzzles. Those negatives are not optimality proofs.
- S007 re-ran 8 diverse puzzles at 25 seconds each, two CPU workers: 6 solved their finite existing-value recipe models to optimality, 2 timed out, none improved emitted programs. Portfolio remains 127648. Full raw report is experiments/foundation_measured/mip_deep_receipt.json.
- Final exported CSV again passed exact 1000-ID/schema/byte/instruction checks and Python/C++ replay with every per-instruction register state compared. See latest_validation.json.
- New code and all measured profiler/pilot/ablation/validation receipts are preserved in this repository; live notebook code and output artifacts saved in private version "Cocoa Comet Foundation and Deep Search".
- No second submission was made because it would duplicate the user's successful 127648 submission (374536181). Original optimizer savings remain zero; the 14-step reduction from 127662 came entirely from public dataset drift.

The foundation engine is implemented and tested, but it did not deliver a competitive score improvement. 124000–125000 was not achieved. The complete research roadmap (beyond the foundation and recorded pilots) is not implemented, nor is global optimality claimed. Do not describe this session as successfully improving the original solver or reaching the user's target.
