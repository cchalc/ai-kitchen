# Checkpoint

**Last session:** 2026-12-02. Ported the personal `bootstrap-project` skill into the
bespoke plugin as `plugins/bespoke/skills/bootstrap-project/`, stacked on PR #11
(`cchalc/project-startup`). Generalized it: no personal paths, names, or internal hooks,
and the sibling `project-startup` is referenced by relative path.

**Current state:**
- **Two tier plugins**, listed in `.claude-plugin/marketplace.json` (marketplace `ai-kitchen`):
  - `plugins/core/`: committing-work, pull-requests, reviewing-prs, code-testing,
    ponytail-fix. Installed here at **user scope** (`core@ai-kitchen`), so it's on everywhere.
  - `plugins/bespoke/`: changelog, writing-readmes, setup-ci, license-choice,
    reuse-headers, gitignore, frontend-design, project-startup, bootstrap-project. Not enabled
    anywhere; enable per project.
- Paths match the private companion repo exactly, and its two-way mirror keeps
  them in sync. Every skill is tagged `metadata.visibility: public`.
- `tools/route_eval.py` loads every marketplace plugin and expects `<plugin>:<skill>`.
  Single runs are noisy: re-run failures before trusting a drop.
- **Open PR chain:** PR #11 `cchalc/project-startup` (base), then the bootstrap-project PR on
  `cchalc/bootstrap-project`, stacked on it. Neither is merged.
- The personal install at `~/.claude/skills/bootstrap-project` was snapshotted and is being
  replaced by a symlink to the public copy (see the PR for status).

**Next action:** Review and merge PR #11, then the bootstrap-project PR. After the bespoke plugin
ships this skill, remove the personal symlink so the bare `bootstrap-project` doesn't duplicate
the plugin skill.

**Open issues:**
- Routing evals for `bootstrap-project` could not be measured cleanly. A user-scope copy with the
  same bare name wins over the plugin copy, so `route_eval.py` scores both cases as misses. Re-run
  the two `bootstrap-project` evals in `skill-routing.yaml` once the personal copy is gone.
- `ponytail-fix` never routes in evals (the model runs the linter directly). "Get it ready for
  review" flips between pull-requests and committing-work.

**Blockers:** None.
