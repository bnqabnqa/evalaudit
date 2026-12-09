# Oracle check (LLM, EXPERIMENTAL): does the hidden test demand what the task text does not say? (09.12.2026)
> This judge failed its pre-registered validation (specificity 0.65 < 0.70, see ../validation/RESULT.md). Numbers below describe one small sample and must not be read as a rate of broken tasks.
Judge: openai/gpt-6.1-terra, issue + hidden test patch, one JSON verdict per task, temperature 0, 40 SWE-bench Lite tasks (36 scored), cost $0.08. Code: oraclecheck.py; data: data/oraclecheck_q2.jsonl.

| | tasks | patches passing all tests |
|---|---|---|
| judged "underspecified" | 15 of 36 scored | 47% |
| judged "determined" | 21 of 36 scored | 85% |

- All 9 tasks where a patch passed the existing tests but failed the task's tests were judged "underspecified" (9/9). Of the other 27 scored tasks, 6 were (22%). In the "determined" tasks there are 0 such patches.
- The judge's labels agree with my manual reading on the 3 tasks I read before running it (django-11905, sympy-11400, sympy-12171). I had not tuned the prompt on them; this is 3 labels, not a validation set.
- Limits: the judge sees the test patch, which a real engineer would not; 18 of 40 flagged overall is probably too high a flag rate; one judge model; 36 tasks; no human-labelled test set. Treat as a triage signal, not a verdict.


**Update (validation):** on 200 SWE-bench tasks with independent human labels the judge has sensitivity 0.80 and specificity 0.65 (kappa 0.45) and fails the pre-registered specificity bar of 0.70; the over-flagging noted above is real. Details: `validation/RESULT.md`.
