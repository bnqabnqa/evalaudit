# Pre-registration: validating the oracle-check judge against independent human labels (09.12.2026, written before running)

**Question.** Does `oraclecheck.py` (LLM judge: "does the hidden test demand behaviour the issue text does not determine?") agree with independent human labels?

**Human labels.** OpenAI's SWE-bench Verified annotation campaign: 1,699 SWE-bench test samples, 3 professional annotators each, severity 0–3 on (a) `underspecified` issue and (b) `false_negative` tests (tests may reject valid solutions); ensembled by the maximum. File `ensembled_annotations_public.csv`; the original OpenAI URL no longer resolves, we use the research mirror pinned in github.com/mnkprs/fairtask (SHA-256 d2743650...827c, 1,699 rows). Task text and tests: princeton-nlp/SWE-bench test split.

**Definitions.** Human-positive = `underspecified` ≥ 2 OR `false_negative` ≥ 2. Human-negative = `filter_out` == False (annotators found nothing wrong). Tasks in neither group (flagged only for "other major issues") are excluded.

**Sample.** 100 human-positive + 100 human-negative, random seed 11, balanced so both rates have similar precision.

**Judge.** Exactly the prompt and model used earlier (openai/gpt-6.1-terra, temperature 0, issue ≤6000 chars and test patch ≤7000 chars). No prompt changes after seeing results.

**Metrics.** Sensitivity = share of human-positive tasks the judge marks "underspecified". Specificity = share of human-negative tasks marked "determined". Cohen's kappa. Wilson 95% intervals.

**Decision rule (fixed now).**
- Usable for triage: sensitivity ≥ 0.60 AND specificity ≥ 0.70.
- Otherwise: report as not validated and say so in the README and the post; do not retune on this sample.

**Known weaknesses of the reference.** Humans took the maximum over three annotators, so 68% of all samples are flagged (OpenAI calls this overzealous); humans saw the gold patch and the codebase, the judge sees only issue and test patch.
