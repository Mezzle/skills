---
name: full-send
description: Trigger this if the user says 'full send'.
metadata:
  requires: babysit-pr cross-lab file-pr review-loop security-review
---

# Full Send

If the user triggered this, it's because they are not watching this thread, and
they want you to complete the work end-to-end autonomously. Your updates and
your final message go unread until long after you stop. You own the work from
its current state to a merged PR.

If the user did not explicitly request "full send" in some clear way, do not
assume full autonomy. If they did, everything below applies.

This workflow runs on the `security-review`, `review-loop`, `cross-lab`,
`file-pr` and `babysit-pr` skills.
If one is not installed, stop before step 1 and name it.

The user grants you permission to:

- Merge the PR once the merge gate passes.
- Force-push the PR's own branch with `--force-with-lease` after a rebase.
- Use the test methods that Proof needs, without asking first.

## Testing permission

A "full send" request is the permission. If a project file or other
instruction says to ask before a test method, or to leave testing to the
user, this request replaces that rule for this task.

That includes ask-first rules for computer use, browser automation,
simulators and devices, running the app or a dev server, screenshots, and
visual checks. Use the method that gives direct proof. List it in the
report.

Rules about how to test still apply. Follow rules that name the correct
command, fixture, or check. This permission only removes the ask-first or
leave-it-to-the-user step. If a preferred method cannot prove the change,
use a gated method under this permission.

It covers only the tests needed for this task. It does not add permission
for the steps under "Asking the user", such as production changes or data
deletion. It also does not bypass a harness or system approval prompt if
one appears.

## Steps

1. **Finish the change.** Complete the goal from the user's request with the
   smallest change that works. Fix the case that happened, not every case
   that could. If you are on the default branch, create a branch first.
   Any credential the work or its proof needs goes through the `secrets`
   skill.
2. **Rebase and prove it.** Fetch and record any existing PR's live head
   before rebasing onto its latest target branch. For a new PR, fetch and
   rebase onto the latest default branch. Resolve conflicts locally. Prove
   the resulting change. See "Proof".
3. **Security gate.** Ask yourself: does this change need a security
   review? Judge from what you know of the change, using `security-review`
   Scope step 3 as the test. Record the answer and its reason. On yes, see
   "Security review", and finish it before step 4.
4. **Review before pushing.** Run `review-loop` on the rebased diff. Carry
   its findings into proof and readiness. Reuse that pass for filing.
5. **File the PR** with `file-pr`. Check review coverage before the first
   push or publication. Put proof, the security gate's answer and the
   reviewed revisions in Evidence.
6. **Babysit the PR** with the `babysit-pr` skill. Fix real findings and CI
   failures. Prove each fix and check review coverage before every push.
7. **Merge** when the merge gate passes.
8. **Report** in your final message: the PR link, the ticket if there is one,
   the merge commit, your proof, and each decision you made for the user.

Stay active from step 1 to step 8. If you end your turn while checks or bots are
pending, the work stops, because nobody will prompt you again. Wait with the
watcher from `babysit-pr`, so something wakes you when the PR changes.

If nothing is pending (no checks on the head, no expected review bot, no
pending review request), no watcher will ever fire. Do not wait: run the
merge gate straight away.

## Security review

Run `security-review` on the rebased diff, on a reviewer drawn at random
from the security reviewers, with `bash -c 'echo $((RANDOM % <n>))'`:

- GPT models with Daybreak Blue access, such as GPT Sol and GPT Luna.
- Claude models labelled CVP Defense Access, such as Mythos, Opus and Sonnet.

Use currently available models, not just these examples. Keep only routes
that can select the access programme or a model labelled with it. Treat each
model line, all its versions, as one model: GPT Sol, Claude Fable, Claude
Opus. Claude Fable and Claude Mythos are one line. Drop the author's line.
Access belongs to a version, not a line, and a newer version may lack it: a
version is covered when its lab states that the programme covers it and a
route can run it with that access. An accepted or echoed programme setting
does not prove coverage. A version that needs
[data retention consent](../cross-lab/SKILL.md#1-get-permission) you don't
have doesn't count as covered. Drop every line with no covered version.
From each lab, keep only its highest-ranked remaining line on the
[Artificial Analysis Intelligence
Index](https://artificialanalysis.ai/leaderboards/models). When that line is
Fable and Mythos, run Mythos: Fable does not carry CVP Defense Access. If
you cannot tell the author's line, drop the author's whole lab. A line
the index does not list ranks below every listed line. Break a tie within a
lab with the same random draw, so each lab keeps one line.
Run the drawn line's newest covered version.
Select the programme or labelled model explicitly, and verify the access on
the actual run. The security review is `incomplete` if any of these holds:

- No line remains.
- The run cannot verify the required access.
- The run cannot show that the selected version answered every part of the
  review. A fallback model answering any part means it cannot.

Answer its findings as `review-loop` does, and send fixes back for its
rechecks. Its result goes to readiness. Before each later push, repeat the
gate for changes since its last answer. If it changes from no to yes, draw a
security reviewer and finish the review. If a review already ran, send any
change that alters a security assumption to the same reviewer before pushing.

## Review coverage

Before publishing, updating or merging, compare the current change with
the revision recorded by `review-loop`. Apply its re-review rules to later
rebases, conflict resolutions, CI fixes and bot or human feedback. Prove
material changes and get the affected behaviour reviewed before pushing.
Refresh the PR's Evidence and verdict with `file-pr`.

Keep the same review budget. If either review is incomplete, or cross-family
coverage is missing, report it and get explicit confirmation before pushing
or filing. Full send grants no such confirmation. Permission to publish
does not establish approval or readiness.

## Proof

Proof is evidence you observed yourself in this session: command output, a
reproduction, a screenshot. Use the most direct proof the change allows:

- Reproduce the original failure, apply the fix, then watch the same
  reproduction pass.
- Run the checks that the repo's CI runs (typecheck, lint, tests).
- When no existing check covers the behaviour, write a throwaway test that
  fails without the fix. Keep it only if it guards a realistic regression that
  existing checks miss, or the repo asks for one. Otherwise save its output
  for the PR and delete it before any review or commit.
- For UI and runtime behaviour, run the app and look at the change. Green mocked
  tests do not prove that the user experience works. Capture before and after
  screenshots and host them with the `pr-screenshots` skill.

When you cannot find a way to prove a change, you do not have full confidence.
Ask the user.

## Merge gate

Run the [PR readiness checklist](../babysit-pr/references/readiness.md)
immediately before merging. Only **Ready to merge** passes the gate.

Merge with the method the repo uses. Check the allowed methods and recent merged
PRs. If the repo uses a merge queue or auto-merge, stay until GitHub reports the
PR as merged. Merge through branch protection as configured. Never use `--admin`
or other bypasses. You may disregard an advisory bot's request for human
review when confident. All checklist items still apply.

## Asking the user

A question in a normal message goes unseen, and the thread looks done. To ask
the user something, use the harness's question tool so the thread shows that
it is waiting. Put all the context in the question:
the PR link, what blocks you, and the options with your recommendation first.

Ask only when you cannot continue alone:

- You cannot prove the change.
- The merge gate cannot pass, and you cannot fix that yourself.
- The next step is outside the grant above: deleting data, touching production,
  changing things outside the repo, closing a PR, or force-pushing any other
  branch.
- The goal is ambiguous in a way that changes the result.
- Another PR makes this one obsolete.

Decide everything else yourself with sensible defaults, and list those decisions
in the report.

If no question tool is available, or the tool returns no answer, take the safe
path: leave the PR open and unmerged, and start your final message with the
question.

## Claude Code

The question tool is `AskUserQuestion`.

A model covered by CVP Defense Access has that label beside its name in the
start-up header. To read it without a terminal, refresh the cache by running
`claude -p --setting-sources user --strict-mcp-config "Say OK"` from an empty
directory outside the repo, so the repo's hooks and MCP servers can't start.
Then look for the model's `program_badge` in
`~/.claude/cache/model-catalog/<orgId>-*-cc.badges.json`, with `orgId` from
`claude auth status`. The cache is undocumented: a missing file or one past its
`staleAt` shows no access.

## Codex

The question tool is `request_user_input`.

## T3 Code

The watcher is `watch_pull_request`. If you stop before the merge, call
`unwatch_pull_request` first.
