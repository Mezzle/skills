---
name: portable-instructions
description: Run before writing to CLAUDE.md or AGENTS.md, or creating a skill, so the instructions stay portable across agents.
---

# Portable instructions

Write every instruction and skill so it is **portable**: true for an agent from any lab, not just Claude. Reviewers from different labs catch what one lab's models share as blind spots, and portable files keep the work free of vendor lock-in.

## Project instructions

1. **Pick the file.** Portable content goes in the project's `AGENTS.md`. By default, Claude Code reads `AGENTS.md` only when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the working directory or above it; any of those shadows it. An import (`@` plus a path relative to the importing file: `@AGENTS.md` at the root, `@../AGENTS.md` from `.claude/`) loads it regardless. So:
   - No `CLAUDE.md` family file: write `AGENTS.md`.
   - A `CLAUDE.md` or `.claude/CLAUDE.md` exists in the project: move its portable content into `AGENTS.md`, and leave that file as the import followed by any Claude-only lines under a `## Claude Code` heading. Ask the user before moving someone else's content.
   - One exists only above the project: leave it alone, and add a project `CLAUDE.md` holding just the import.
   - A `CLAUDE.local.md`, existing or new: keep its personal content there, and start it with the import, or it switches `AGENTS.md` off.
2. **Write portable lines** (see [Portable wording](#portable-wording)).

Done when `AGENTS.md` holds every portable line, Claude loads it (directly or by import), and Claude-only lines sit only under `## Claude Code`.

## Skills

1. **Frontmatter**: `name` and `description` only. Add a harness-specific field (`allowed-tools`, `disable-model-invocation`, `model`, hooks) only when the behaviour must hold, and accept that other harnesses ignore it.
2. **Body**: write portable lines (see below). Put any step that needs one harness under a heading naming it, such as `## Claude Code`, with the portable route first.

Done when every step outside a harness heading can be followed in any harness, and no agent-specific name appears outside one.

## Portable wording

Name the capability, not the product:

| Agent-specific | Portable |
|---|---|
| "Claude", "you, Claude" | "the agent", "you" |
| a tool name (`Agent`, `AskUserQuestion`, `TodoWrite`, `Grep`) | the action: "start a subagent", "ask the user", "track the tasks", "search the files" |
| `CLAUDE.md` | `AGENTS.md` |
| a model ID or family ("Opus", "GPT Sol") | the role: "a model from a different lab", with the ID in config such as `.agents/config.yaml` |
| harness modes and magic words (plan mode, `ultrathink`) | the behaviour: "plan before editing", "think hard" |
