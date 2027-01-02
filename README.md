# ai-kitchen

Open-source developer-workflow skills for Claude Code. This is a **public mirror** of shared skills — canonical development happens in a private companion repo, and files here are written by its mirror tool. Skills tagged `metadata.visibility: public` sync bidirectionally.

## 12 Shared Skills

All 12 skills focus on developer workflow: commit discipline, PR review, changelog hygiene, licensing, testing, and CI setup. Each includes explicit negative triggers and routing evals to ensure accurate Claude Code skill routing.

## Quickstart

```bash
# 1. Clone
git clone git@github.com:cchalc/ai-kitchen.git

# 2. Enter the directory and approve direnv
cd ai-kitchen
direnv allow

# 3. devenv loads a Nix-pinned Python 3.11 shell + uv, and runs `uv sync`
#    on first entry. The venv lives at ~/.virtualenvs/ai-kitchen.
```

If you don't have devenv, the `.envrc` falls back to bare direnv + uv (you'll need both installed and a Python 3.11+ on PATH).

## Repo layout

| Path | What it holds |
|---|---|
| `plugins/` | Two tier plugins: `core/` (always-on developer workflow) and `bespoke/` (occasional, specialised). See `plugins/README.md`. |
| `plugins/<tier>/skills/<name>/SKILL.md` | Individual skill definitions, all tagged `metadata.visibility: public`. |
| `.agents/` | Shared agent config mirrored from the companion repo. |
| `skill-routing.yaml` | Routing evals (max 2 per skill); run with `uv run python tools/route_eval.py`. |
| `tools/` | Python helpers using the root uv venv. |
| `docs/` | Design specs under `docs/superpowers/`, and the [skills index](./docs/skills-index/README.md). |
| `scratch/` | Drafts. Not mirrored. Promote by `git mv` into `plugins/<tier>/skills/`. |

## Skills index

[`docs/skills-index/`](./docs/skills-index/README.md) lists every public skill source I use (this repo,
Claude Code marketplaces, loose skill repos, pi packages), with repo, license, skill names and install
commands, plus how to port them to Gemini CLI, Codex, Grok Build and pi. Internal sources appear by name
only. `index.yaml` is the source of truth; refresh it with `uv run python tools/skills_index.py scan`,
then `render`.

## Mirror workflow

This repo is a one-way read + one-way write mirror:
- **Read from here** → companion repo imports via `pull-public` (merges with `metadata.visibility: public`)
- **Write here** → allowed; `pull-public` detects and rejects both-sides-edited conflicts

If you see a conflict, the instructions are in the companion repo's error message.

## Living docs

- [`CLAUDE.md`](./CLAUDE.md) — session bootstrap for Claude
- [`architecture.md`](./architecture.md) — design rationale
- [`tasks.md`](./tasks.md) — rolling work list
- [`lessons.md`](./lessons.md) — append-only learnings
- [`checkpoint.md`](./checkpoint.md) — "where I left off"

## Validation

```bash
# Validate the plugin and all skills
claude plugin validate .  # marketplace; then each plugins/<tier>

# Test skill routing (run from repo root)
uv run python tools/route_eval.py skill-routing.yaml
```

## VCS

`jj` is the primary VCS, colocated with git for GitHub interop. Worktrees via `wt` (worktrunk). All worktrees share one venv at `~/.virtualenvs/ai-kitchen`.

## License

Open source under the [MIT License](./LICENSE). The vendored `plugins/bespoke/skills/frontend-design`
skill retains its own upstream license ([Apache-2.0](./plugins/bespoke/skills/frontend-design/LICENSE.txt),
from [anthropics/skills](https://github.com/anthropics/skills)).
