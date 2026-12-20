# The analytics companion repo

Data and analytics work usually belongs in its own repo, next to the side project rather than inside
it. Recommend that when the project starts to need queries, notebooks, dashboards or scheduled
jobs over data. Keep the two repos independent.

## Why a separate repo

- **Different toolchain.** Analytics is usually Python with uv, while the app is TypeScript with
  devenv and pnpm. One repo with both means two gates, two dependency managers, and a `just check`
  that waits on both.
- **Different CI.** Data jobs may need a scheduler, longer runtimes, or network access the app's
  tests must never have.
- **Different secrets.** Data access uses credentials that the app must never hold. Separate repos
  keep those credentials out of the app's `.env.local` and out of its CI.
- **Different cadence.** Data changes on a schedule. App changes on a stream. Mixing them makes
  every merge look like a data change.

## How the two talk

Exchange data through an agreed file or table format, not shared code.

- Agree on the format first: a schema, the column names and types, the file name pattern, and who
  owns each field. Write the format in each repo's docs, identically.
- The app reads the file or table as data. It never imports the analytics code, and the analytics
  repo never imports the app.
- Version the format. A breaking change is a new name or version, not an edit in place.

## Python environment (if the companion is Python)

bootstrap-project's `python-uv` profile already uses an out-of-source venv. Its `.envrc` sets:

```sh
export UV_PROJECT_ENVIRONMENT="$HOME/.virtualenvs/$(basename "$PWD")"
PATH_add "$UV_PROJECT_ENVIRONMENT/bin"
```

One venv per checkout, so worktrees never share one. Use `uv add` and `uv run`. Never `pip install`
outside the venv.

## Setup

1. Create the companion with bootstrap-project (`python-uv` profile). Its gate is `just check`, the
   same as any repo.
2. Write the agreed data format into both repos' docs before any code reads it.
3. Keep its secrets in its own `.env.local` and `.envrc.local`. Do not copy them into the app.
4. Apply the same public-repo rules if the companion is public: no private terms or service ids in
   tracked files, and its own `.leak-terms.local` (see public-hygiene.md).

This is a recommendation to the owner, not an automatic step. Creating a second repo is a decision.
