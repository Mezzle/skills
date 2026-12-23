# CLI routes

Read-only commands for each lab's own agent, checked on 23 December 2026. Run
them from the root of the repo, with the brief in a file.

## OpenAI: Codex CLI

```sh
codex exec --sandbox read-only --ephemeral --no-subagents \
  -m <model> -c model_reasoning_effort=<effort> -o <report file> - < <brief file>
```

## Anthropic: Claude Code

```sh
claude -p --permission-mode plan --permission-prompts none \
  --model <model> --effort <effort> < <brief file> > <report file>
```

## Google: Antigravity CLI

```sh
agy --mode plan --model <model> --effort <effort> --add-dir <brief directory> \
  -p "Report only. Do not write a plan or ask for approval. Follow the brief in <brief file>." \
  > <report file>
```

- Keep `--mode plan`. Without it the agent writes files, even with `--sandbox`.
- Keep the "Report only" wording. Without it the agent can exit 0 with a plan
  to approve, which is a failed run.
- Point it at the brief file. Text passed to `-p` shows in the process list.
- It can't run commands unattended, so paste the output of `git diff` and the
  like into the brief.
