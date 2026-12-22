---
name: council
description: Trigger this if the user says 'council'.
metadata:
  requires: review-loop
---

# Council

Bring in three delegates to help with the user's request, usually for review
or feedback. Use one strong model from each of three different model makers,
at the effort picked below. Two members can share a route: GPT and Gemini
can both run through Copilot.

This skill reads files from the `review-loop` skill. If that is not
installed, stop and name it.

Pick the members in this order:

1. Members the user names in the request.
2. The `council` list in `.agents/config.yaml` at the repo root. Each entry has
   a `provider` (the route, as the harness names it), a `model`, and an
   optional `effort`. A model family such as `GPT Astra` means the latest model
   in that family. An exact ID pins it.
3. Each maker's pick from the [Artificial Analysis Intelligence Index vs
   cost per task](https://artificialanalysis.ai/#intelligence) chart. Consider
   only `high` and `xhigh` efforts; never `max`, which overthinks. Take the
   cheapest model and effort within 1 point of that maker's best score.
   Snapshot, 22 December 2026 (index v5.1):

   | Maker | Pick | Index | Cost per task | Passed over |
   | --- | --- | --- | --- | --- |
   | Anthropic | Claude Opus (high) | 61.2 | $2.20 | Opus xhigh 62.0, $3.48; Fable xhigh 59.0, $18.26 |
   | OpenAI | GPT Astra (xhigh) | 58.9 | $3.37 | Astra high 57.6, $2.39; Sol xhigh 51.8, $0.73 |
   | Google | Gemini Neon (xhigh) | 59.1 | $7.52 | Neon high 56.8, $4.39; Carbon high 55.1, $8.80 |

   If a maker has released a model since the snapshot, check the chart again.

Check each member against [data retention consent](../review-loop/references/retention.md)
before sending it code or data. If consent is declined or unavailable, use
that maker's best pick by step 3 among the models that need none, and report
the fallback.

Before the first round of a code review, fix the issues you already know about,
address open PR comments and run the repo's checks. If the user asked only for
feedback, change nothing: give the delegates the known issues instead.

Start one delegate per model in parallel with the harness's subagent tools.
If you cannot reach three makers, or a named or configured member is
unavailable, report it instead of substituting.

If a delegate refuses the brief and returns no review, follow
[reviewer refusals](../review-loop/references/refusals.md). Refused twice:
write `refused` in its score cell.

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

## T3 Code

Resolve the models with `orchestrator_capabilities`, then start each delegate
with `delegate_task`.
