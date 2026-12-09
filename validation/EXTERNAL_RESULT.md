# Result: evalaudit on other people's logs (Epoch AI Benchmarking Hub, Inspect `.eval`), 09.12.2026
Pre-registration: `EXTERNAL_PREREG.md` (+ Amendment 1, written before any log was read). Code: `external_epoch.py`; per-log numbers: `data/external/epoch_summary.json`; reports: `reports/external_epoch_*.md`.

## What could be tested
Only 66 of 1,589 Epoch log links are downloadable (HTTP 403 otherwise). 64 runs were downloaded; 23 SWE-bench Verified logs (0.17–2 GB) exceeded the pre-registered size cap and were skipped. Readable: GPQA diamond 10 models, OTIS Mock AIME 10, SWE-bench Verified 7, FrontierMath 7+7 (tiny, reported only). Models with ≥8 readable logs, hence eligible for the rule: GPQA and OTIS (2 benchmarks, not 3).

## Unmeasured rows (stop_reason max_tokens / model_length, or sample error), all rows per model — the pre-registered measure
| Benchmark | models | models ≥5% | models >2% | max |
|---|---|---|---|---|
| GPQA diamond (10,792 samples) | 10 | 0 | 0 | 0.0% |
| OTIS Mock AIME (2,352 samples) | 10 | 0 | 3 (claude-sonnet-4-6_32K 4.2%, deepseek-reasoner 3.7%, claude-opus-4-6_32K 2.5%) | 4.2% |
| SWE-bench Verified (3,386 samples, 7 readable) | 7 | 0 | 0 | 0.0% |

## Verdict under the pre-registered rule
"Supported" required ≥3 models at ≥5% in ≥2 benchmarks: **not met** (no model reaches 5% anywhere). "Refuted" required no model above 2% in ≥2 of the 3: met by GPQA, not by OTIS, and by SWE-bench only if its 7 readable models are counted (it was below the 8-model eligibility threshold). By the letter: **mixed**; by substance: **token-limit truncation is small in these public logs (≤4.2%)**. On the common-task basis the largest share drops to ≈1%, because the tasks some models did not finish are the ones missing from the comparison.

**Consequence.** The truncation finding is a warning for setups with low token limits (our own 6000-token runs: 65–97% cut), not a demonstrated general problem of public evaluations. We do not claim otherwise.

## What the tool did find in these logs (tool output, not independently verified)
- OTIS Mock AIME: 0 of 9 adjacent places separable; 36 of 40 common tasks are saturated (solved by almost all models), 4 informative; the top four share a 91–100% interval. Five of 45 tasks were not run by every model.
- GPQA diamond: 3 of 9 adjacent places separable; 21% of tasks informative; 9 tasks where stronger models do worse than weaker ones and 2 solved by no model (candidates for label errors; not checked).
- SWE-bench Verified (7 readable models): 46 tasks solved by none, 26 tasks with negative discrimination (candidates; not checked); the top model is #1 in 99% of resamples against the other six, which does separate it.

## Limits
One source, one harness; the downloadable 4% of Epoch logs may not be representative; SWE-bench Verified is under-sampled because of the size cap; "cut by max_tokens" may be deliberate; Epoch logs do not record a configured `max_tokens`.
