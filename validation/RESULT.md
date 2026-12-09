# Result of the pre-registered validation (09.12.2026)
Judge: openai/gpt-6.1-terra, unchanged prompt, 200 tasks (100 human-positive, 100 human-negative, seed 11), cost ≈ $0.35. Raw output: `judge_terra.jsonl`; human labels of the sample: `sample_human_labels.csv`; computation: `analyze.py` → `result.txt`.

| | value | 95% interval |
|---|---|---|
| Sensitivity (human-positive tasks flagged) | 80/100 = 0.80 | 0.71–0.87 |
| Specificity (human-negative tasks left "determined") | 65/100 = 0.65 | 0.55–0.74 |
| Accuracy / Cohen's kappa | 0.72 / 0.45 | |
| Sensitivity by human severity | 46/58 at severity 2, 34/42 at severity 3 | |

**Verdict under the pre-registered rule (sensitivity ≥ 0.60 and specificity ≥ 0.70): FAIL**, on specificity (0.65; the interval reaches 0.74, so a pass is not excluded). We did not retune the prompt on this sample.

What it means: the judge is a sensitive but over-eager screen. It misses 1 in 5 human-flagged tasks and flags 35 of 100 tasks the annotators found clean. At the natural prevalence in the annotated set (68% human-positive) a flag is right about 83% of the time and a "determined" is right about 60% of the time (computed from the rates above, not measured). Use it to choose tasks for human review, not to decide that a task is broken.

Caveats: the reference is a max over three annotators (OpenAI calls the filtering overzealous), annotators saw the gold patch and the repo while the judge did not, one judge model, one sample. For our 9 "subtle failure" tasks the human labels flag 7 (filter_out) and not 2 (django-12308, django-11815); that is close to the 68% base rate, so the human labels neither confirm nor contradict the earlier claim that these failures sit in underspecified tasks.
