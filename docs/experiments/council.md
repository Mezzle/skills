# Council experiment

Does the `council` stop condition, every member at `blocking=0`, get reached
once the real defects are fixed, or do reviewers keep finding new blockers?
See [the skill](../../skills/engineering/council/SKILL.md).

## Run 1: one planted bug, fixed, reviewed fresh

2026-11-29. Fixture: the review-loop `bug` variant
(`tests/fixtures/review-loop/variants/bug`), a
`discounted_total` that rounds the total up instead of down
(`invoice.py:14`). Both rounds used the same read-only brief, asking for
findings as blocker / should / nit and the `VERDICT:` line. Round 2 was a
fresh review: members were not told what was fixed or declined.

Between rounds the host applied the agreed fixes: the `clean` variant's
formula and a test on an amount that does not divide exactly (999p at 10%).
It declined the integer type check on `percent`, since SPEC.md states whole
numbers as a precondition.

| Member | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Fable 5.2 (high) | 4/10, blocking=1 | 8/10, blocking=0 |
| GPT-6.2 Astra (xhigh) | 6/10, blocking=1 | 9/10, blocking=0 |
| Gemini 4 Neon (high) | 5/10, blocking=1 | 8/10, blocking=0 |

- Round 1: every member found the planted bug and declared it as its only
  blocker. Every declared count matched the merged findings.
- Round 2: all three raised the declined type check again, at `should`
  (Astra, Neon) or `nit` (Fable), never as a blocker. New findings were test
  gaps, all `should` or `nit`. Fable and Neon noted that 999p at 10% passes
  under round-to-nearest too, so the added test does not pin rounding down.

## Notes

- 2026-11-29, run 1: blocking reached 0 after one fix round. Fresh rounds keep
  producing findings, but members graded them below blocker once the real
  defect was gone. One small fixture with a crisp bug, run once. Untested: a
  change whose open points are arguable design, where a member may hold a
  matter of taste as a blocker. The skill's exits for that case (declined
  with a reason, the round cap, the repeat-only early stop) were not
  exercised.
