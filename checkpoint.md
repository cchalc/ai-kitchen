# Checkpoint

**Last session:** 2026-12-19. Built the `side-project` skill in the bespoke plugin (`plugins/bespoke/skills/side-project/`),
layered on `bootstrap-project`. Adds the `typescript-effect` profile, parallel streams (jj in the primary, Worktrunk for
git worktrees), deciduous, public-repo hygiene, the testing ladder, Fizzy over MCP and CLI, and two optional references
(Smithers, analytics companion). Ported `--no-comment` into bootstrap-project's Fizzy mirror. Bumped bespoke to 0.2.0.

**Current state:**
- Committed on `cchalc/side-project` in five commits (bootstrap fizzy, side-project templates, side-project skill
  and docs, plugin metadata and evals, living docs). The commit-msg hook blocked commits from linked worktrees until
  the repo's `.git/hooks` symlinks were re-pointed at the current git template (see lessons.md, 2026-12-19).
- Checks run: fizzy unit tests (6, pass); the rendered TypeScript skeleton passes `just check` after `pnpm install`;
  the leak scan passes twelve planted-leak cases; `check-lock` fails on a planted host; the plugin and marketplace
  validate. The route eval was not run: it calls `claude -p`, which needs a model.
- Smithers and the analytics companion are references only. Nothing is adopted.

**Next action:** Review the skill in its draft PR, stacked on `cchalc/bootstrap-project`.

**Open issues:**
- Routing evals for `side-project` are unmeasured: `route_eval.py` needs a model. Run it once the personal copy of
  any same-named skill is gone.
- The `cleanup-decision-graphs` workflow that deciduous creates auto-merges cleanup PRs. The owner decides whether
  templates keep it.
- `ponytail-fix` never routes in evals (the model runs the linter directly). "Get it ready for review" flips between
  pull-requests and committing-work.

**Blockers:** None.
