---
name: bootstrap-project
description: >
  Use when bootstrapping, scaffolding, or setting up a new or near-empty repo the ai-kitchen
  house way: AGENTS.md as the canonical agent guide, jj and Worktrunk, a justfile, a direnv
  environment, a GitHub issue-tracker contract for the mattpocock skills, and an optional
  one-way Fizzy mirror. Triggers on "bootstrap this repo", "set up a new project with our
  conventions", "scaffold this repo like ai-kitchen", "add AGENTS.md, a justfile and direnv
  to this repo". Do NOT use for one piece of an established repo (CI only, that's setup-ci;
  README only, that's writing-readmes; ignore rules only, that's gitignore; committing, that's
  committing-work), do NOT use for a plain project start from a template with dev standards,
  CI and a license (that's project-startup), and do NOT use for a TypeScript side project with
  parallel agent streams and a testing ladder (that's side-project).
metadata:
  visibility: public
---

# Bootstrap project

Wraps the `project-startup` skill. It takes the standards, the scaffold merge and the CI from
there, and adds what that skill lacks: AGENTS.md as the canonical agent guide, jj and
Worktrunk, a justfile, a direnv environment, the GitHub tracker contract that the mattpocock
skills read, and an optional Fizzy mirror. Use it on an empty or near-empty repo. Ask before
touching any file that already holds real content.

Paths in this file are relative to this skill's directory:

- `references/` is this skill's own templates.
- `../project-startup/` is the sibling skill: `SKILL.md`, `references/`, and
  `scripts/merge_scaffold.py`. Abbreviated below as **PS**.

If `../project-startup` does not resolve (for example, a symlinked install), run
`realpath` on this skill's directory first and use the sibling next to the real path.

## Inputs

Ask for anything missing. Defaults are in brackets.

| Input | Notes |
|---|---|
| Repo path | Absolute. |
| Description | One line, under 120 characters. |
| GitHub owner | The account or org that owns the remote, for example `example`. |
| Visibility | Public or private. Public changes the rules (see Constraints). Check with `GH_TOKEN=$(gh auth token --user <owner>) gh repo view <owner>/<repo> --json visibility`. |
| Language profile | [`python-uv`], `rust`, or `none`. |
| Fizzy board URL | Optional: `https://app.fizzy.do/<account>/boards/<board>`. |
| License | Public repos only. Never guess. |

Placeholders in the references, replaced as plain text: `{{repo}}` (directory name), `{{pkg}}`
(directory name with `-` turned into `_`), `{{dist}}` (directory name), `{{description}}`,
`{{gh_account}}` (the GitHub owner), `{{fizzy_board_url}}`. After substitution,
`grep -rn '{{' <repo>` must find nothing.

## Preconditions and fallback

- **project-startup present?** `test -f ../project-startup/SKILL.md`. If it is missing, skip the
  steps marked [PS] (copied standards, the merge script, `check.yml`, the PR template,
  CHANGELOG, the README standard). Write everything else, and list each skipped item under
  SETUP in the report.
- **mattpocock-skills plugin present?** `claude plugin list`. The tracker docs written here are
  self-contained, so write them anyway. Say that the skills will not run until the plugin is
  installed.
- **Tools:** `git gh uv direnv just jj wt`. Install a missing one with nix, uv, npm or pipx,
  never Homebrew. If it can't be installed, skip the step and report it.
- **New directory:** `git init -b main`. CI triggers on `main`, so use that name even if the
  machine's default branch differs.

## Phase 1: Inspect (no writes)

- `git -C <repo> status --porcelain`, `git remote -v`, `git log -1` (is there a commit yet?),
  `ls -la <repo>`.
- For every file this skill would create, check whether it exists. Never overwrite. If a file
  exists, merge into it (add the missing lines or section) or keep it and report the difference.
  `../project-startup/scripts/merge_scaffold.py` does this for scaffold trees: dry run first,
  then `--apply`. It never writes protected paths (CLAUDE.md, .envrc, living docs, CHANGELOG.md,
  the PR template), so create those by hand, and only when absent.

## Phase 2: Standards (commit 1)

[PS] Follow `../project-startup/SKILL.md` step 2, with the `public` profile from
`../project-startup/references/profiles.md`:

- `.claude/settings.json`: `extraKnownMarketplaces.ai-kitchen` =
  `{"source": {"source": "github", "repo": "example/ai-kitchen"}}`, and `enabledPlugins` set
  to `true` for `core@ai-kitchen` and `bespoke@ai-kitchen`. Replace `example/ai-kitchen` with the
  marketplace repo you install the standards from.
- `.gitignore`: append `../project-startup/references/gitignore-additions`, plus `.env.local`,
  `.ruff_cache/`, `.pytest_cache/`, `__pycache__/`, `.coverage`, `htmlcov/`. Never add a `.env*`
  glob (see Pitfalls).
- `.github/pull_request_template.md` from `../project-startup/references/github/pull_request_template.md`.
- `CHANGELOG.md`: Keep a Changelog, with `## [Unreleased]` and `### Added` listing the bootstrap.
- `checkpoint.md`, `tasks.md`, `lessons.md`: from `../project-startup/references/living-docs.md`.
  Change "project-startup" in the text to "bootstrap-project".
- `architecture.md`: `# Architecture`, then one line saying it records why the repo is shaped
  this way, one section per decision.

This skill's own files:

- `CLAUDE.md`: exactly `@AGENTS.md`. AGENTS.md carries the content, so do not use
  `../project-startup/references/CLAUDE.md.tmpl`.
- `AGENTS.md`: from `references/AGENTS.md.tmpl`. It already ends with the `## Agent skills` block.
- `.envrc`: from `references/envrc.tmpl`. It uses devenv when `devenv.nix` exists, otherwise an
  out-of-source uv venv. Then `direnv allow`.
- `.agents/behaviors/README.md`: from `references/behaviors-README.md.tmpl`.
- `.config/wt.toml`: copy `references/wt.toml`. Its pre-merge hook runs `just check`.
- jj: `jj git init --colocate`, in the primary worktree only. Then `jj st` should be clean.
  No second `.jj` in any worktree.

Commit (see Phase 5). Standards go in first so the scaffold lands in a repo that already has its
agent config.

## Phase 3: Scaffold, by profile (commit 2)

**`python-uv`:**

- Write the base layout from `../project-startup/references/minimal-layout.md`: `pyproject.toml`,
  `.python-version`, `src/{{pkg}}/__init__.py`, `tests/test_smoke.py`. Skip its Makefile, because
  the justfile replaces it, and its lint and test targets become recipes. Its dev group
  (pytest, pytest-cov, pyright, ruff) is what the justfile recipes need.
- `justfile`: from `references/justfile.tmpl`. If no Fizzy board is used, delete the FIZZY section.
- `.env.example`: from `references/env.example.tmpl`.
- `.env.local` (gitignored, mode 600). If a Fizzy URL was given, write `FIZZY_ACCOUNT` and
  `FIZZY_BOARD`, parsed from it. Write only the two ids. Leave `FIZZY_API_TOKEN` blank for the
  user.
- **README first.** Write `README.md` (below) before the first sync: `pyproject.toml` sets
  `readme = "README.md"`, and the build fails without it.
- `direnv exec . uv sync --all-groups`, which creates `uv.lock`. Then `just check-lock`.
- If `check-lock` reports a non-public host (a private index set in your user-level uv config),
  run `just lock`, then write `export UV_FROZEN=1` to `.envrc.local` **before any `uv run`**.
  Without it, `just check` re-locks to the private host again and the gate fails. Then `just check`.
- [PS] `.github/workflows/check.yml`: from `../project-startup/references/github/check.yml`. Change
  the make calls to just: `just setup`, `just lint`, `just test`, and install just with
  `extractions/setup-just` (check its current major version before pinning). Keep
  `uv lock --check`, `UV_LOCKED`, and the whitespace and link jobs.
- `README.md`, if absent: Standard Readme. Title, a one-line description, Install
  (`direnv allow && just setup`), Usage, Contributing (points to AGENTS.md), License (the user's
  choice, or `TBD` with a SETUP item). Do not invent a license.

**`rust`:** `cargo init` only if the repo is empty. Justfile bodies become `cargo fmt --check`,
`cargo clippy -- -D warnings` and `cargo test`. `.envrc` uses devenv if `devenv.nix` exists, and
has no venv lines. Drop the lock recipes.

**`none`:** the justfile keeps `setup`, `lint`, `fmt`, `test`, `check` and the fizzy recipes, with
the bodies replaced by `@echo "not configured"`. `check` must still exit 0.

## Phase 4: Tracker (commit 3)

- `docs/agents/issue-tracker.md`: from `references/issue-tracker.md.tmpl`.
- `docs/agents/triage-labels.md`: from `references/triage-labels.md.tmpl`.
- `docs/agents/domain.md`: from `references/domain.md.tmpl`. Single-context. Do not create
  `CONTEXT.md` or `docs/adr/`. The domain-modeling skill creates them lazily.
- `## Agent skills` block: already in AGENTS.md. If AGENTS.md existed, update the block in place
  rather than appending a second one.
- Labels (network, needs the GitHub remote to exist, skip in dry runs):
  `gh label create <name> --force --repo <owner>/<repo>` for `needs-triage`, `needs-info`,
  `ready-for-agent`, `ready-for-human`, `wontfix`, `wayfinder:map`, `wayfinder:research`,
  `wayfinder:prototype`, `wayfinder:grilling`, `wayfinder:task`.
- Fizzy mirror (only if a board was given): copy `references/fizzy_sync.py` to
  `scripts/fizzy_sync.py` and `references/test_fizzy_sync.py` to `scripts/`, then run
  `python3 scripts/fizzy_sync.py --help`. Add `FIZZY_API_TOKEN` to `.env.local` yourself.
  On a public repo, add `--no-comment` to the `fizzy-sync` and `fizzy-dry` recipes, so the mirror
  never comments on GitHub. `python3 -m unittest discover -s scripts -p 'test_*.py'` runs the
  offline tests (no network, no gh). Run `just fizzy-check` only with the user's OK. Never run
  `just fizzy-sync` without the user's OK: it writes to a shared board, and without `--no-comment`
  it comments on every open issue.

## Phase 5: Commits

- **Branch.** If the repo has no commits, the first commit goes on `main`. Otherwise create
  `<username>/project-setup` from the default branch (committing-work: `<username>/<issue-id>-...`
  when there is an issue).
- **Signed.** Commits must be signed. With git, `git commit -S` (or `commit.gpgsign`). With jj,
  configure `signing.backend` and `signing.key` in the repo's jj config to match your git signing
  setup, then `jj sign -r @` before publishing. If signing isn't configured, stop and ask. Never
  commit unsigned.
- **Header vs. a repo hook.** If the repo's git hooks enforce a header format, follow it. The
  common one, a commit-msg hook, requires `type(scope): description`, with type in
  feat|fix|docs|style|refactor|perf|test|chore, a non-empty scope, a header of 50 characters or
  fewer, and an empty second line. Bootstrap commits use `chore(setup): <imperative>`. Issue work
  uses `<type>(<scope>): <imperative>`, with `Refs: #N` (or `Closes: #N`) as the first body line,
  followed by Problem/Solution. jj does not run git hooks, so run the repo's hook by hand on the
  message file before `jj describe`. Never `--no-verify` to get past a hook.
- **Body** (committing-work): a `Problem:` paragraph and a `Solution:` paragraph, wrapped at 72.
  End with the attribution trailer your organization requires, if it requires one.
- **Split by path.** Before each commit, `git diff --cached --name-only` (or `jj st`). An earlier
  `git add` leaves files staged, and then the next commit swallows them.

Example, commit 1:

```
chore(setup): add dev standards and agent config

Problem: the repo has no agent guide, living docs, or dev-standards
wiring, so every session starts from scratch.

Solution: add AGENTS.md as the canonical guide (CLAUDE.md imports it),
the living docs, the dev-standards plugin settings, the direnv env and
the Worktrunk pre-merge hook.
```

Commit order: 1 standards, 2 scaffold, 3 tracker and Fizzy. Do not push, and do not open a PR
unless the user asks. A PR description ends with the attribution line your organization requires.

## Phase 6: Gate and hand-off

- `direnv allow`, then `just setup` (python). `just --list` shows the recipes. `just check` exits 0.
- `git check-ignore -v .env.local .envrc.local` shows both ignored. `git check-ignore .envrc
  .env.example` shows nothing (not ignored).
- `git status` is clean after the three commits. `jj st` is clean.
- Report: files created, [PS] items skipped, and the SETUP list. The SETUP list covers the
  license, FIZZY_API_TOKEN, labels (if no remote yet), the repo description, and the `workflow`
  token scope (see Pitfalls).

## Constraints

- **Public repo:** no hosts, workspace or account IDs, emails, tokens or keys in tracked files.
  The Fizzy board URL goes only into `.env.local`. Mirroring to Fizzy is off by default on a
  public repo. If the owner enables it, the mirror runs with `--no-comment`: card URLs (which
  carry the workspace slug) must never be posted to GitHub comments. Ask first either way.
- The repo is canonical for its own config. Do not edit the user's global agent config, the
  ai-kitchen checkout, or any other repo while bootstrapping.

## Pitfalls

- **Homebrew:** never. Not for a tool, not as a fallback, not in a suggestion.
- **Multiple gh accounts:** when several are logged in, run `GH_TOKEN=$(gh auth token --user <acct>) gh ...`.
  Pin the account in `.envrc.local` for the repo.
- **`workflow` token scope:** pushing `.github/workflows/` needs the `workflow` scope on the
  token. If the push is rejected for that, the user runs `gh auth refresh -s workflow --user <acct>`.
- **`.env*` glob:** a `.env*` rule in `.gitignore` also ignores `.envrc` and `.env.example`. Name
  `.env.local` and `.envrc.local` explicitly, and verify with `git check-ignore`.
- **`.envrc` is committed;** `.envrc.local` and `.env.local` are gitignored.
- **mattpocock commands:** some skills (for example `to-spec` and `wayfinder`) set
  `disable-model-invocation`, so the user invokes them as `/mattpocock-skills:<name>`. The bare
  name `research` collides with other plugins' skills in some setups, so use
  `/mattpocock-skills:research`.
- **jj:** colocated in the primary worktree only. Child worktrees use `wt switch --create`.
- **sed:** use `sed -i.bak` (portable across GNU and BSD sed). Do not write the BSD form with an
  empty backup suffix: it breaks on Linux CI.
- **Commit hook:** a rejected commit leaves nothing committed, and `git log` shows the previous
  HEAD. Check `git log` after every commit, not just the exit code. Reword and retry; never
  `--no-verify`.
- **Fizzy re-runs:** never delete `.fizzy-map.json` to force a re-sync. That duplicates every card.
- **Public repo, public board:** see Constraints above.
