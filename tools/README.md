# tools/

Python helpers using the repo's root uv venv (at `~/.virtualenvs/ai-kitchen`).

## Conventions

- One file per tool: `tools/<name>.py` (or `tools/<name>/` for multi-file tools).
- Run via `uv run python tools/<name>.py` — uv resolves against `pyproject.toml`.
- Add deps with `uv add <pkg>` from the repo root. They land in `pyproject.toml` + `uv.lock`.
- Tools that aren't part of a published plugin live here. If a tool *becomes* part of a skill, it moves into `plugins/<tier>/skills/<name>/` or `plugins/<tier>/resources/`.

## Tools

- `route_eval.py`: headless skill-routing eval over `skill-routing.yaml`.
- `skills_index.py`: builds the skills index in `docs/skills-index/`.
  - `scan [--dry-run]` reads the local installs (Claude Code plugins, `~/.claude/skills`, `~/.agents/skills`,
    pi packages) and merges them into `index.yaml`. It refreshes scanned fields (`skills`, `repo`, `version`,
    `claude_extras`, `installed`) and keeps curated ones (`purpose`, `license`, `notes`, `install`, `porting`).
  - `render` writes `docs/skills-index/README.md` from `index.yaml`.
  - `check` runs only the privacy guard.
  - Privacy: a marketplace's visibility comes from `marketplaces:` in `index.yaml`, and a new one is `unknown`,
    which is treated as internal (plugin names only). A loose skill is named only if a public `skill-repo`
    source lists it. Internal loose skills are counted by group, using a local map at
    `~/.config/ai-kitchen/skills-index-private.yaml` (`loose: {skill: group}`) that is never committed.
    Unclassified skills are printed, not written. Both commands refuse to write if the output contains a home
    path, an email address or an internal host.

## What `tools/` is NOT for

- Production code (use a proper repo).
- One-off shell commands (just type them).
- Plugin assets (those go in `plugins/<tier>/resources/`).
