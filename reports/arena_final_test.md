# Our arena: final test (8 models, 6000-token cap)

**Verdict: DO_NOT_TRUST**  
97% of rows in one config are unmeasured (cut by the token limit or infrastructure failure)

792 rows, 8 configs, 33 tasks (33 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | openai/gpt-6.2-sol | 98.0% | 84.7%–99.5% | 1–2 | 78% | 0% | 98.0% | $0.009 |
| 2 | openai/gpt-6.1-terra | 96.0% | 84.7%–99.5% | 1–2 | 22% | 0% | 96.0% | $0.008 |
| 3 | qwen/qwen4-max | 62.6% | 46.6%–77.8% | 3–3 | 0% | 33% | 93.9% | $0.027 |
| 4 | moonshotai/kimi-k3.1-pro | 35.4% | 22.2%–53.4% | 4–5 | 0% | 65% | 100.0% | $0.134 |
| 5 | google/gemini-4-carbon | 26.3% | 15.1%–44.2% | 4–7 | 0% | 73% | 96.3% | $0.413 |
| 6 | minimax/minimax-m3.1-flash | 20.2% | 10.7%–37.8% | 5–7 | 0% | 79% | 95.2% | $0.017 |
| 7 | deepseek/deepseek-v4.1-flash-1017 | 18.2% | 8.6%–34.4% | 5–7 | 0% | 81% | 94.7% | $0.016 |
| 8 | tencent/hy4-flash | 3.0% | 0.5%–15.3% | 8–8 | 0% | 97% | 100.0% | $0.056 |

Adjacent ranks separable (p<0.05, paired sign test): 3/7
Minimum detectable paired difference (80% power): ~29.1 pp
Tasks: 1 saturated, 1 floor, 31 informative (94%)

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
