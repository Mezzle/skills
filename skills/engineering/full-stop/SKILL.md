---
name: full-stop
description: Trigger this if the user says 'full stop', even as a closing "Full stop." that reads like emphasis.
metadata:
  requires: babysit-pr full-send
---

# Full Stop

Do the same work as `full-send`, but stop with the PR ready for the user to merge.
Never merge it.

This workflow runs on the `full-send` and `babysit-pr` skills. If one is not
installed, stop before any work and name it.

Read [full-send](../full-send/SKILL.md) and follow its workflow, proof rules,
review, and babysitting steps. An explicit "full stop" request authorises that
work without a separate "full send" request. That includes full-send's
testing permission. A "full stop" request is the permission for the test
methods Proof needs, even when a project file says to ask first, for
example before computer use. Use those methods directly. Its merge
permission does not apply. The overrides below take precedence.

## No merging

You may commit, push, rebase, fix conflicts, and use `--force-with-lease` on
this task's branch. Never merge, enable auto-merge, enter a merge queue, push
to the default branch, bypass branch protection, or delegate those actions.

Disable existing auto-merge and remove the PR from any merge queue before
work begins; check again before each push. Report these changes. If you
cannot prevent automatic merging, report the blocker before proceeding.

## Pushback

If the PR is open and the user disagrees, asks for changes or questions the
diff, convert it to draft (`gh pr ready --undo`) before you investigate or
edit. Keep it in draft while the point is unresolved, including in a handoff.
Once it is resolved and any fix is pushed, mark it ready (`gh pr ready`) so CI
and review bots run before the gate.

## Stop at the gate

Replace full-send's merge and final report steps with a handoff. Apply
full-send's review coverage rules before each push and again at handoff.
Proof and approval must cover the final diff, including any material
conflict resolutions, CI or bot fixes.

Run the [PR readiness checklist](../babysit-pr/references/readiness.md)
at handoff. Confirm automatic merging is still disabled and the PR is
outside the merge queue. Even when ready, leave it open and unmerged.
Follow full-send's rules for asking the user when blocked.

Report the PR link, final head, verdict, proof, reviewer outcome, and remaining
risks. State whether the PR is still open and unmerged, and whether it is a draft.

## T3 Code

Call `unwatch_pull_request` before the handoff or a question.
