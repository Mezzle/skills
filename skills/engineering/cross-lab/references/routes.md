# CLI routes

Read-only commands for each lab's own agent, checked on 23 December 2026. Run
them from the root of the repo, with the brief in a file.

## OpenAI: Codex CLI

```sh
codex exec --sandbox read-only --ephemeral --no-subagents \
  --ignore-user-config -m <model> -c model_reasoning_effort=<effort> -o <report file> - < <brief file>
```

The user's config is where Codex records which repos it trusts. Without it,
Codex starts none of the repo's own hooks and MCP servers. Login still works.

## Anthropic: Claude Code

```sh
claude -p --permission-mode plan --permission-prompts none \
  --setting-sources user --strict-mcp-config \
  --model <model> --effort <effort> < <brief file> > <report file>
```

The second line stops the repo's own hooks and MCP servers, which otherwise
run whatever the permission mode.

## Google: Antigravity CLI

It starts any MCP server the repo's `.agents` defines, and no flag stops it. So
run it from a copy without that directory. `<tmp>` is a new directory outside
the repo that only you can read, from `mktemp -d`:

```sh
git archive -o <tmp>/repo.tar HEAD && mkdir <tmp>/copy &&
  tar -xf <tmp>/repo.tar -C <tmp>/copy &&
  find <tmp>/copy -iname .agents -prune -exec rm -rf {} +
```

If that succeeds, write the brief into `<tmp>/copy`, under a name the repo doesn't
use, and run:

```sh
cd <tmp>/copy && agy --mode plan --model <model> --effort <effort> \
  -p "Report only. Do not write a plan or ask for approval. Follow the brief in <brief file>." \
  > <report file>
```

- Delete `<tmp>` once you have the report.
- Never attach the original repo with `--add-dir`: that starts its servers too.
- Keep `--mode plan`. Without it the agent writes files, even with `--sandbox`.
- Keep the "Report only" wording. Without it the agent can exit 0 with a plan
  to approve, which is a failed run.
- Point it at the brief file. Text passed to `-p` shows in the process list.
- It can't run commands unattended, and the copy holds only committed files. So
  paste the `git diff` output and any untracked files into the brief.
