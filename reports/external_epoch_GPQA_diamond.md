# Epoch logs: GPQA diamond (10 models)

**Verdict: CAUTION**  
only 25% of adjacent ranks in the top 5 are separable

10792 rows, 10 configs, 198 tasks (195 common).

| # | config | score | 95% CI | rank interval | P(rank 1) | unmeasured (cut / infra failure) | pass among not cut | cost/solved |
|---|---|---|---|---|---|---|---|---|
| 1 | gemini-3.1-pro-preview | 94.9% | 90.8%–97.2% | 1–2 | 84% | 0% | 95.3% | n/a |
| 2 | gpt-5.4-2026-03-05_xhigh | 93.6% | 88.9%–96.1% | 1–2 | 16% | 0% | 93.8% | n/a |
| 3 | claude-opus-4-6_32K | 90.4% | 85.3%–93.7% | 3–4 | 0% | 0% | 90.4% | n/a |
| 4 | claude-opus-4-6_64K | 88.7% | 83.5%–92.4% | 3–6 | 0% | 0% | 88.6% | n/a |
| 5 | glm-5 | 88.2% | 82.9%–92.0% | 3–7 | 0% | 0% | 88.2% | n/a |
| 6 | claude-sonnet-4-6_32K | 87.6% | 82.3%–91.6% | 4–7 | 0% | 0% | 87.6% | n/a |
| 7 | deepseek-reasoner | 83.9% | 78.3%–88.6% | 6–9 | 0% | 0% | 84.0% | n/a |
| 8 | glm-4.7 | 83.8% | 78.3%–88.6% | 6–9 | 0% | 0% | 84.0% | n/a |
| 9 | Qwen3-235B-A22B-Thinking-2507 | 80.8% | 74.9%–85.9% | 8–9 | 0% | 0% | 80.8% | n/a |
| 10 | openai/gpt-oss-120b_high | 76.7% | 70.5%–82.3% | 10–10 | 0% | 0% | 76.7% | n/a |
Coverage: configs ran different task sets; compared on the 195 common tasks (3 tasks dropped; per-config counts: Qwen3-235B-A22B-Thinking-2507=198, claude-opus-4-6_32K=198, claude-opus-4-6_64K=198, claude-sonnet-4-6_32K=198, deepseek-reasoner=198, gemini-3.1-pro-preview=197...)

Adjacent ranks separable (p<0.05, paired sign test): 3/9
Minimum detectable paired difference (80% power): ~8.2 pp
Tasks: 148 saturated, 6 floor, 41 informative (21%)
Tasks where stronger configs do worse than weaker ones (9, r<-0.1): possible oracle/task defect, review first: recUOePh79cp4T2Bg, reczjcMtrB1YGS2fO, recQiWOxhkXRz9NVE, rec9ubQihAh6g9bft, recw4rROcnHKNZhtK, recRhwQwHijW0gCLo, recgM7o1tcc7tP778, recVEXvhYxAhELVqB
Solved by no config (2): review the task/test for errors before blaming the models

Verdict rules:
- DO_NOT_TRUST: any config has >=20% unmeasured rows (cut by the token limit or infrastructure failure), or fewer than 15 tasks, or fewer than 2 configs
- CAUTION: any config has 5-20% unmeasured rows, or <50% of adjacent ranks among the top 5 are statistically separable, or <20% of tasks are informative (solved by some configs, not all/none)
- OK: none of the above
