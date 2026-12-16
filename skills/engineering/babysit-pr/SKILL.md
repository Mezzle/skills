---
name: babysit-pr
description: Monitor a pull request through review and CI. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

Many repos have AI review bots. They're helpful, even if they are not always
right.

## Repo settings

Read `.agents/config.yaml` at the repo root if it exists. Two keys apply here:

- `review_bots.request`: bots to request a review from, such as `copilot`.
  Request them again after every push, because Copilot does not review a new
  head on its own: `gh pr edit <pr> --add-reviewer @copilot`.
- `review_bots.wait_for`: bots that must review the current head before the PR
  is ready. Pass each to `pr-wait` as `--bot <name>`.

Without the file or the key, you do not know which bots review this repo. Do not
guess. Let `pr-wait` work it out from the PR, and handle whatever reviews arrive.

## Waiting

Never write your own watcher, polling loop, or `sleep` loop. Use one watcher
per PR: `watch_pull_request` in T3 Code, `pr-wait` everywhere else. Never run
both on the same PR. Every watcher on a GitHub account shares one rate limit.

### In T3 Code: `watch_pull_request`

Handle the existing checks and comments first. Then call
`watch_pull_request` and end your turn. T3 Code wakes you with a message when
a check fails, the required checks pass, someone comments or reviews, or the
branch conflicts.

- **Watch only when something is pending.** If the PR has no checks on its
  head, no expected review bot and no pending review request, nothing will
  ever wake you. Checks can take a minute to register after a push, so
  confirm that no workflow in `.github/workflows` triggers for this PR
  (check branch and path filters), the target branch has no required
  checks and no required review bot is outstanding before concluding this.
  Then run the readiness checklist now instead of watching.
- **Only the thread that owns the PR watches it.** If you are a delegated
  child task (a reviewer, a review-loop round, any `delegate_task` child), never call
  `watch_pull_request`. The parent owns the PR. Do not watch PRs you are not
  working on.
- **A wake is news, not a merge decision.** Run the readiness checklist below.
- **Unwatch when you hand off.** A watched thread stays in Working and out of
  the user's inbox. When you stop (ready, blocked, or asking the user a question),
  call `unwatch_pull_request` first. A merge or close ends the watch on its
  own.
- **"Stopped watching, could not read it"** usually means GitHub's rate limit
  is used up. Run `gh api rate_limit --jq .resources.graphql` before you
  watch again. If `remaining` is near 0, wait for `reset` with one background
  command, then watch again. Never watch again in a tight loop.

### Everywhere else: `pr-wait`

Wait with `scripts/pr-wait` from this skill's directory (use its absolute
path).

```bash
pr-wait <pr> [--repo owner/name] [--until ready|green|any-change] [--bot NAME ...]
```

It prints one line per real event. It exits 0 when the `--until` condition is
met or the PR merges, 1 when it needs you (a required check failed, conflicts,
unresolved threads, PR closed), and 2 on bad input.

- `ready` (default): required checks green, every waited-for bot reviewed the
  head, no unresolved threads, no outstanding human change requests or
  blocking review decision, and no BEHIND or DIRTY state. Use this to babysit.
  Exit 1 includes missing required approval or an incomplete reviewer list.
- `green`: required checks only. Use it when only CI matters.
- `any-change`: exit on the first event.

`--bot` takes `greptile`, `macroscope`, `copilot`, or `none`. Without it,
`pr-wait` waits for Greptile or Macroscope once either appears on the PR, and
for Copilot only while its review request is pending. If it reports that a
waited-for Copilot was not asked to review the head, request it.

In Claude Code, run it with the Monitor tool (`timeout_ms: 3600000`), so each
line wakes you. Without a monitor, run it as one long command. It ends on its
own.

Start it again after you push, after you handle an exit 1, and after a resume.
It remembers what it already reported, so nothing that arrived in between is
lost. If it says another pid already watches the PR, do not start a second one.
Kill the old one only if its events do not reach you.

With either watcher: when an event needs no action, end your turn without a
message. Never post or say "still waiting".

## GitHub rate limits

`gh pr create`, `gh pr view`, and `gh pr checks` use GraphQL. When GraphQL is
used up, the REST limit is separate and usually still has room. Use
`gh api repos/<owner>/<repo>/pulls/<n>` to read a PR, and
`gh api repos/<owner>/<repo>/commits/<sha>/check-runs` for checks.

## Reviews

Act on new checks and comments since the latest push. Older human change
requests still count until cleared. Verify every bot
finding against the source before changing code. Fix real findings and CI
failures, distinguish repository failures from infrastructure flakes, and reply
with a written reason when dismissing false positives.

When a fix changes behaviour, update the PR description as `file-pr`
describes before you request the bots again.

Copilot posts its findings as review threads. Check each one against the
source like any other finding.

If the repo has `.macroscope/check-run-agents/*.md`, read those rules before you
reply to a Macroscope finding. Its findings cite them.

CodeRabbit is advisory. Treat its findings like any other finding, but never
wait for it and never hold a merge for it.

For a substantive security finding, use the available `security-review` skill
when explicitly requested or `security_review.mode: auto` is configured.
The source draft is [here](../../in-progress/security-review/SKILL.md);
copied installations need it installed separately. If needed but unavailable,
report an incomplete security review. Share the PR's finding ledger and
recheck affected security findings after material fixes, reusing evidence that
still covers the current code. Include unresolved material findings or an
incomplete required security review in the readiness blockers.

If a review bot leaves feedback you believe is not worth addressing, reply with
a written reason and resolve the comment. Use the `leaving-pr-comments` skill
for every comment posted on the user's behalf.

Screenshots and videos help as well, when you have a way to upload them.

Keep the PR at the size the user's goal needs. Review loops tend to grow a
PR one cheap-looking fix at a time. Fix real bugs in the intended case.
Decline the rest with a written reason, and list them as follow-ups:
unneeded tests, guards for edge cases that do not matter, extra integration
or compatibility, and small performance costs. Prefer the fix that deletes or
narrows code.

Push at most three times to answer bot findings. CI fixes and human change
requests do not count. If bots still raise findings after that, stop: unwatch,
list the findings still open, suggest rethinking the approach, and ask the user
whether to continue.

## Base branch and merging

Keep an eye on changes to the target branch and rebase when needed. After each push,
request the bots in `review_bots.request` again. `pr-wait` reports when
new base commits touch this PR's files, and when the PR becomes BEHIND or DIRTY.
`watch_pull_request` reports conflicts only, so check for BEHIND yourself
before you call the PR ready.
If an overlapping PR makes this one obsolete, stop monitoring, report it to the
user, and ask before closing the PR unless closure was explicitly authorised.

## Readiness

Stay quiet while nothing changes. After either watcher signals completion,
run the [PR readiness checklist](references/readiness.md). Exit 0 alone
never establishes readiness. Address blockers and resume watching while
checks or reviews are pending. If only required approval remains, wait for
a review event with `watch_pull_request` or `pr-wait --until any-change`,
or hand off with that verdict. Do not repeatedly restart
`pr-wait --until ready` against an unchanged blocker.

Report the verdict. Merge only when explicitly authorised and the checklist
still passes immediately before merging.
