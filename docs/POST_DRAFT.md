# Draft post (not published)

**The top of SWE-bench Verified is a tie. We checked.**

We re-scored the public results: 127 submissions on SWE-bench Verified (500 tasks), 83 on Lite (300 tasks). Only 4 of the 126 adjacent places on Verified are statistically separable (paired sign test, p<0.05). The top three share first place: they are #1 in 34%, 34% and 26% of resamples of the task set. On Lite, 1 of 82 adjacent places is separable, and the leader's place ranges from 1 to 4.

Two more things we found in our own runs:
- (Our own setup) A token limit silently turns "model failed" into "not measured": with a 6000-token cap, 65–97% of answers from five reasoning models were cut off. Five of the eight models in our ranking were mostly measuring the cap. We checked 64 public Inspect logs from Epoch AI for the same problem and mostly did not find it (largest share cut by the token limit: 4.2%), so treat it as a warning for low-limit setups, not as a flaw of public leaderboards. What we did find there: on OTIS Mock AIME none of 9 adjacent places can be separated and 36 of 40 tasks are saturated.
- Tests can demand what the task never says. We read three SWE-bench Lite tasks where patches passed the existing tests but failed the task's tests, and in each the test asserts behaviour the issue does not state (an error requested vs a deprecation warning expected; relational printing not mentioned in the issue; a Hold[] wrapper not in the issue). This is three hand-read examples, not a rate: OpenAI's human annotators flagged 68% of all SWE-bench samples for such problems. An LLM judge we built to find them catches 80% of human-flagged tasks but also flags 35% of those humans found clean, so it fails the 70% specificity bar we set in advance; we ship it as an experimental screen.

What this is not: a claim that the rankings are wrong, only that they cannot support the order they show. Limits: one result per task per submission, submissions differ in agent and model, no multiple-comparison correction, one judge model, 36 tasks for the judge check.

Code and data: https://github.com/bnqabnqa/evalaudit (stdlib Python, 17 tests). Interactive table: https://bnqabnqa.github.io/evalaudit/
