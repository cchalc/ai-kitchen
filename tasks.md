# Tasks

Rolling work list. Updated each session.

## In Progress

- [ ] Review the bootstrap-project PR (`cchalc/bootstrap-project`, stacked on PR #11).

## Next

- [ ] Merge PR #11 (`cchalc/project-startup`), then the bootstrap-project PR.
- [ ] Remove the personal `~/.claude/skills/bootstrap-project` symlink once the plugin ships the skill.
- [ ] Re-run the bootstrap-project routing evals with no personal copy present.
- [ ] Companion repo runs `pull-public` to import the shared skills, including project-startup and bootstrap-project.
- [ ] Monitor for mirror conflicts (both-sides edits); resolve via the companion repo's workflow.
- [ ] Consider adding a `Makefile` or `justfile` for repeated workflows if patterns stabilize.

## Backlog

- [ ] Decide whether `.claude/settings.local.json` is worth seeding (permissions, hooks).
- [ ] Add pre-commit hooks (ruff, isort) once `tools/` has real Python in it.
- [ ] Extend routing to cover disambiguating related skills (e.g., pull-requests vs reviewing-prs edge cases).

## Done (2026-12-02)

- [x] Ported `bootstrap-project` into `plugins/bespoke/skills/bootstrap-project/`, generalized for public use.
- [x] Added routing evals: one positive, one near-miss against `project-startup`.
- [x] Updated the bespoke descriptions in `plugin.json`, `marketplace.json` and `plugins/README.md`.

## Done (2026-10-05)

- [x] Scrubbed internal Databricks references from all docs and skills.
- [x] Tagged all 12 skills with `metadata.visibility: public`.
- [x] Updated route_eval.py to read plugin name from config.
- [x] Added routing evals for frontend-design and ponytail-fix.
- [x] Reframed docs (CLAUDE.md, README.md, architecture.md, plugin/README.md) for public mirror role.

## Done (2026-10-05, earlier)

- [x] Ported 10 serokell-derived developer skills; renamed to avoid built-in clashes.
- [x] Added frontend-design (vendored, Apache-2.0) and ponytail-fix.
- [x] Initial repo setup.
