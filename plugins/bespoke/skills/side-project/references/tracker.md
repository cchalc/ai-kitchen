# Tracker: GitHub is canonical, Fizzy is an optional mirror

## GitHub Issues

- Canonical. The agent skills (mattpocock's) read `docs/agents/issue-tracker.md`, which
  bootstrap-project writes.
- Issue templates from `references/issue-templates/` go to `.github/ISSUE_TEMPLATE/`: `bug.md`,
  `idea.md`, `task.md` and `config.yml` (blank issues stay enabled). Each template applies one
  triage label.
- Labels: the five triage roles and the `wayfinder:*` labels from bootstrap-project's Phase 4.
  `gh label create --force` changes the repo's settings, so it is an outward write. Run it only with
  the owner's OK.
- A GitHub issue number and a PR number share one space. `gh pr view N`, then `gh issue view N`.

## Fizzy (optional): three ways in, one canonical tracker

A Fizzy board mirrors GitHub issues as cards for people who work in Fizzy. GitHub stays canonical:
closing a card does not close the issue, and nothing in this repo writes back to GitHub from Fizzy.

**1. Hosted MCP (for agents in Claude Code).** `.mcp.json` carries
`{"type": "http", "url": "https://mcp.fizzy.do/mcp"}` under `mcpServers.fizzy`.

- The owner signs in with `/mcp` inside Claude Code, and picks **Read only** or **Read and write** at
  sign-in. That choice is the owner's.
- A session sees only the project MCP servers that were added before it started. Add `.mcp.json`,
  then start a new session before the session that needs Fizzy.

**2. Official CLI (for a shell).** The `fizzy` CLI from basecamp/fizzy-cli.

- Install with its installer into `~/.local/bin`. Download the script, read it, then run it. The
  installer verifies a SHA256 checksum. No Homebrew.
- The CLI reads `FIZZY_TOKEN`. This repo names the owner's token `FIZZY_API_TOKEN` in `.env.local`,
  so map it at run time, inside the command: `set -a; source .env.local; set +a` and then
  `export FIZZY_TOKEN="$FIZZY_API_TOKEN"`. Never put the token on a command line.
- `fizzy doctor` checks the token, connectivity and the board. Read commands are fine for an agent.
  Do not run `fizzy setup` or `fizzy auth login TOKEN` in an agent session: they store credentials.
- Card create, update, close and comment are writes to a shared board. They need the owner's OK for
  each action.

**3. One-way mirror (`scripts/fizzy_sync.py`).** Copied from bootstrap-project's references, with its
offline tests.

- `just fizzy-check` (read-only), then `just fizzy-dry` to preview, then `just fizzy-sync`. The recipes
  pass `--no-comment`, so the mirror never comments on GitHub. The card URL carries the Fizzy account
  id, and this repo is public.
- `.fizzy-map.json` is committed. It holds only `{"<issue>": {"card_number": N}}`: no ids, no URLs.
  Never delete it to force a re-sync, because that duplicates every card. Never edit it by hand.
- `just fizzy-sync` writes to a shared board. Run it only with the owner's OK.
- Card text follows public-repo-hygiene too: the mirror copies the issue body, so check it first.

Fizzy ids (`FIZZY_ACCOUNT`, `FIZZY_BOARD`) and the token live only in `.env.local`. `.env.example`
lists the names.
