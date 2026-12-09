# Our arena: pre-final (8 models, 6000-token cap)

**Verdict: DO_NOT_TRUST**  
95% of rows in one config are unmeasured (cut by the token limit or infrastructure failure)

336 rows, 8 configs, 42 tasks (42 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | openai/gpt-6.1-terra | 81.0% | 66.7%–90.0% | 1–2 | 51% | 0% | 81.0% | $0.010 |
| 2 | openai/gpt-6.2-sol | 81.0% | 66.7%–90.0% | 1–2 | 49% | 0% | 81.0% | $0.011 |
| 3 | qwen/qwen4-max | 52.4% | 37.7%–66.6% | 3–3 | 0% | 33% | 78.6% | $0.034 |
| 4 | moonshotai/kimi-k3.1-pro | 33.3% | 21.0%–48.4% | 4–7 | 0% | 67% | 100.0% | $0.140 |
| 5 | minimax/minimax-m3.1-flash | 28.6% | 17.2%–43.6% | 4–7 | 0% | 71% | 100.0% | $0.011 |
| 6 | deepseek/deepseek-v4.1-flash-1017 | 26.2% | 15.3%–41.1% | 4–7 | 0% | 71% | 91.7% | $0.012 |
| 7 | google/gemini-4-carbon | 26.2% | 15.3%–41.1% | 4–7 | 0% | 74% | 100.0% | $0.407 |
| 8 | tencent/hy4-flash | 4.8% | 1.3%–15.8% | 8–8 | 0% | 95% | 100.0% | $0.034 |

Adjacent ranks separable (p<0.05, paired sign test): 3/7
Minimum detectable paired difference (80% power): ~18.3 pp
Tasks: 7 saturated, 9 floor, 26 informative (62%)
Solved by no config (7): review the task/test for errors before blaming the models

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
