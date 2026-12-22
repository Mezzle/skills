---
name: modernize
description: >-
  For getting old prs up to date. Use when asked to rebase a pr or
  "modernise" / "modernize".
---

# Modernize

Modernise the idea, not just the branch. A clean rebase does not prove that the
PR still belongs in the product.

## Guardrails

- Treat existing worktree changes as user-owned. Use a disposable worktree when
  the active one is dirty or in use.
- Modernising authorises rebasing and updating the PR branch. It does not
  authorise merging, closing, changing the base branch, or expanding scope.
- Do not post a PR comment unless the user asked for one. Use the
  `leaving-pr-comments` skill for every comment posted on the user's behalf.

## Check intent and drift

Fetch the PR's actual base branch and its head, and record the head SHA. Read
the PR's description, linked issues, reviews and full diff, and state the
smallest goal it was trying to reach.

Then inspect what landed on the base branch since the PR diverged, and search
merged and open PRs for a replacement:

- Has the same user-facing problem already been solved?
- Did APIs, types, schemas, dependencies, or ownership boundaries change?
- Was the code being changed deleted, moved, or intentionally simplified?
- Would landing the PR restore an old behaviour or create two ways to do the
  same thing?

## Choose a disposition before pushing

- **MODERNIZE**: the goal is still useful and the implementation remains the
  right shape. Rebase it as below.
- **REWORK**: the goal is still useful, but a mechanical rebase would preserve
  the wrong implementation. Explain the smallest credible rewrite and stop
  before pushing unless the user also asked for that rework.
- **CLOSE**: the PR is superseded, obsolete, directionally wrong, or no longer
  worth its maintenance cost. Cite concrete evidence and stop. Do not rebase
  it, and do not close it without explicit permission.

Be willing to recommend `CLOSE`. Age alone is not evidence, and sunk effort is
not a reason to keep a PR alive.

## Rebase without losing intent

Create a safe local branch or disposable worktree at the recorded head SHA.
Rebase it onto the fetched base, and resolve each conflict to keep the PR's
intent and the base branch's newer invariants. If a conflict reveals a product
or architecture disagreement, reconsider the disposition instead of guessing.
Check `git range-diff` and the final diff: no intended behaviour lost, no
already-landed behaviour brought back.

Run the repository's focused checks for the touched area. Every red check is
yours: fix it, or name it and get an explicit decision. Set aside only an
infrastructure flake, and say so.

Push with `--force-with-lease` tied to the recorded head SHA, never an
unqualified force push. If the lease fails, fetch and reassess rather than
overwriting new work. If the rebase changed what the PR does, update its
description with `file-pr`.

## Report

Lead with `MODERNIZE`, `REWORK`, or `CLOSE` and the reason. Then give the PR
link, what changed on the base branch, any conceptual conflicts, the push and
check results, and the decision or work that remains. Separate observed facts
from judgement, and say what could not be verified.
