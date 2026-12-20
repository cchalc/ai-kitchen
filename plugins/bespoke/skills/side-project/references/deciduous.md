# deciduous: the decision graph

deciduous records the reasoning behind a project's choices in `.deciduous/graph.json`, which is
committed with the code. The behavior spec is `.agents/behaviors/decision-recording/BEHAVIOR.md`.
This file is the setup and the traps. Versions checked on deciduous 1.2.0.

## Install and init (primary only)

1. Install deciduous with the machine's existing tools (nix, cargo, or the official installer). Never
   Homebrew.
2. `deciduous init --claude --no-server` in the primary worktree. It creates:
   - a deciduous block in `CLAUDE.md`
   - `.claude/` hooks, commands, skills and `agents.toml`
   - `.deciduous/config.toml`, `.deciduous/graph.json` and local files under `.deciduous/`
   - `.gitattributes`: `.deciduous/graph.json merge=deciduous`
   - `.gitignore`: `.deciduous/*` with the two exceptions for `config.toml` and `graph.json`
   - `.github/workflows/cleanup-decision-graphs.yml` (see below)
3. It does **not** create `.mcp.json`. `ts-mcp.json` already carries the `deciduous` entry
   (`{"command": "deciduous", "args": ["mcp"]}`).
4. **`CLAUDE.md` first line.** `init` appends its block but leaves the first line alone. It must read
   exactly `@AGENTS.md`. If the file starts with a heading, delete the heading. This was checked on a
   scratch repo: the heading survived `init`.
5. Do not duplicate the `.deciduous/*` rules in `ts-gitignore-additions`. `init` writes them.
6. Restart the session after `init`. The logging instructions and MCP tools load at start.

`--no-server` keeps the graph in the repo. There is no shared server to run or configure.

## The cleanup workflow: ask the owner

`cleanup-decision-graphs.yml` runs after a PR merges. It acts only when decision-graph PNG or DOT
files exist in the repo. In that case it opens a cleanup PR and enables auto-merge on it. If you do
not render PNG graphs it does nothing. If you do, it merges a change without a human looking. Keep
it only if the owner wants automatic merges; otherwise delete it. The reference repo keeps it.

## Who logs, and from where

- **Log from the primary checkout only**, passing `-b <branch>` and `--commit <hash>`. Each worktree
  has its own database, so logging from a stream writes to a graph the primary never sees.
- **Subagents report decisions** in their final message. The primary logs them.
- **Streams never commit `.deciduous/graph.json`.** The primary commits it, in its own commit, for
  example `chore(graph): log decisions for <stream>`.
- **Coordination** between agents goes on the board, not in files:
  `deciduous board post --as <label> -s "subject" -m "body"`, with `DECIDUOUS_AGENT_LABEL` set to the
  stream name. `deciduous board read --unanswered <label>` at start and before finishing. Board
  messages are not graph nodes and are not committed.

## Traps in a public repo

- **Prompts are published.** The CLAUDE.md block asks for verbatim user prompts. In a public repo
  those prompts are committed in `graph.json`. Before a graph commit, run `just leak-scan`, and
  redact any prompt that holds private context. Log a generic summary instead, or nothing.
- **Transcript import.** The `SessionEnd` hook runs `deciduous transcript import --hook`, which
  derives goals, actions and outcomes from the whole session and writes them into `graph.json`. For
  a public repo, set `[transcript] auto_import = false` in `.deciduous/config.toml` and import
  sessions deliberately, after reading them. The owner decides.
- **Tombstones.** Deleting a node leaves a tombstone in `graph.json` that keeps the node's title. If
  a leaked term was in a title, replace it in the tombstone before you commit, then run the leak scan.
- **Collisions.** `wt merge` refuses while the primary has uncommitted graph changes from another
  session. See parallel-streams.md.
- **Shell.** Write loops in bash (a `#!/usr/bin/env bash` recipe, or `bash -c`). zsh does not
  word-split a variable, so `set -- $pair` misbehaves there.

## Edge types

`option -> decision` uses `-t chosen` or `-t rejected`. Use `-t blocks` and `-t enables` when one
node waits on or makes possible another. `leads_to` is the fallback.
