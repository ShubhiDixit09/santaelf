# SLEIGH master plan — 27 November 2026

## Objective and evidence
Minimize total instruction count over 1,000 independent puzzles. Forty-eight registers, positive integers, exact division, per-puzzle value limit <= 10^18. Each target must appear once; it need not remain live. No public/private split. Any invalid program rejects the submission. See official rules and data: https://www.kaggle.com/competitions/santa-2026/ . Submission cells are JSON instruction arrays; CSV columns id,program.

Observed best Shubhi submission: 127,662. Observed leader: 124,386. Gap: 3,276 instructions (2.57%, 3.276 per puzzle). Snapshot only; rankings change. Future reductions are hypotheses, not promises.

## Architecture
Verified input program portfolio -> SSA dependency graphs -> puzzle profiler -> alternative recipe search / multi-output exact rewriting / graph destroy-repair -> register-aware scheduling -> independent verification -> persistent per-puzzle shortest-program bank.

Maintain structurally diverse alternative graphs as well as shortest incumbents. Cross-program recipe combination should operate within each puzzle and preserve arithmetic/provenance. Use existing starting values only: no free constants, shifts, copies, negative intermediates or nonexact division. A graph with fewer nodes is not necessarily a shorter schedulable register program.

## Staged execution
0. Recover puzzles.csv, practice_puzzles.csv, sample_submission.csv and versioned 127662 baseline. Verify source licenses; hash every imported file. Merge only independently valid full candidate programs per puzzle.
1. Python arbitrary-precision reference replay and independent C++ uint64 / unsigned __int128 replay. Test undefined registers, indices, positivity, overflow, exact division, overlapping sources/destination, repeated sources, target coverage, IDs, byte/instruction limits. Reproduce 127662 before claiming improvements.
2. Profile each puzzle: target count, initially covered targets, program cost, GCD/factor/difference links, repeated values, graph cone costs and live pressure. Infer structure; scored generator-family labels are not provided. Missing target count is a loose lower bound, not an achievable target.
3. SSA graph extraction, safe dead-code removal, duplicate value alternatives, graph scheduling. Preserve target occurrence roots even when targets are not used downstream.
4. Exact local rewrite search: connected regions of 3/5/8 operations; preserve all boundary outputs AND targets produced inside the region. Search shorter replacements. Start depth 1, then depth 2–4 using backward goal decomposition and bounded beams 32/128/512. Revalidate full emitted program. Pilot 40 stratified puzzles, seeds 17/43/101; measure saved instructions per CPU second. Parameters are starting choices.
5. Shared intermediate mining from GCDs, differences, ratios, divisors, shared offsets, powers and affine relationships. Rank net downstream savings minus construction and register pressure. Include two-level intermediate utility. Rebuild related targets jointly.
6. Expand graph LNS: remove expensive cones, connected random regions, low-reuse nodes, high-pressure nodes and related target clusters. Repair with backward/forward search and recipe banks. Preserve best valid incumbent even when exploratory states are worse.
7. Full-scale passes: 1–3 sec fast, 10–30 sec medium, 60–180 sec deep per selected puzzle. Allocate adaptively by observed return; puzzle-level CPU parallelism. Persist checkpoints atomically and support resume.
8. Export exactly 1000 unique scored IDs, compare two verifiers, check exact score, CSV round trip and byte limits. Submit only a measured improvement, record Kaggle receipt/version, keep notebook private.

## Math recipe engines
Factorization: small trial factors, deterministic 64-bit primality, Pollard-Rho and divisor enumeration. Near factors t=ab+r or ab-r. Mixed radix t=qB+r with constructed/available B (not free). Signed-digit and near-power construction. Exact quotient t=v/d within limit. Reuse previously covered targets, optimize target order jointly. All recipe costs include construction of operands and any necessary recomputation.

## Scheduling
Track remaining dependency uses and last uses, overwrite dead operand registers legally, try several dependency-respecting orders. Reject or explicitly cost recomputation if >48 registers are needed. Ordinary tree-expression costs cannot accurately value shared DAGs. Global equality rewriting must check positive intermediate values and value bounds.

## Roadmap
S001 foundation + bounded rewrites; S002 shared intermediate discovery; S003 cross-program recipes; S004 structure-specific solvers; S005 graph LNS; S006 adaptive stochastic search; S007 exact restricted scheduling; S008 restricted hypergraph CP-SAT/ILP; S009 target-order search; S010 persistent portfolio.

Use C++20 for performance after profiling Python prototype. GPU training/RL is not initial priority. Avoid unbounded exhaustive or global nonlinear SMT search. Audit heuristic pruning separately from sound bounds. Log ablations against actual input bank, not a stale historical baseline.

## Research and transfer limits
- Schkufza, Sharma, Aiken, Stochastic Superoptimization: https://arxiv.org/abs/1211.0557 . Search architecture transfers; processor cost model differs.
- Voronenko and Puschel, Multiplierless Multiple Constant Multiplication: https://spiral.ece.cmu.edu/pub-spiral/abstract.jsp?id=28 . Share intermediates, but shifts are not free in Santa and multiplication/division are allowed.
- Shaw, Large Neighborhood Search: https://doi.org/10.1007/3-540-49481-2_30 . Destroy/repair methodology, not Santa-specific evidence.
- Willsey et al., egg: https://doi.org/10.1145/3815481 . Equality alternatives useful; bounded positive integer legality and shared DAG extraction need custom handling.
- Addition-multiplication chains: https://oeis.org/A230697 . Single-target monotone formulations do not fully model Santa.

## Milestones, not predictions
127550 minimal progress; 127000 solid first objective; 126500 strong; 126150 ambitious; 125000 highly competitive; 124386 matches observed leader. Do not predict rank from stale snapshot. No achieved improvement until measured on complete competition data.
