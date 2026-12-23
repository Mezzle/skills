---
name: council
description: Trigger this if the user says 'council'.
metadata:
  requires: cross-lab review-loop
---

# Council

Bring in three delegates to help with the user's request, usually for review
or feedback. Use one strong model from each of three different model makers,
the author's included. Two members can share a route: GPT and Gemini can both
run through Copilot.

Pick and run them with the `cross-lab` skill, spreading the work. Members the
user names come first, then the `council` config list, which holds all three.
The ranking fills any seat left: the author's lab, then the other labs with
the best ranked models. The review rules come from the `review-loop` skill. If
either skill is not installed, stop and name it.

Rank members before checking retention consent, then ask for any that is
missing. If it is declined or unavailable, even for a named or configured
member, use that maker's best pick among the models that need none, and
report the fallback. This overrides what `cross-lab` does without consent.

Before the first round of a code review, fix the issues you already know about,
address open PR comments and run the repo's checks. If the user asked only for
feedback, change nothing: give the delegates the known issues instead.

Start the delegates in parallel. If you cannot reach three makers, or a named
or configured member is unavailable, report it instead of substituting.

Give each delegate the request and relevant context. For review or feedback,
keep their work read-only. Collect their responses and summarise the useful
findings, disagreements, and recommended next steps.

For a code review, ask each delegate for a score out of 10, and to end with
one line, `VERDICT: score=<n>/10 blocking=<n>`, where blocking counts the
findings it would not merge without. Have it label each finding `confirmed`
or `plausible`, and hold back test requests, as the
[round 1 brief](../review-loop/references/round-1-brief.md) defines. A
missing test it may not ask for costs no score, and a `plausible` finding
counts as blocking only where that brief says it can. Check the count against the findings
you took from that delegate. If it declared more, re-read its reply for the
missing ones. If the counts still differ, or you drop or rate lower any of
its blockers, give the reason in the summary. If a delegate returned a
review but the line is missing or malformed, ask it once for the line;
still missing is `no score`, never zero blockers.
Count each full review pass as one round.
A fresh review after fixes starts a new round.

If the work ends in a pull request, put the results in the PR description.
Put this section before the model and harness line at the end:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Fable | 7/10 | 9/10 |
| GPT Astra | 8/10 | 10/10 |
| Gemini Neon | 7/10 | 9/10 |
```

If a delegate gives no score, write `no score`, or `refused` if it refused
twice. Do not invent one.
If the PR is open, edit the description. Do not post a comment for this.
If there is no PR, put the same results in the final reply only.

If you agree with their recommendations, make the changes and request a fresh
review after. Continue until all delegates are satisfied (for a code review,
each reports `blocking=0` or you declined its blockers with a reason), for at
most three rounds, or the number the user names. A `refused` delegate is
missing coverage: name it in the summary, and don't wait on it to be
satisfied. Stop early if a round only repeats
findings you already declined with a reason.

At the cap, stop. Do not start another round or merge. Report the findings
still open, each delegate's last score, and that the approach may need
rethinking. The user decides what happens next.

Do not let repeated reviews result in scope creep. It is your job to fight to
keep scope limited. Check a `plausible` finding before you change code for it.
If review fixes make the change, untracked files included, meaningfully bigger
than confirmed findings needed, stop and ask the user before another fix or round.
