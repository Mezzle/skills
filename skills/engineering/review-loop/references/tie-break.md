# Tie-break

Stuck with a disputed blocker or should (a `disagree:` the reviewer has
not accepted): ask one model from a third lab, neither the author's nor
the reviewer's, to rule on those ids only. Pick it by the
[ranking](../../cross-lab/SKILL.md#ranking). An agreed fix still awaiting
review is not disputed. Not after a refusal, and not when no route runs a
third lab; say so in the report.
Start it as in step 2: one pass, no retry, outside the round budget.

```
Tie-break only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent>
Spec: <issue, path, or none> Standards: <files, or none>
<the blocker/should/nit lines from the round 1 brief>
For each disputed id, read the code at file:line, and the spec or standard
it cites, and rule on it.
Raise no new findings.
<id> [<severity>] <file>:<line> Reviewer: <claim>. Author: <reply, evidence>.
Reply one line per id:
<id> REVIEWER|AUTHOR [blocker|should|nit] <reason>
```

Put each ruling beside both sides in the stuck report. A ruling is not
approval: it closes no id and starts no round. The user still decides.
