# evalaudit: can you trust an agent evaluation?

Reads the results of an evaluation run (one row = task × configuration × repeat) and returns **OK / CAUTION / DO_NOT_TRUST** under fixed, printed rules. Pure Python standard library. Russian version: [README_ru.md](README_ru.md).

**Status (v0.2):** the statistical and "unmeasured row" checks are tested and reproducible on our data and on public SWE-bench lists. The LLM oracle check (`oraclecheck.py`) is **experimental**: it failed its pre-registered validation (see below). No external user has run the tool yet. On other people's logs (Epoch AI, 64 Inspect logs) token-limit truncation was small (≤4.2% per model); the tool's findings there are saturation, non-separable places, coverage gaps and flagged tasks (`validation/EXTERNAL_RESULT.md`).

**Honest leaderboard:** `docs/index.html` (SWE-bench Verified and Lite re-scored with intervals). Live page: https://bnqabnqa.github.io/evalaudit/

## Install
```
pip install git+https://github.com/bnqabnqa/evalaudit      # Python >=3.9, no dependencies
pip install "evalaudit[inspect] @ git+https://github.com/bnqabnqa/evalaudit"   # to read Inspect .eval files
```
Not on PyPI yet.

## Use
```
evalaudit logs/run.json                                  # format auto-detected
evalaudit a/results.json b/results.json                  # SWE-bench reports, one config per file
evalaudit run.jsonl --max-tokens 6000 --map task=instance_id config=model passed=resolved ct=completion_tokens
evalaudit logs/*.eval --fail-on DO_NOT_TRUST             # exit code 1 for CI
```
Exit code 1 with `--fail-on` when the verdict is at least that bad. `--json` prints the full result.

### Supported formats
| Format | Reads | What it can and cannot check |
|---|---|---|
| `inspect` | Inspect AI `.json` logs, and `.eval` with `inspect-ai` installed (tested on real logs from inspect-ai 0.3.296) | task/sample id, epoch, first score (or `--scorer`), `C`/1/True = pass; `stop_reason` `max_tokens`/`model_length` and sample errors = unmeasured; `output_tokens` |
| `swebench` | harness `results.json` (`resolved_ids`, `submitted_ids`, `infra_failure_ids`) and SWE-bench/experiments `results.json` (`resolved`) | infra failures = unmeasured; no tokens in either format; for the experiments format pass `--tasks ids.json` for the full task list |
| `openai-evals` | event JSONL (`match` events: `sample_id`, `data.correct`) | no truncation info is recorded; run name from the `spec` line |
| `lm-eval` | `samples_<task>_<date>.jsonl` (`doc_id`, metric columns) | `--metric` (default: first of acc, exact_match, pass@1, ...); no truncation info; config from the folder name or `--config` |
| `generic` | JSONL/CSV with `task`, `config`, `passed` and optional `rep`, `completion_tokens`, `max_tokens`, `cost`, `unmeasured` | everything |
Fixtures: `tests/fixtures/inspect` are real logs; the swebench/openai/lm-eval fixtures are built from the source schemas, not captured from real runs.

### In CI (GitHub Actions)
```yaml
- uses: bnqabnqa/evalaudit@main
  with: { paths: "logs/*.json", format: inspect, fail-on: DO_NOT_TRUST }
```
The report is written to the job summary. Self-tested on GitHub (workflow `action-selftest`): passes when the verdict is below `fail-on` and fails when it is not. Unit tests run on Python 3.10 and 3.12 (and were run locally on 3.9).

Tests: `pip install pytest && python -m pytest tests` (17 tests; one needs `inspect-ai`, without it 16 pass and 1 is skipped).

## Checks
1. **Unmeasured rows**: a row cut by the token limit (completion_tokens ≥ limit, or Inspect `max_tokens`/`model_length`), a sample error, or an infrastructure failure is "not measured", not "failed"; the report also shows pass rate among measured rows.
2. **Noise**: 95% interval, paired sign test between adjacent places, place interval and P(#1) by task bootstrap (2000 resamples, random tie-breaking).
3. **Minimum detectable paired difference** (80% power) from the discordance of the top places.
4. **Ceiling/floor**: share of tasks solved by all, by none, and informative ones.
5. **Solved by nobody**: candidates for a broken task or test.
6. **Negative discrimination**: tasks where stronger configurations do worse than weaker ones (needs ≥4 configs; noisy with few).
7. **Cost per solved task.**
8. **Coverage**: configurations that ran different task sets are compared on the common tasks only, and the report says how many tasks were dropped.
9. Experimental, `oraclecheck.py`: an LLM judge asks whether the hidden test demands behaviour the task text does not determine. Screen for human review only (see Validation).

## Results (`reports/`)
| Run | Verdict | Main finding |
|---|---|---|
| Our arena, 8 models, 6000-token cap | DO_NOT_TRUST | 65–97% of answers cut for five models; 3 of 7 adjacent places separable |
| Our arena, pre-final | DO_NOT_TRUST | 95% cut for one model; 7 tasks solved by none |
| SWE-bench Lite subset, 4 models, 16000-token cap | CAUTION | Qwen cut in 19% of rows; 0 of 3 adjacent places separable |
| SWE-bench Lite, public, 83 submissions | CAUTION | 1 of 82 adjacent places separable; leader is #1 in 47% of resamples (place 1–4) |
| SWE-bench Verified, public, 127 submissions | CAUTION | 4 of 126 adjacent places separable; the top three are #1 in 34%, 34%, 26% |
| Epoch AI logs: OTIS Mock AIME, 10 models | CAUTION | 0 of 9 adjacent places separable; 36 of 40 tasks saturated; max 4.2% unmeasured |
| Epoch AI logs: GPQA diamond, 10 models | CAUTION | 3 of 9 adjacent places separable; 0% unmeasured; 9 tasks flagged for review |
| Epoch AI logs: SWE-bench Verified, 7 of 30 readable | CAUTION | 0% unmeasured; 46 tasks solved by none; top model separable |

## Test on other people's logs
Pre-registered (`validation/EXTERNAL_PREREG.md`): do public logs contain material unmeasured rows? We read 64 Inspect `.eval` logs from the Epoch AI Benchmarking Hub (only 4% of its links are downloadable). Result: **mixed, leaning no**: no model had ≥5% rows cut by the token limit (max 4.2% on OTIS Mock AIME, 0% on GPQA diamond and the 7 readable SWE-bench Verified logs). So truncation is a real risk for low-limit setups (our own: 65–97%), not a shown problem of public evaluations. What the tool did find in those logs: places that cannot be separated (OTIS 0/9 adjacent pairs, GPQA 3/9), saturated banks (OTIS 36 of 40 tasks), runs on different task sets, and tasks flagged for review. Details and limits: `validation/EXTERNAL_RESULT.md`.

## Validation of the experimental oracle check
Judge (gpt-6.1-terra) vs OpenAI's human annotations of 200 SWE-bench tasks (pre-registered in `validation/PREREG.md`, results in `validation/RESULT.md`): sensitivity 0.80, specificity 0.65, kappa 0.45. It fails the pre-registered bar (specificity ≥ 0.70): it over-flags (35 of 100 tasks humans found clean). Use it to pick tasks for a person to read, not to declare a task broken.
On our 36 scored SWE-bench Lite tasks it flagged all 9 tasks where a patch passed the existing tests but failed the task's tests (and 6 of 27 others); patches pass 47% on flagged and 85% on unflagged tasks. The human labels flag 7 of those 9 tasks, close to the 68% they flag overall, so this does not show that failures concentrate there. Three of the nine we read by hand: the test asserts behaviour the issue never states (`reports/oraclecheck_q2.md`).

## Limits
- Public rankings give one result per task per submission; run-to-run variance is not included, so real uncertainty is larger. Submissions differ in agent, model and attempts.
- Paired tests are not corrected for multiple comparisons; tasks are treated as independent.
- No token logs exist for the public rankings, so the truncation and cost checks ran only on our own data.
- Ceiling/floor on a public list with dozens of weak submissions overstates the floor; use it on comparable configurations.
- Verdict thresholds (5% / 20% cut rows, 50% separable pairs, 20% informative tasks) are our choice, not a standard.
- Oracle check: see Validation above; one judge model, sees the tests (an engineer would not), over-flags.
- `make_data.py` rebuilds the datasets from the author's local runs; the files in `data/` are the result. `data/oraclecheck_q2_input.jsonl` is text from SWE-bench Lite (MIT).

## License
MIT
