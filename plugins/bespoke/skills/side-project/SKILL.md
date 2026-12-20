---
name: side-project
description: >
  Use when bootstrapping a new personal or public side project with parallel agent streams and a
  heavy testing ladder: a TypeScript Effect UI app on devenv, pnpm and Vite, with Worktrunk
  worktree streams, a deciduous decision graph, public-repo leak scanning and an optional Fizzy
  mirror. Triggers on "set up a side project", "new side project with parallel streams",
  "bootstrap a public TypeScript Effect project", "add worktree streams and a testing ladder to
  this repo". Do NOT use for a plain AGENTS.md, justfile and direnv bootstrap without streams or
  the TypeScript profile (that's bootstrap-project), for a standards and CI start from a template
  (that's project-startup), or for one piece of an established repo (CI only, that's setup-ci;
  README only, that's writing-readmes; committing, that's committing-work).
metadata:
  visibility: public
  version: 0.1.0
---

# Side project

Layers on `bootstrap-project`, the way bootstrap-project layers on `project-startup`. Bootstrap
gives the common base: AGENTS.md, living docs, jj, Worktrunk, the tracker contract and the optional
Fizzy mirror. This skill adds the `typescript-effect` profile, parallel streams, deciduous, public-repo
hygiene, the testing ladder, and two optional references (Smithers and an analytics companion). Use
it on an empty or near-empty repo. Ask before touching any file that already holds real content.

Paths are relative to this skill's directory:

- `references/` holds this skill's docs and templates. `ts-*` files are the typescript-effect profile.
  `behaviors/` and `issue-templates/` are files to copy as they are.
- `../bootstrap-project/` is the sibling, abbreviated **BP**. Its `SKILL.md` and `references/` supply
  the base templates, and its `fizzy_sync.py` and `test_fizzy_sync.py` are used here.

If `../bootstrap-project` does not resolve (for example, a symlinked install), run `realpath` on this
skill's directory first and use the sibling next to the real path.

## Inputs

Ask for anything missing. Defaults are in brackets.

| Input | Notes |
|---|---|
| Repo path | Absolute. |
| Description | One line, under 120 characters, with no double quotes or backslashes (it lands in `package.json`). |
| GitHub owner | The account that owns the remote, for example `example`. |
| Visibility | [`public`] or `private`. Public changes the rules (see Constraints). Check with `GH_TOKEN=$(gh auth token --user <owner>) gh repo view <owner>/<repo> --json visibility`. |
| Profile | `typescript-effect`. The other profiles belong to bootstrap-project. |
| Plugin marketplace | Opt-in, [none]. The marketplace name and repo for `.claude/settings.json`. The name can itself be a leak term, so write it only on the owner's word. |
| Fizzy board URL | Optional: `https://app.fizzy.do/<account>/boards/<board>`. The mirror is off by default on a public repo. |
| Smithers spike | Optional, [no]. See `references/smithers.md`. |
| Analytics companion | Optional, [no]. Recommend it once data work starts. See `references/analytics-companion.md`. |
| License | Public repos only. Never guess. |

Placeholders in the templates, replaced as plain text: `{{repo}}` (directory name, which must be a
valid npm name: lowercase, no spaces), `{{description}}`, `{{gh_account}}` (the GitHub owner). After
substitution, `grep -rn '{{' <repo>` must find only the `{{ primary_worktree_path }}` lines in
`.config/wt.toml`. That is Worktrunk's own variable, not a placeholder. Any other hit is an unfilled
placeholder.

## Preconditions

- **Base present?** `test -f ../bootstrap-project/SKILL.md` and
  `test -f ../bootstrap-project/references/fizzy_sync.py`. If either is missing, stop. Unlike the
  project-startup fallback, this skill cannot do its job without the base.
- **project-startup present?** BP's [PS] steps need `../project-startup/`. If it is missing, follow BP's
  own fallback and list the skipped items under SETUP.
- **Tools:** `git gh jj wt deciduous direnv just node pnpm bun python3`. Install a missing one with nix,
  npm, cargo, uv, pipx or a reviewed official installer. Never Homebrew. If it cannot be installed, skip
  the step and report it. `jj` must be 0.46 or newer only for the Smithers spike.
- **New directory:** `git init -b main`. CI triggers on `main`.
- **Signing:** commits must be signed (BP Phase 5). If signing is not configured, stop and ask.
- **Owner's direnv setup:** `use devenv` needs devenv's direnv helper, installed once per machine by the
  owner (see `references/typescript-effect.md`).

## Phase 1: Inspect (no writes)

- As BP Phase 1: `git status`, `git remote -v`, `git log -1`, `ls -la`. Never overwrite. Merge into an
  existing file or keep it and report the difference.
- Find a sibling public project that has a `.leak-terms.local`, for Phase 4. Do not print its contents.
- Check `direnv --version`, `devenv --version`, `node --version` and `bun --version`. Node 22 and Bun
  come from devenv once the shell loads.

## Phase 2: Base, via bootstrap-project (commit 1)

Follow BP Phases 1, 2 and 4, and BP's Constraints, with these exceptions. The files in the override
table come from this skill instead. Skip BP Phase 3, because its scaffold and justfile are python.

| File | Use this, not BP's |
|---|---|
| `AGENTS.md` | `references/ts-AGENTS.md.tmpl` |
| `.agents/behaviors/README.md` | `references/behaviors/README.md` |
| `.agents/behaviors/<name>/BEHAVIOR.md` | `references/behaviors/<name>/BEHAVIOR.md` (six: parallel-streams, commit-early-often, human-only-gates, public-repo-hygiene, decision-recording, package-management) |
| `.envrc` | `references/ts-envrc` |
| `.env.example` | `references/ts-env.example` |
| `.config/wt.toml` | `references/ts-wt.toml` |
| `.gitignore` | BP's rules that apply, plus `references/ts-gitignore-additions`. Skip BP's python rules |
| `.claude/settings.json` | Do not create it here. `deciduous init` creates it in Phase 4. If the marketplace was opted in, add its block after init and check that the deciduous hooks are still present |

Also from BP Phase 2: `CHANGELOG.md`, the living docs, `architecture.md`, and
`.github/pull_request_template.md`. Write `CLAUDE.md` as exactly `@AGENTS.md` for now. Phase 4 adds the
deciduous block.

- **Do not run `direnv allow`.** Unlike BP Phase 2, the owner runs it, because it approves the
  `.envrc` you just wrote. See Phase 6.
- **jj:** `jj git init --colocate` in the primary worktree only. Then `jj st` is clean. No `.jj` in any
  worktree. See `references/parallel-streams.md`.
- Commit (BP Phase 5 rules). Header: `chore(setup): add agent guide and stream config`.

## Phase 3: Scaffold, profile `typescript-effect` (commit 2)

1. `devenv.nix` and `devenv.yaml` from `ts-devenv.nix` and `ts-devenv.yaml`.
2. `package.json` from `ts-package.json.tmpl`. Fill `{{repo}}` and `{{description}}`, then check it parses
   as JSON. Every devDependency is pinned here, so streams never edit it. `references/typescript-effect.md`
   has the table and the lockstep rule for `effect` and `@effect/*`.
3. `tsconfig.json` from `ts-tsconfig.json`. Keep `exactOptionalPropertyTypes`: Effect UI requires it.
4. `justfile` from `ts-justfile`. `scripts/serve.mjs` from `ts-serve.mjs`. `scripts/leak-scan.sh` from
   `ts-leak-scan.sh`, then `chmod 755`.
5. `.mcp.json` from `ts-mcp.json`. Keep the `deciduous` entry. Delete the `fizzy` entry if no board was given.
6. `.github/workflows/check.yml` from `ts-check.yml`. Check the current major versions of
   `actions/checkout`, `pnpm/action-setup`, `actions/setup-node`, `oven-sh/setup-bun` and
   `extractions/setup-just` before pinning. The reference repo's versions are from 2026-12-19.
7. `src/index.ts` (`export {}`) and `test/smoke.test.ts`, one passing vitest assertion. Without a file
   under `src/`, `tsc` has no inputs and fails. (`references/typescript-effect.md`, "First files".)
8. `README.md` in Standard Readme form, with Install `direnv allow && just setup`, Contributing pointing
   at AGENTS.md, and License from the owner or `TBD` with a SETUP item.
9. Once the owner has run `direnv allow` (Phase 6), `direnv exec . pnpm install` creates `pnpm-lock.yaml`.
   Then `just check-lock`. If it fails, follow the package-registry steps in
   `references/public-hygiene.md`.
10. Commit (BP Phase 5 rules). Header: `chore(setup): scaffold typescript-effect profile`.

## Phase 4: Tracker, decisions, leak terms (commit 3)

1. BP Phase 4: `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, `docs/agents/domain.md`.
   Use the GitHub owner and repo name. The `## Agent skills` block is already in AGENTS.md.
2. Issue templates from `references/issue-templates/` go to `.github/ISSUE_TEMPLATE/`.
3. Labels: BP's list, created with `gh label create --force`. That is an outward write, so the owner
   runs it or approves it. Skip it if there is no remote yet, and list it under SETUP.
4. Fizzy, only if a board was given: copy `../bootstrap-project/references/fizzy_sync.py` to
   `scripts/fizzy_sync.py` and `test_fizzy_sync.py` to `scripts/`. The justfile's Fizzy recipes already
   pass `--no-comment`. The owner adds `FIZZY_API_TOKEN` to `.env.local`. Do not create `.fizzy-map.json`:
   the first real sync creates it.
5. deciduous: `deciduous init --claude --no-server` in the primary worktree (see
   `references/deciduous.md`). Then move `@AGENTS.md` to line 1 of `CLAUDE.md`, because init leaves the
   first line alone. Then merge the marketplace block into `.claude/settings.json` if one was opted in, and
   check that the deciduous hooks are still there.
6. Decide, with the owner, two deciduous settings. Keep or delete `.github/workflows/cleanup-decision-graphs.yml`.
   For a public repo, set `[transcript] auto_import = false` in `.deciduous/config.toml` unless the owner
   says otherwise. Both are in `references/deciduous.md`.
7. `.leak-terms.local`: copy it from the sibling project, then `chmod 600`. Never print it. Verify with
   `git check-ignore -v .leak-terms.local`.
8. `.env.local` (gitignored, `chmod 600`): write `LEAK_TERMS_REQUIRED=1`. If a Fizzy URL was given, also
   write `FIZZY_ACCOUNT` and `FIZZY_BOARD`, parsed from it, and leave `FIZZY_API_TOKEN` blank for the owner.
9. Commit (BP Phase 5 rules). Header: `chore(setup): add tracker, decisions and leak scan`. Stage by name,
   and check `git diff --cached --name-only` first. `.leak-terms.local` and `.env.local` must not appear.

## Phase 5: Parallel streams (owner gates, no commit)

- Worktrunk pre-start hooks (`.config/wt.toml`) need approval before any stream can start. **The owner**
  runs `wt config approvals add` in a real terminal, where it prompts. Claude Code's `!` prompt is not
  interactive, so it cannot answer. `--yes` skips the prompt, so the owner uses it only after reading
  `.config/wt.toml`. An agent never runs either form.
- After approval, a stream starts with `just stream <type>/<slug>`. A subagent gets a worktree created
  first, and its absolute path in the prompt. Never the Agent tool's `isolation: "worktree"`.
- The rules are in `references/parallel-streams.md`.

## Phase 6: Gate and hand-off

- **Owner:** `direnv allow` in a terminal (this approves the `.envrc`). Then `direnv exec . just setup`,
  and `just --list`.
- `direnv exec . just check` exits 0. The skeleton runs typecheck, the smoke test, the leak scan and the
  lock check. Test-scripts and test-tear are skipped until files exist for them.
- `git check-ignore -v .env.local .envrc.local .leak-terms.local` shows all three ignored.
  `git check-ignore .envrc .env.example` shows nothing.
- `grep -rn '{{' <repo>` finds only the wt variable (see Inputs).
- `git status` is clean after the three commits. `jj st` is clean in the primary.
- Report: files created, BP or [PS] steps skipped, the commit list, and the SETUP list. SETUP covers:
  the license; `FIZZY_API_TOKEN`; the labels, if no remote existed; the repo description; `workflow` token
  scope (BP Pitfalls); `direnv allow`; devenv's direnv helper (once per machine); `wt config approvals add`
  (owner, terminal); `just browsers` (once per machine, before `just test-ui`); `/mcp` sign-in for Fizzy;
  the cleanup-workflow and transcript decisions; and the marketplace, if one was opted in.

## Constraints

- **Public repo:** everything in BP's Constraints, and `references/public-hygiene.md`. No hosts, IDs,
  emails, tokens, keys, personal paths or private terms in tracked files or commit messages.
- **Human-only gates** (`references/behaviors/human-only-gates`): hook approvals, `direnv allow` for the
  agent's own `.envrc`, logins and tokens, pushes and PRs, label creation, writes to a shared board,
  `nix profile` changes, and the owner's direnv helper. Name the action and stop at the gate.
- **Outside this repo:** do not edit the user's global agent config, `~/.gitconfig`, `~/.config/direnv`,
  the nix profile, or any other repo.
- **Commits:** signed, header-checked, Problem/Solution body, with the attribution trailer the
  organization's tooling requires. Never `--no-verify`, and never skip a hook by any other route.
- **Subagents** never merge, push, or commit `.deciduous/graph.json`.

## Pitfalls

- **Commit-msg hook in linked worktrees.** The repo's commit-msg hook reads `/dev/tty` and runs
  `.git/hooks/commit-msg.py` by a relative path. In a linked worktree `.git` is a file, so that path
  fails. A non-interactive shell has no tty either. Do not work around it with `--no-verify`, a
  `core.hooksPath` override, or a copied repo. Check the message with the same rule script by hand, and
  report the commit as blocked for the owner to finish. Found while writing this skill.
- **`.env*` glob:** a `.env*` rule also ignores `.envrc` and `.env.example`. Name `.env.local`,
  `.envrc.local` and `.leak-terms.local` explicitly.
- **`{{ primary_worktree_path }}`** in `.config/wt.toml` is Worktrunk's variable. The grep check excludes it.
- **package.json:** `{{description}}` must not contain quotes or backslashes, or the JSON breaks.
  `{{repo}}` must be a valid npm name even though the package is private.
- **`deciduous init`** leaves CLAUDE.md's first line alone, so put `@AGENTS.md` there yourself. It merged
  into an existing `.claude/settings.json` in a scratch test, but check that your entries survived.
- **`cachix.enable = false`** in `devenv.nix`. Without a trusted-user entry, devenv evaluation fails.
- **Lockfile:** a private npm proxy in the user's `.npmrc` can leak into `pnpm-lock.yaml`. `just check-lock`
  catches it. Never hand-edit the lock.
- **`wt merge`** squashes by default. Use `wt merge --no-squash --stage none`.
- **Hook approval** is per project, and again after every change to `.config/wt.toml`.
- **zsh** does not word-split `set -- $pair`. Write loops in bash.
- **Homebrew:** never. Not for a tool, not as a fallback, not in a suggestion.
- **Fizzy re-runs:** never delete `.fizzy-map.json` to force a re-sync. That duplicates every card.
- **Smithers:** keep it in a sandbox until proven, and check the `effect` pin first (`references/smithers.md`).

## Changelog

### 0.1.0

- Initial version. Layers on bootstrap-project. Adds the `typescript-effect` profile (devenv, pnpm, Vite,
  Effect UI, a `@effect/platform-node` production host, the pinned dependency set), parallel streams
  (jj in the primary, Worktrunk for git worktrees, hook approval by the owner), deciduous, public-repo
  hygiene (leak scan, `check-lock`, opt-in marketplace), the testing ladder, Fizzy over MCP and CLI, and
  two optional references (Smithers as a spike, and an analytics companion repo).
