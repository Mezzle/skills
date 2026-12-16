# PR readiness checklist

Use this checklist before reporting readiness, handing off or merging.
A watcher event or successful exit only tells you when to check. Fetch the
target branch and read the live PR. If the head or base changes during the
check, reassess the affected evidence. Unknown or incomplete evidence cannot
pass.

- The PR is open and out of draft. If already merged or closed, report that
  outcome and stop.
- Proof covers the final diff. When the workflow requires review-loop,
  its approval covers the final behaviour and the PR records the reviewed
  revision and verdict. Permission to publish an incomplete review does
  not count as approval.
- Required checks are green on the current head. Every required review bot
  has finished on that head. Each finding is fixed or dismissed with a
  written reason. No review thread remains unresolved. A repo with no
  checks and no review bots passes this item once you have confirmed that
  none are configured; their absence is known evidence, not unknown.
- No human still requests changes. Check each reviewer's standing decision,
  including requests from before the latest push. Green CI, resolved threads
  and another reviewer's approval cannot clear a request.
- All approvals required by the target branch are satisfied. Check GitHub's
  review decision and applicable rules. A missing decision alone proves
  neither that approval is required nor that it was granted.
- Any requested or automatically triggered security review covers the current
  behaviour, has no open material findings and meets its access requirements.
- The branch is up to date with its target and GitHub confirms mergeability
  under branch protection. If base commits since the last green run touch
  this PR's files, update the branch and get a new green run.

Report **Ready to merge** only when every item passes. Report **Waiting for
required approval** only when a confirmed missing human approval is the sole
blocker. Otherwise keep working or report **Blocked** with the outstanding
items, what you tried and what is needed. Readiness grants no merge permission.
