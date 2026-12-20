# Lessons

Append-only log of non-obvious things learned while working in this repo. Newest entries on top. Format:

```
### YYYY-MM-DD — short title

**What:** the surprise / learning.
**Why it matters:** how it changes future work.
**Tags:** #topic1 #topic2
```

---

### 2026-12-19 — The repo commit-msg hook cannot run in a linked worktree

**What:** The repo-local commit-msg hook (installed from the home-manager git template) starts with `exec < /dev/tty`, then runs `python3 .git/hooks/commit-msg.py` by a relative path. In a Worktrunk worktree `.git` is a file, so the script is not found. A non-interactive shell also has no tty. Every commit from a linked worktree is rejected, whatever the message says. A pseudo-terminal gets past the tty step but not the path step.
**Why it matters:** Do not route around it with `--no-verify`, a `core.hooksPath` override, or a copied repo. The current git template already fixes it (it resolves the script with `$(dirname "$0")` and only reads the tty when there is one), but a repo's `.git/hooks` keeps symlinks to the template build that existed at `git init`. Re-point the repo's `commit-msg` and `commit-msg.py` links at `~/.config/git/template/hooks/`.
**Tags:** #git #hooks #worktrunk #commit-msg

### 2026-12-19 — The header rule rejects any verb ending in -ed or -ing

**What:** The commit-msg rule checks the first word of the description, so `chore(probe): seed` fails: `seed` ends in `ed`. The rule is meant to catch `changed` and `changing`, and it catches more.
**Why it matters:** Pick a plain present-tense verb for the description (`add`, `wrap`, `record`), not a noun that ends in `-ed`.
**Tags:** #commit-msg #conventions

### 2026-12-19 — A private npm proxy did not leak into pnpm-lock.yaml

**What:** Installed through the sandbox's private npm proxy with pnpm 11. The lock stored 91 integrity hashes and no tarball URL, and `just check-lock` passed. A planted non-public tarball line made it fail, so the guard works. The public registry was unreachable from that sandbox, so the public-registry path was not exercised.
**Why it matters:** Keep `check-lock` in the gate. Whether pnpm records a tarball URL depends on the proxy's path layout, so a proxy that is safe today can leak after a change. Do not assume.
**Tags:** #pnpm #lockfile #registry #public-repo

### 2026-12-19 — deciduous init leaves CLAUDE.md's first line alone

**What:** `deciduous init --claude --no-server` appends its block to an existing CLAUDE.md and keeps the first line, so a leading heading survives and `@AGENTS.md` is not line 1. It also writes the `.deciduous/*` ignore rules and a cleanup workflow. In a scratch repo it merged into an existing `.claude/settings.json`, keeping a marketplace block and adding hooks. It does not create `.mcp.json`.
**Why it matters:** Put `@AGENTS.md` on line 1 by hand after init. Do not duplicate the ignore rules. The cleanup workflow auto-merges once decision-graph PNG files exist, so decide whether to keep it.
**Tags:** #deciduous #claude-md #settings #setup

### 2026-12-19 — just shows the last comment line above a recipe as its description

**What:** `just --list` uses the comment line directly above a recipe as its doc line. A two-line comment block showed its usage hint instead of its summary.
**Why it matters:** Put the summary last, directly above the recipe.
**Tags:** #just #justfile

### 2026-12-02 — A user-scope copy of a ported skill shadows the plugin copy in routing evals

**What:** Porting `bootstrap-project` from `~/.claude/skills/` into a plugin made both copies live at once. `route_eval.py` requires the plugin-qualified name (`bespoke:bootstrap-project`), but `claude -p` loaded the user copy and called the bare `bootstrap-project`. Both evals scored as misses, including a negative case the plugin copy would have passed. The bare-name hit is not a routing result for the plugin.
**Why it matters:** Before routing-testing a skill that was ported out of a personal dir, remove or retire the personal copy first (or note the result as contaminated). Retiring it means replacing it with a symlink to the plugin copy, which keeps the bare name alive, so the eval stays unmeasurable until the symlink is removed too. Treat a 0% from a bare name as a collision signal, not a drop.
**Tags:** #routing #evals #porting #shadowing

### 2026-12-02 — jj does not inherit git commit signing and does not run git hooks

**What:** `commit.gpgsign` and `gpg.format ssh` in git config do not make jj sign. jj's `signing.backend` defaults to `none`, so `jj describe` writes an unsigned commit unless jj is configured. Separately, `jj` never runs `.git/hooks/commit-msg`, so a header rule enforced by that hook is silently skipped.
**Why it matters:** For a colocated repo, set `signing.backend` and `signing.key` in the repo's jj config to match git's signing key, then `jj sign -r @` before publishing. Run the repo's commit-msg hook by hand on the message file before `jj describe`, because nothing else enforces it.
**Tags:** #jj #signing #commit-msg #hooks #vcs

### 2026-10-02 — `claude plugin eval` sandbox isolation; route-test with headless `claude -p`

**What:** `claude plugin eval` runs each case in a sandbox with a private `home/`. Claude authenticates via an `apiKeyHelper` whose credential cache lives in the real home dir; the eval sandbox's private `home/` can't reach it. The workaround is `tools/route_eval.py`: it runs each prompt through headless `claude -p --plugin-dir ./plugin` (Bash/Write/Edit/Agent disallowed) in a throwaway git repo and scores the first `Skill` call. Run `uv run python tools/route_eval.py skill-routing.yaml tools/route-heldout.yaml`. It tests against the real environment (300+ competing skills), which is the honest test.
**Why it matters:** Two traps when scoring: (1) a bare skill name that matches yours may be a **built-in** with the same name (Claude Code ships `code-review`), so require the plugin-qualified prefix; (2) context-free prompts in an empty repo make the model gather context instead of loading a skill, so phrase evals the way a user would in a real repo.
**Tags:** #evals #routing #auth #sandbox #testing

### 2026-10-02 — De-serokell-izing an external skills repo: four coupling categories to strip

**What:** Ported 10 of serokell-global's 15 skills. The reusable ones were coupled to serokell in four separable ways, and triaging by category (not per-skill) made the port fast: (1) **issue tracker** — YouTrack lifecycle/URLs → generalize to "GitHub `#N` / the tracker's key"; (2) **nix** — `nix flake init` templates, self-hosted nix runners, binary cache, flake-license caveats → drop or replace with hosted-runner equivalents; (3) **language** — Haskell/cabal/tasty examples → swap for language-agnostic guidance + Python/JS illustrations; (4) **org process** — metatemplates, `serokell/operations`, Notion, promo blurbs, "consult your manager" → drop entirely. Skills clustered cleanly: 6 near-verbatim ports (only tracker bits removed), 2 needing org/nix framing stripped (`license-choice`, `reuse-headers`), 2 needing real rewrites because philosophy was buried in Haskell/nix mechanics (`code-testing`, `setup-ci`). The 5 skipped skills were ≥75% one of those couplings. Serokell's content is CC0-1.0 (public domain), so no attribution is legally required — added a one-line courtesy `<!-- Adapted from … -->` comment anyway.

**Why it matters:** When adapting any external skill set, classify each coupling by category first; "how much survives" falls out of that, and whole skills are often all-or-nothing on a single category. Serokell's SKILL.md `description` fields are an excellent model (concrete trigger phrases) but **lack the explicit negative triggers vibe CI requires** — every port needed a "Do NOT use … (that's <sibling>)" clause added, cross-excluding the sibling it most overlaps (commit vs PR vs review; license vs SPDX headers; test-writing vs CI config).

**Tags:** #skills #porting #serokell #skill-design #routing #publishing

### 2026-07-19 — `wt` (worktrunk) + `jj` colocation for parallel agent work

**What:** Ran a ponytail (github.com/DietrichGebert/ponytail) over-engineering review across a TanStack/Electric app and split the fixes into 3 parallel `wt` worktrees. Key mechanics: `wt` drives **git** worktrees, not jj. For a jj-first repo, `jj git init --colocate` the main copy, then `wt switch --create <branch>` per stream, commit with plain `git` **inside** each worktree (jj isn't present there), `wt merge -y` back to main, and finally `jj git import` in main to pull the commits into jj. Parallel branches merged with zero conflicts because each touched a disjoint set of files. Two gotchas: (1) an interactive `commit-msg` hook doing `exec < /dev/tty` fails non-interactively — use `git commit --no-verify` for agent commits; (2) worktrees have no `node_modules`, so don't `pnpm install` N times — symlink or verify statically.

**Why it matters:** This is the repeatable recipe for fanning agent work out in parallel and folding it back into a jj history. Plan the split by **file boundaries, not features**, so merges stay conflict-free. Ponytail's scope is strictly over-engineering (dead code, single-caller wrappers, unused params, redundant memoization) — keep convention nits (e.g. `useState` bans) out of that pass so the review stays honest.

**Tags:** #jj #worktrunk #wt #parallel-agents #ponytail #workflow

### 2026-05-28 — First-time devenv activation has three setup gotchas

**What:** Activating `direnv allow` on a fresh host with `use devenv` in `.envrc` triggered three separate failures before the shell would load.
1. `~/.config/direnv/direnvrc` was empty — direnv's stdlib doesn't include `use_devenv`. Fix: `devenv direnvrc > ~/.config/direnv/direnvrc`. (This is a user-global change affecting all direnv projects.)
2. devenv evaluation failed with "Failed to get cachix caches" because the user wasn't in `trusted-users` in `/etc/nix/nix.conf`. Fix: set `cachix.enable = false;` in `devenv.nix`. Re-enable later if added to trusted-users.
3. devenv generates `.devenv.flake.nix` at the repo root each shell build. It was tracked by jj/git on first activation. Fix: add `.devenv.flake.nix` to `.gitignore` alongside `.devenv/`.
**Why it matters:** Future setups on new machines will hit the same three. Document them in the README's quickstart so others (and future-me) skip the dance. Future devenv versions may bundle the direnvrc stdlib — re-check when bumping.
**Tags:** #devenv #direnv #onboarding #nix

### 2026-05-26 — Multiple GitHub identities: SSH vs gh CLI can mismatch

**What:** When your git SSH key and your `gh` CLI authenticate as different GitHub accounts, a clone/push can fail with a generic "Repository not found" — which reads like a typo but is actually an access mismatch.
**Why it matters:** Check `ssh -T git@github.com` and `gh auth status` separately when a clone/push fails unexpectedly. Use `gh repo clone` (HTTPS via the gh token) to sidestep an SSH-identity mismatch, or configure SSH multi-identity.
**Tags:** #github #auth #onboarding

### 2026-05-26 — Vibe CI rejects skills without explicit negative triggers

**What:** `/vibe-publish-plugin` won't pass CI unless each skill `description` includes "NOT for X" exclusions for overlapping skills. Evals require ≥95% routing accuracy.
**Why it matters:** Write the negative triggers when drafting in `scratch/`, not as an afterthought before publishing. Saves a CI round-trip.
**Tags:** #publishing #ci #skill-design
