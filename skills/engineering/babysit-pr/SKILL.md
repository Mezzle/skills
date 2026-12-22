---
name: babysit-pr
description: Monitor a pull request through review and CI. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

## Repo settings

Read `.agents/config.yaml` at the repo root if it exists. Two keys apply here:

- `review_bots.request`: bots to request a review from, such as `copilot`.
  Request them again after every push:
  `gh pr edit <pr> --add-reviewer @copilot`.
- `review_bots.wait_for`: bots that must review the current head before the PR
  is ready. Pass each to `pr-wait` as `--bot <name>`.

Without them, do not guess which bots review this repo. Let `pr-wait` work it
out from the PR, and handle whatever reviews arrive.

## Waiting

Never write your own watcher, polling loop, or `sleep` loop. Use one watcher
per PR: the harness's own where it has one, else `pr-wait`. Never run both.
When an event needs no action, end your turn without a message.

If GitHub's GraphQL limit is used up (`gh api rate_limit --jq
.resources.graphql`), read the PR through REST: `gh api
repos/<owner>/<repo>/pulls/<n>` and `.../commits/<sha>/check-runs`. Wait for
`reset` with one background command before you watch again.

### In T3 Code: `watch_pull_request`

Handle the existing checks and comments first. Then call
`watch_pull_request` and end your turn.

- **Watch only when something is pending.** With no checks on the head, no
  expected review bot and no pending review request, nothing will wake you.
  Checks can take a minute to register, so first confirm that no workflow in
  `.github/workflows` triggers for this PR (check branch and path filters),
  the target branch has no required checks and no required review bot is
  outstanding. Then run the readiness checklist instead of watching.
- **Only the thread that owns the PR watches it.** A delegated child task never
  calls `watch_pull_request`. Do not watch PRs you are not working on.
- **Unwatch when you stop.** Call `unwatch_pull_request` before you report
  ready, report blocked or ask the user a question.
- **"Stopped watching, could not read it"** usually means the GraphQL limit is
  used up. Check it before you watch again, and never re-watch in a tight loop.

### Everywhere else: `pr-wait`

Run `scripts/pr-wait` from this skill's directory (use its absolute path),
under the harness's monitor where there is one, else as one long command.

```bash
pr-wait <pr> [--repo owner/name] [--until ready|green|any-change] [--bot NAME ...]
```

It prints one line per real event. It exits 0 when the `--until` condition is
met or the PR merges, 1 when it needs you, and 2 on bad input.

- `ready` (default): required checks green, every waited-for bot reviewed the
  head, no unresolved threads, no outstanding human change requests or
  blocking review decision, and no BEHIND or DIRTY state. Use this to babysit.
- `green`: required checks only.
- `any-change`: exit on the first event.

`--bot` takes `greptile`, `macroscope`, `copilot`, or `none`. If it reports
that a waited-for Copilot was not asked to review the head, request it.

Start it again after you push, after you handle an exit 1, and after a resume.
It remembers what it already reported. If it says another pid already watches
the PR, do not start a second one; kill the old one only if its events do not
reach you.

#### Claude Code

The monitor is the Monitor tool (`timeout_ms: 3600000`).

## Reviews

Act on new checks and comments since the latest push. Older human change
requests still count until cleared: address them yourself before you ask the
user. Verify every bot finding against the source before changing code. Fix
real findings and CI failures, and distinguish repository failures from
infrastructure flakes. Answer a bot's false positive, or a bot finding not
worth addressing, with a written reason and resolve its thread. Use the
`leaving-pr-comments` skill for every comment.

When a fix changes behaviour, update the PR description as `file-pr`
describes before you request the bots again.

Read `.macroscope/check-run-agents/*.md`, if present, before you reply to a
Macroscope finding. CodeRabbit is advisory: handle its findings as usual, but
never wait for it or hold a merge for it.

Keep the PR at the size the user's goal needs. Fix real bugs in the intended
case, and prefer the fix that deletes or narrows code. Decline the rest with a
written reason, and list them as follow-ups: unneeded tests, guards for edge
cases that do not matter, extra integration or compatibility, and small
performance costs.

Push at most three times to answer bot findings. CI fixes and human change
requests do not count. If bots still raise findings after that, stop pushing
and unwatch. Then list the findings still open, suggest rethinking the
approach, and ask the user whether to continue.

## Base branch

Rebase when the PR is BEHIND or DIRTY, or when new base commits touch its
files. `pr-wait` reports all three. A harness watcher may report conflicts
only, so check the rest yourself before you call the PR ready.

If an overlapping PR makes this one obsolete, stop monitoring, report it to the
user, and ask before closing the PR unless closure was explicitly authorised.

## Readiness

After either watcher signals, run the
[PR readiness checklist](references/readiness.md). A wake or an exit 0 alone
never establishes readiness. Address blockers and resume watching while
checks or reviews are pending. If only required approval remains, wait for
a review event with the harness watcher or `pr-wait --until any-change`,
or hand off with that verdict. Do not repeatedly restart
`pr-wait --until ready` against an unchanged blocker.

Report the verdict. Merge only when explicitly authorised and the checklist
still passes immediately before merging.
