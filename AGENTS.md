# Repo conventions

Skills live under `skills/<bucket>/<name>/SKILL.md`. Buckets:

- `engineering/` — daily code work
- `productivity/` — non-code workflow tools
- `misc/` — kept around but rarely used
- `personal/` — tied to a specific user's setup, not promoted
- `in-progress/` — drafts not yet ready to ship
- `deprecated/` — no longer used

Every skill in `engineering/`, `productivity/`, or `misc/` must have:

- A reference in the top-level `README.md` linking the skill name to its `SKILL.md`
- An entry in `.claude-plugin/plugin.json` under `"skills"`

Skills in `personal/`, `in-progress/`, and `deprecated/` must not appear in either.

## SKILL.md frontmatter

```yaml
---
name: <kebab-case slug, matches the directory name>
description: <one-line trigger description — written so the agent knows when to invoke it>
---
```

The `description` is what the model reads when deciding whether to load the skill. Phrase it as triggers: what the user says or does that should fire this skill. Lead with the verb (e.g. "Append to…", "Run when…").

A skill that cannot work without another declares it, under `metadata` so the frontmatter stays valid against the Agent Skills spec:

```yaml
metadata:
  requires: <space-separated skills from this repo>
  requires-external: <space-separated skills from elsewhere>
```

- Declare hard needs only: a file the skill reads from the other, or a step it cannot do without it. A skill it merely hands off to stays in prose.
- Name each one in backticks in the body, in a line telling the agent to stop and name it when it is not installed. The frontmatter may not reach the agent at run time.
- Link another skill's file as `../<name>/<path>`, and only when `<name>` is in `requires`. Installs are flat, so a link through a bucket name breaks.
- A promoted skill requires promoted skills only.

`scripts/skill_tests.py static` checks that each declared skill exists, is promoted where it must be and is named in backticks in the body, and that cross-skill links take that shape. Whether a need is hard, and whether the stop line is there, is yours to judge.

## Style

- Terse. Cut filler.
- British English.
- Emoji only as status markers (✅, ❌, 🟡, 🤖), never in prose.
- File:line references where useful.
- Behaviours are universal; user-specific config (paths, templates) lives in instructions, not hardcoded values. Per-repo settings for the PR and review skills live in `.agents/config.yaml`; see `README.md`.
