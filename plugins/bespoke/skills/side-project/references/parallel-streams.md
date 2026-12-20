# Parallel streams

How several agents (and the owner) work on one repo at once without colliding. The behavior spec
is `.agents/behaviors/parallel-streams/BEHAVIOR.md`; this file is the setup and the gotchas.

## Why this shape

- **jj** is the primary VCS, but **Worktrunk** (`wt`) drives *git* worktrees and has no jj
  workspace support. So jj is colocated in the primary worktree only, and every child worktree is
  plain git.
- A second `.jj` inside a worktree is a broken state. Never create one.
- `jj` never runs git hooks. Commits made through jj skip the repo's commit-msg checks, so check
  the message by hand (see committing-work) before `jj describe`.

## Setup (primary only, once)

1. `jj git init --colocate` in the primary worktree, then `jj st` is clean.
2. Commit `.config/wt.toml` (from `ts-wt.toml`).
3. **Hook approval is the owner's.** Worktrunk asks before running project hooks. The owner runs
   `wt config approvals add` **in a real terminal**, where it prompts (`--all` shows every command).
   Claude Code's `!` prompt is not interactive, so it cannot answer. `--yes` skips the prompt, so use
   it only after the owner has read `.config/wt.toml`. An agent never runs either form.
4. Re-approval is needed after every change to `.config/wt.toml`.

## Starting a stream

- Owner or primary agent: `just stream <type>/<slug>`, which runs
  `wt switch --create <type>/<slug> --no-cd`. The pre-start hooks link `.env.local` and
  `.leak-terms.local` from the primary, run `direnv allow` and `pnpm install --frozen-lockfile`.
- Subagents: create the worktree **first**, then pass its absolute path in the prompt. Never use
  the Agent tool's `isolation: "worktree"`: it makes a throwaway branch outside this scheme.
- Types: `feat/`, `fix/`, `test/`, `chore/`, `docs/`. Worktrees are siblings named
  `<repo>.<type>-<slug>`.

## Inside a stream

- git only. Stage by name (`git add <file>`), never `git add -A` or `git add .`.
- One green step per commit: `just check` before each commit (commit-early-often).
- Do not commit `.deciduous/graph.json` from a stream (see deciduous.md).
- A stream never runs `git push`, `wt merge`, `wt remove` on another stream, or `gh label create`.

## Merging

- Run `wt merge --no-squash --stage none` from the stream's worktree when it is green. The
  pre-merge hook runs `just check`. `--no-squash` keeps the small commits. The default squashes
  everything into one commit, and `--stage` defaults to staging all changes, which can sweep up
  stray files. `--stage none` stages nothing.
- Rebase onto `main` if it moved. Never merge `main` into a stream.
- Merges are local. Pushing and opening PRs are the owner's (human-only-gates).
- `wt merge` **refuses** while `.deciduous/graph.json` has uncommitted changes from another
  session. Commit or revert the primary's graph change first, then retry.
- Remove the worktree with `wt remove` after a successful merge.

## One owner for shared files

These change on main, or in a stream whose purpose is that change, and the stream says so on the
deciduous board first:

- `package.json`, `pnpm-lock.yaml`
- `tsconfig.json`, `vite.config.ts`, `justfile`, `.config/wt.toml`
- `.github/workflows/`, `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, `.gitattributes`
- `.deciduous/graph.json` (the primary commits it, nobody else)

## Recovery

- **Lockfile conflict:** take main's `pnpm-lock.yaml`, rerun `pnpm install --frozen-lockfile` in
  the stream, and commit only the change the stream needs.
- **Two streams changed the same file:** the later one rebases and resolves. If that is not
  trivial, stop and post on the board.
- **A stream that cannot finish today:** commit what is green, merge it as a smaller piece, and open
  an issue for the rest.
- **Hook not approved:** the stream stops. Ask the owner to run the approval in a terminal.

## Failure modes it prevents

- Two agents rewriting the lockfile in parallel.
- A second `.jj` inside a worktree.
- Long-lived branches that drift from main, and squashed history that hides the steps.
- A subagent merging or pushing on its own.
