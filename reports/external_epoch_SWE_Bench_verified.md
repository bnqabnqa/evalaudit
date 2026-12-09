# Epoch logs: SWE-bench Verified (7 models readable of 30)

**Verdict: CAUTION**  
only 25% of adjacent ranks in the top 5 are separable; only 16% of tasks are informative

3386 rows, 7 configs, 484 tasks (482 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | claude-opus-4-7_max | 83.6% | 80.0%–86.6% | 1–1 | 99% | 0% | 83.6% | n/a |
| 2 | gemini-3.5-flash_high | 79.7% | 75.8%–83.0% | 2–5 | 1% | 0% | 79.7% | n/a |
| 3 | glm-5.2_max | 78.6% | 74.8%–82.1% | 2–6 | 0% | 0% | 78.6% | n/a |
| 4 | deepseek-v4-pro_max | 77.8% | 73.9%–81.3% | 2–6 | 0% | 0% | 77.8% | n/a |
| 5 | qwen3.7-max | 77.6% | 73.7%–81.1% | 2–6 | 0% | 0% | 77.6% | n/a |
| 6 | kimi-k2.6 | 76.8% | 72.8%–80.3% | 3–6 | 0% | 0% | 76.8% | n/a |
| 7 | qwen3.6-plus | 58.1% | 53.6%–62.4% | 7–7 | 0% | 0% | 58.1% | n/a |
Coverage: configs ran different task sets; compared on the 482 common tasks (2 tasks dropped; per-config counts: claude-opus-4-7_max=484, deepseek-v4-pro_max=483, gemini-3.5-flash_high=484, glm-5.2_max=483, kimi-k2.6=484, qwen3.6-plus=484...)

Adjacent ranks separable (p<0.05, paired sign test): 2/6
Minimum detectable paired difference (80% power): ~4.3 pp
Tasks: 337 saturated, 69 floor, 76 informative (16%)
Tasks where stronger configs do worse than weaker ones (26, r<-0.1): possible oracle/task defect, review first: sympy__sympy-19495, sympy__sympy-23950, sympy__sympy-13798, sympy__sympy-17318, django__django-11532, scikit-learn__scikit-learn-14710, django__django-13012, django__django-15127
Solved by no config (46): review the task/test for errors before blaming the models

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
