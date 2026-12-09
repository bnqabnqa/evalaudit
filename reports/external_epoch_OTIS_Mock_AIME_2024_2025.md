# Epoch logs: OTIS Mock AIME (10 models)

**Verdict: CAUTION**  
only 0% of adjacent ranks in the top 5 are separable; only 10% of tasks are informative

2352 rows, 10 configs, 45 tasks (40 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | gemini-3.1-pro-preview | 100.0% | 91.2%–100.0% | 1–4 | 60% | 0% | 100.0% | n/a |
| 2 | claude-opus-4-6_64K | 99.7% | 91.2%–100.0% | 1–5 | 14% | 0% | 99.7% | n/a |
| 3 | gpt-5.4-2026-03-05_xhigh | 99.7% | 91.2%–100.0% | 1–5 | 13% | 0% | 99.7% | n/a |
| 4 | claude-opus-4-6_32K | 99.4% | 91.2%–100.0% | 1–5 | 3% | 0% | 99.4% | n/a |
| 5 | openai/gpt-oss-120b_high | 96.2% | 83.5%–98.6% | 1–9 | 4% | 0% | 96.2% | n/a |
| 6 | deepseek-reasoner | 95.3% | 83.5%–98.6% | 5–9 | 0% | 0% | 95.6% | n/a |
| 7 | Qwen3-235B-A22B-Thinking-2507 | 95.0% | 83.5%–98.6% | 1–10 | 5% | 0% | 95.0% | n/a |
| 8 | claude-sonnet-4-6_32K | 93.4% | 80.1%–97.4% | 5–10 | 0% | 1% | 94.3% | n/a |
| 9 | glm-4.7 | 92.5% | 80.1%–97.4% | 6–10 | 0% | 0% | 92.5% | n/a |
| 10 | glm-5 | 90.0% | 76.9%–96.0% | 5–10 | 1% | 0% | 90.0% | n/a |
Coverage: configs ran different task sets; compared on the 40 common tasks (5 tasks dropped; per-config counts: Qwen3-235B-A22B-Thinking-2507=45, claude-opus-4-6_32K=45, claude-opus-4-6_64K=45, claude-sonnet-4-6_32K=45, deepseek-reasoner=45, gemini-3.1-pro-preview=43...)

Adjacent ranks separable (p<0.05, paired sign test): 0/9
Minimum detectable paired difference (80% power): ~10.5 pp
Tasks: 36 saturated, 0 floor, 4 informative (10%)
Tasks where stronger configs do worse than weaker ones (1, r<-0.1): possible oracle/task defect, review first: 2024-Mock-AIME-Problem-15

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
