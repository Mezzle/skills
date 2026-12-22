---
name: file-pr
description: File a concise pull request, or rewrite an open one's description. Use when the user asks to file, open, or create a PR, or when another skill files or updates one.
---

# File PR

## Repo settings

Read `.agents/config.yaml` at the repo root if it exists. Two keys apply here:

- `tracker`: where this repo's work is ticketed: `jira`, `github`, `linear`, or
  `none`.
- `review_bots.request`: bots to request a review from once the PR is open.

Without `tracker`, infer it from recently merged PR titles, branch names, and
bodies: Jira and Linear keys look like `ABC-123`, GitHub issues like `#123`.
If none show up, the repo does not use one.

## Filing

Before filing, check whether a PR for this branch already exists. Review the
diff locally against the base branch (usually `origin/main`) to make sure its
contents match the goal. Then prove the change (see "Proving the change")
before writing the description.

PR titles usually become commit messages, so follow the repository's title
conventions. Look at recently merged PRs and Git history for examples. Prefer a
concise, human-readable title that explains why the change matters:

BAD

> ❌ perf(server): negotiate permessage-deflate on the websocket

GOOD

> ✅ perf(server): cut websocket frame size by 70%+ with gzipping

## Proving the change

Prove the change on the final head, deliberately, after the work is done. Each
behaviour the Summary claims gets evidence a reviewer can check without trusting
you.

1. List what the change claims: each fixed bug, new behaviour, and visible
   difference.
2. For anything a person can see (UI, CLI or TUI output, a rendered document,
   a generated file, an email), run it and capture it. Produce the "before" from
   the base branch too, in a separate worktree, so the reader compares like with
   like. Use the `run` skill or a browser tool to launch and screenshot it.
   Capture each state the change touches: empty, error, narrow viewport, dark
   mode.
3. For logic, run a test that pins the behaviour against base and head, so it
   fails on base for the expected reason. When none exists, write a throwaway
   one. Keep it only if it guards a realistic regression that existing checks
   miss, or the repo asks for one. Otherwise save its output for the PR and
   delete it before any review or commit.
4. When a check needs something you lack (a device, a credential, a paid
   service), ask the user before filing it under Not verified.

Green tests alone do not prove a visual change.

Host screenshots and recordings with the `pr-screenshots` skill.

## Description

Use this shape, in this order. Skills that add their own section (council,
review-loop) put it after Merge Danger and before the closing model line.

```markdown
## Summary

<the problem, then the fix, in a sentence or two>

<one visual>

## Evidence

- **Before:** <screenshot, failing test, or error output from the base branch>
  **After:** <the same capture from this head>
- **Not verified:** <what you tried to prove and could not, and why>

## Merge Danger

**Door:** <one-way or two-way>, <why>
**Blast Radius:** <what could break, and for whom>

<ticket link, extra sections>

Created with <model> in <harness>.
```

Keep prose short and use the repo's own terms (its glossary or `CONTEXT.md` if
it has one).

### Summary

Open with a simple explanation of the problem based on the user's original
prompt, then briefly explain the solution. Do not lead with an implementation
inventory:

BAD

> ❌ Removed implicit workspace carry-over from every "new thread" entry point (cmd+n / cmd+shift+o, sidebar v1/v2 buttons, command palette). New threads inherit only the project from context; branch, worktree, and env mode always come from the configured defaults. Deleted buildContextualThreadOptions, startNewThreadInProjectFromContext, and the v1 sidebar's seed-context machinery.

GOOD

> ✅ My "new worktree" default was ignored when starting new threads on existing worktrees. Super unintuitive. Now your preferences always apply.

Under it, add the smallest visual that makes the change clear:

- **Pseudocode** for logic or an algorithm.
- **Call tree** for runtime control flow.
- **Component tree** for UI structure, with the state and module boundaries that
  matter.
- **File tree** for file responsibilities or a broad refactor.
- **Mermaid** sequence or flow diagram for interaction or data flow between
  parts.
- **`diff` of any of the above** when the shape already exists and the point is
  what changes:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
```

Show only the calls, files, props and states the reader needs. One visual is
usual and two is plenty. Skip it for a one-line fix.

### Evidence

Concrete proof that the change works, as before and after. This is the output
of "Proving the change", not a recap of the session.

- Screenshots or recordings are the strongest proof, and the expected proof
  for anything a person sees.
- Test runs and command output come next. Name the test that fails without the
  change and passes with it, and show what it asserts as pseudocode. If you
  wrote tests for proof and kept none, add `Tests kept: none`.
- For a new feature the "before" is the base view or output without it, or for
  a non-visible feature that test, synth or build failing or lacking the new
  output.

BAD

> ❌ **Before:** `npm test` had 2 failures. **After:** all 148 tests pass.

GOOD

> ✅ **Before:** on `main`, the settings dialog cuts off the Save button at
> 375px wide. <screenshot>
> **After:** the button sits fully visible at 375px. <screenshot>
> `SettingsDialog keeps actions in view` fails on `main` and passes here:
> `render at 375px → Save button inside viewport`.

**Not verified** lists only what you tried to prove and could not, with the
reason, such as no simulator available or a production-only integration. An
untried check is still to do, not an entry here.

If a security review ran, include its reviewed head, finding dispositions
and limitations here.

### Merge Danger

A two-way door can be rolled back cheaply. A one-way door cannot: data
migrations, deletions, published APIs, anything users start depending on.
Say which, and when a two-way door turns one-way. The blast radius is who or
what breaks if it goes wrong: consumers, environments, layout, mobile.

### Ticket and attribution

Link the ticket the way recent PRs in the repo do. Usually a Jira or Linear key
goes in the title or branch name, and a GitHub issue goes in the body as
`Fixes #123` or `Refs #123`. Take the ticket from the user's request, the branch
name, or the commits. Never invent one. If the repo expects a ticket and you
have none, ask.

End the description with the model name and harness that made the
changes, for example `Created with <model> in <harness>.` Include subagent
models that wrote part of the change. Use the readable model name the harness
reports, even if you don't recognise it: it may be newer than your training.
Never swap in another. If the harness reports none, name only the harness.
This line replaces any attribution footer the harness asks for, such as
`🤖 Generated with Claude Code`. Write one attribution line, never both.
If `review-loop` ran, put its `Reviewed with review-loop: ...` line above
the attribution. Before claiming approval on a new or existing PR, verify
the proposed or live diff against the reviewed revision using `review-loop`
step 4. Cite the reviewed revision in Evidence and explain any equivalence
to a different head. Never copy an old approved verdict without that check.
If coverage has lapsed, remove the stale claim and obtain the required
re-review before pushing. For a user-confirmed incomplete publication,
use the actual incomplete or missing-coverage verdict from step 5.

### Updating an open PR

When a later push changes behaviour or the diff's shape (a review fix, a
rebase, a takeover), refresh the proof and verdict and edit the body with
`gh pr edit <pr> --body-file <file>` so Summary, Evidence and any review
verdict describe the current head. Keep the other sections.

## Opening the PR

Before submission, check the title, description, quotes, and attachments for
secrets and private details.

Open a real PR rather than a draft so review bots run. If `gh pr create` fails
because the GraphQL rate limit is used up, open it through REST with
`gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@<file>`.

Once the PR is open, request a review from each bot in `review_bots.request`,
for example `gh pr edit <pr> --add-reviewer @copilot`. If the user also asked
to babysit it, continue with the `babysit-pr` skill.

Do not post a follow-up PR comment unless it serves the user's request. When a
comment is needed, use the `leaving-pr-comments` skill.
