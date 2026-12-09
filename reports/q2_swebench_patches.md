# SWE-bench Lite subset, 4 models, 16000-token cap

**Verdict: CAUTION**  
19% of rows in one config are unmeasured (cut by the token limit or infrastructure failure); only 0% of adjacent ranks in the top 5 are separable

144 rows, 4 configs, 36 tasks (36 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | sol | 75.0% | 58.9%–86.2% | 1–4 | 67% | 0% | 75.0% | $0.031 |
| 2 | kimi | 69.4% | 53.1%–82.0% | 1–4 | 21% | 0% | 69.4% | $0.029 |
| 3 | qwen | 66.7% | 50.3%–79.8% | 1–4 | 8% | 19% | 82.8% | $0.046 |
| 4 | terra | 63.9% | 47.6%–77.5% | 1–4 | 5% | 0% | 63.9% | $0.029 |

Adjacent ranks separable (p<0.05, paired sign test): 0/3
Minimum detectable paired difference (80% power): ~21.1 pp
Tasks: 17 saturated, 5 floor, 14 informative (39%)
Tasks where stronger configs do worse than weaker ones (6, r<-0.1): possible oracle/task defect, review first: django__django-11815, sympy__sympy-12236, sympy__sympy-12419, django__django-15789, django__django-12747, django__django-14997
Solved by no config (5): review the task/test for errors before blaming the models

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
