# Pre-registration: does evalaudit find problems in other people's evaluation logs? (09.12.2026, written before downloading any log)

**Question.** Do public evaluation logs produced by other teams contain "unmeasured" rows (answer cut by the token limit, or sample error) at a level that changes a ranking? Our own runs had 65–97%; if public logs from competent teams have ~0%, the headline claim of the tool is weak.

**Source A: Epoch AI Benchmarking Hub.** Public Inspect `.eval` logs listed in https://epoch.ai/data/benchmarks.csv (column `logs`; 1,589 runs on GPQA diamond, OTIS Mock AIME, MATH level 5, Chess Puzzles, SimpleQA Verified, FrontierMath, SWE-bench Verified, ...). 
**Selection (fixed now):** benchmarks GPQA diamond, OTIS Mock AIME 2024-2025, MATH level 5. For each, up to 25 distinct models, the run with the latest `started_at` per model; random seed 11 if more than 25. Download size cap 150 MB per log, otherwise skip and record the skip.
**Further sources** (searched only if A is done and time allows; each needs its own definition before use): AISI inference-scaling logs (HF bucket ai-safety-institute/2026-inference-scaling-paper); SWE-bench bash-only trajectories (exit status and cost limits); Terminal-Bench submissions (failure modes).

**Definition of unmeasured (Inspect).** sample `stop_reason` in {max_tokens, model_length} or sample has an `error`. No other criterion.

**Outcome measures.** Per benchmark: share of unmeasured rows per model (max, median), number of models with ≥5%; verdict from evalaudit; number of adjacent places separable. Also, for models with ≥5% unmeasured: pass rate raw vs among measured rows.

**Success rule (fixed now).** The claim "public logs contain material unmeasured rows" is supported if, in at least 2 of the 3 benchmarks, at least 3 models have ≥5% unmeasured rows. It is refuted if in at least 2 of the 3 benchmarks no model exceeds 2%. Anything in between is reported as mixed.
**If refuted:** we say so in the README and post, and move the product claim to the statistical checks only.

**Known weaknesses.** One organisation's logs (Epoch), run by one harness with its own token limits; a model's stop reason may be reported inconsistently by providers; "cut by max_tokens" may be intended (a limit chosen deliberately) rather than a defect. We count it as "unmeasured" regardless, and we say so.

## Amendment 1 (written after the access check, before any log content was read)
Only 66 of the 1,589 Epoch log URLs are downloadable (the rest answer HTTP 403; of our 75 pre-selected runs 1 was downloadable). The selection is therefore replaced by: **all downloadable runs**, one per (benchmark, model) with the latest `started_at`, for every benchmark with at least 8 downloadable models: GPQA diamond (10), OTIS Mock AIME 2024-2025 (10), SWE-Bench verified (32), plus FrontierMath public (7 + 7 are below 8 and are reported separately without entering the rule). MATH level 5 has no downloadable logs and drops out. Definitions of "unmeasured" and the outcome measures are unchanged. The success rule is applied over the three benchmarks above: supported if in ≥2 of the 3 at least 3 models have ≥5% unmeasured rows; refuted if in ≥2 of the 3 no model exceeds 2%; otherwise mixed. Additional caveat: the 4% of logs that are downloadable may not be a random subset.
