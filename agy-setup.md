# Agent harness setup — Antigravity (`agy`) + Gemini + Crane (generic)

The lean, reproducible essentials for setting up global Antigravity CLI (`agy`) and Gemini
preferences on a fresh machine. **Generic only** — no accounts, emails, machine-specific home
paths, tokens, or company servers.

## What's here

| File | Purpose |
|---|---|
| `gemini/GEMINI.md` | Tracked template for global `~/.gemini/GEMINI.md` rules |
| `gemini/mcp_config.example.json` | Example global `~/.gemini/config/mcp_config.json` entry for Crane |

## Prerequisites (installed globally, binaries only)

- `agy` — Antigravity CLI
- `crane` — headless browser + MCP server ([crane-casa/crane](https://github.com/crane-casa/crane))

Follow `.agents/behaviors/package-management/BEHAVIOR.md`: do not use Homebrew. Install `crane`
via Nix or a reviewed official installer (and verify `command -v crane && crane --version`).

## Account management

`agy` keeps one active Google OAuth login in the system keyring at a time:

```sh
agy login --status   # check active account
agy logout           # sign out and clear saved credentials
agy login            # sign in (add --no-browser to paste an auth code)
agy server status    # check whether a shared local CLI server is running
agy server restart   # restart shared server if needed after switching accounts
```

## Global rules (`GEMINI.md`)

Link (or copy) the tracked template to `~/.gemini/GEMINI.md` once this branch is merged:

```sh
ln -s /path/to/ai-kitchen/gemini/GEMINI.md "$HOME/.gemini/GEMINI.md"
```

Keep global rules concise and machine-agnostic so they stay well under the per-file size cap and
safe to track in this public repo.

## Local web-fetching MCP server (`crane`)

Register `crane` globally as a stdio MCP server in `~/.gemini/config/mcp_config.json` using its
resolved binary path:

```sh
agy mcp add crane -- "$(command -v crane)" --mcp
agy mcp list
```

See `gemini/mcp_config.example.json` for the resulting schema. Inside an interactive `agy`
session, run `/mcp` to confirm `crane` connects and exposes its tools.

## Reproduce on a fresh machine

1. Install `agy` and `crane` globally (no Homebrew).
2. Run `agy login` and sign in with the intended account.
3. Run `agy mcp add crane -- "$(command -v crane)" --mcp` and verify with `agy mcp list`.
4. Symlink or copy `gemini/GEMINI.md` to `~/.gemini/GEMINI.md`.
5. Run `/mcp` inside `agy` to verify the live MCP connection.
