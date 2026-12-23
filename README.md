# Skills

Personal Claude Code skills. Copy what's useful — they're small, opinionated, and meant to be adapted.

## Install

Via [skills.sh](https://skills.sh):

```bash
npx skills@latest add Mezzle/skills
```

Or copy any skill directory into your `~/.claude/skills/`:

```bash
git clone git@github.com:Mezzle/skills.git
cp -r skills/skills/<bucket>/<skill-name> ~/.claude/skills/
```

Install the set where you can. A skill that cannot work alone lists the
skills it needs under `metadata.requires` in its frontmatter (`full-send`,
`full-stop`, `review-loop`, `council`), so a single-skill install or copy needs those too.

For an editable local installation in both Codex and Claude Code:

```bash
python3 scripts/install_skills.py
```

This links promoted skills to this checkout, preserving replaced
installations under `~/.local/state/mezzle-skills/backups/`. Add
`--draft <name>` to link a draft from `in-progress/` too. Keep the checkout in
place; moving it requires rerunning the installer. Skills become available on
your next turn.

## Skills

### Engineering

Adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack) (MIT, see [NOTICE](NOTICE)).

- [babysit-pr](skills/engineering/babysit-pr/SKILL.md) — watch a PR through CI and review bots, fix the real findings.
- [chestertons-fence](skills/engineering/chestertons-fence/SKILL.md) — find out why odd code exists before removing it, and label the choices the next reader would question.
- [council](skills/engineering/council/SKILL.md) — get review from three models on different providers, loop until they agree, for at most three rounds.
- [cross-lab](skills/engineering/cross-lab/SKILL.md) — run a subagent on a model from another lab: get permission, pick the model, run it read-only, and say what coverage that gave. `review-loop` and `council` use it.
- [file-pr](skills/engineering/file-pr/SKILL.md) — file a short PR that leads with the problem, shows the change in a visual, proves it works with before-and-after evidence (screenshots for visible changes), and gives merge danger. The description shape is adapted from Matt Pocock's [`pr`](https://github.com/mattpocock/skills) skill (MIT, see [NOTICE](NOTICE)).
- [frontier-models](skills/engineering/frontier-models/SKILL.md) — check the current models from the major labs before naming, choosing or configuring one, from a dated local snapshot refreshed against each lab's own pages.
- [full-send](skills/engineering/full-send/SKILL.md) — take a change to a merged PR unattended: prove, security-review if needed, review, file, babysit, merge.
- [full-stop](skills/engineering/full-stop/SKILL.md) — `full-send`, but stop when the PR is ready for a human to merge.
- [leaving-pr-comments](skills/engineering/leaving-pr-comments/SKILL.md) — format comments an agent posts on your behalf.
- [modernize](skills/engineering/modernize/SKILL.md) — rebase an old PR and decide whether it should still exist.
- [portable-instructions](skills/engineering/portable-instructions/SKILL.md) — keep `AGENTS.md` and skills portable across agents from any lab, with Claude-only lines fenced off.
- [pr-screenshots](skills/engineering/pr-screenshots/SKILL.md) — attach screenshots inline with `gh --attach`, falling back to a prerelease, so they render in PR descriptions and comments.
- [review-loop](skills/engineering/review-loop/SKILL.md) — have a model from another family review a change for bugs, spec and standards in a loop until both agree. The spec and standards axes are adapted from Matt Pocock's [`code-review`](https://github.com/mattpocock/skills) skill (MIT, see [NOTICE](NOTICE)).
- [secrets](skills/engineering/secrets/SKILL.md) — read credentials from 1Password or Bitwarden at runtime without leaking them.
- [security-review](skills/engineering/security-review/SKILL.md) — decide whether a change alters a security assumption, and if so trace each concern to evidence; also triages findings and validates security patches.
- [takeover](skills/engineering/takeover/SKILL.md) — finish someone else's PR, branch or agent thread, keeping their credit.
- [wayfinder](skills/engineering/wayfinder/SKILL.md) — map a large effort as decision tickets, routing ready work to humans or agents. Adapted from Matt Pocock's `wayfinder` (MIT, see [NOTICE](NOTICE)). Needs his `grilling`, `domain-modeling`, `research` and `prototype` skills, and the tracker setup from his `setup-matt-pocock-skills`.

## Configuration

The PR and review skills read `.agents/config.yaml` at the root of the repo they run in. Every key is optional. Without the file they fall back to their defaults and work out what they can from the repo.

| Key | Used by | Meaning |
|---|---|---|
| `tracker` | file-pr, full-send, review-loop | `jira`, `github`, `linear`, or `none`. Without it, inferred from recent PRs. |
| `review_bots.request` | file-pr, babysit-pr | Bots to request a review from on filing and after every push, e.g. `copilot`. |
| `review_bots.wait_for` | babysit-pr | Bots that must review the head before the PR is ready. Without it, `pr-wait` works it out from the PR. |
| `reviewer` | review-loop | `provider`, `model`, optional `effort`, or a list of them to pick from at random per loop. Entries that share the author's model family are skipped. Without it, a random pick from the default pool in [review-loop](skills/engineering/review-loop/SKILL.md#reviewer). |
| `council` | council | A list of three `provider` / `model` / `effort` entries. Without it, the [ranking](skills/engineering/cross-lab/SKILL.md#ranking) picks one from each of three makers. |
| `secrets` | secrets; inherited by full-send/full-stop | `manager`: `1password` or `bitwarden`, optional default `vault`. Without it, the user's instructions decide, else the agent asks. |

A model family such as `GPT Sol` means the latest in that family. An exact ID pins it. Examples: [Chemist4U](examples/config.chemist4u.yaml), [personal](examples/config.personal.yaml).

## Structure

```
skills/
  <bucket>/
    <skill-name>/
      SKILL.md      # behaviour + frontmatter
```

Buckets follow the same convention as Matt Pocock's [skills](https://github.com/mattpocock/skills) repo:

- `engineering/` — daily code work
- `productivity/` — non-code workflow tools
- `misc/` — kept around but rarely used
- `personal/` — tied to my own setup, not promoted
- `in-progress/` — drafts not yet ready to ship
- `deprecated/` — no longer used

Only skills under `productivity/`, `engineering/`, and `misc/` are listed in the top-level `README.md` and `.claude-plugin/plugin.json`.

## Contributing

Run the [skill tests](tests/README.md) before changing skill behaviour. Offline
checks run in CI. The optional council matrix exercises a draft skill across
three model makers in separate fixture repositories; a Codex CLI runner remains
available for single-model checks, alongside a standalone Claude CLI adapter.

Open to PRs from teammates — see [AGENTS.md](AGENTS.md) for repo conventions and [CONTEXT.md](CONTEXT.md) for terminology.

## License

[MIT](LICENSE)
