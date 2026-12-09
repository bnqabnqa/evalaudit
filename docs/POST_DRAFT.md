# Draft post (not published)

**The top of SWE-bench Verified is a tie. We checked.**

We re-scored the public results: 127 submissions on SWE-bench Verified (500 tasks), 83 on Lite (300 tasks). Only 4 of the 126 adjacent places on Verified are statistically separable (paired sign test, p<0.05). The top three share first place: they are #1 in 34%, 34% and 26% of resamples of the task set. On Lite, 1 of 82 adjacent places is separable, and the leader's place ranges from 1 to 4.

Two more things we found in our own runs:
- A token limit silently turns "model failed" into "not measured": with a 6000-token cap, 65–97% of answers from five reasoning models were cut off. Five of the eight models in our ranking were mostly measuring the cap.
- Tests can demand what the task never says. On 9 SWE-bench Lite tasks where a patch passed the existing tests but failed the task's tests, an LLM judge marked all 9 as underspecified; on the 27 other scored tasks it flagged 6. We read three of them by hand and agree (an error requested vs a deprecation warning expected; relational printing not mentioned in the issue; a Hold[] wrapper not in the issue). We then checked the judge against OpenAI's human annotations of 200 SWE-bench tasks: it catches 80% of the tasks humans flagged but also flags 35% of those humans found clean (agreement kappa 0.45). That is below the 70% specificity bar we set in advance, so treat it as a screen, not a verdict.

What this is not: a claim that the rankings are wrong, only that they cannot support the order they show. Limits: one result per task per submission, submissions differ in agent and model, no multiple-comparison correction, one judge model, 36 tasks for the judge check.

Code and data: evalaudit (stdlib Python, 9 tests). Interactive table: site/index.html.
