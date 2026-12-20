# Public-repo hygiene

A public repo publishes everything tracked, every commit message, every issue and every decision
node. The behavior spec is `.agents/behaviors/public-repo-hygiene/BEHAVIOR.md`. This file is the
tooling and its traps.

## The leak scan (`scripts/leak-scan.sh`)

`just leak-scan` runs inside `just check`, so the gate and the pre-merge hook both run it. It checks:

- credentials: cloud, VCS, chat and model-provider token shapes, OAuth refresh tokens, private keys
- personal absolute paths (`/Users/…`, `/home/…`). Use `~` or `$HOME` in docs and code.
- email addresses, except reserved example domains
- private terms from `.leak-terms.local`, in contents, file names and unpushed commit messages
- values of `.env.local` that are 8 or more characters, in tracked files and commit messages

Exit codes: `0` clean, `1` findings, `2` the scan could not complete. Exit 2 is never reported as
clean.

### `.leak-terms.local`

Private terms cannot be listed in a public file without leaking them. They live in the gitignored
`.leak-terms.local`: one term per line, case-insensitive, `#` comments allowed.

- Copy it from a sibling public project that already has one, and restrict it:
  `cp <sibling>/.leak-terms.local <repo>/.leak-terms.local && chmod 600 <repo>/.leak-terms.local`.
- **Never print or cat its contents.** Do not paste its terms into any tracked file.
- Verify it is ignored: `git check-ignore -v .leak-terms.local`.
- Set `LEAK_TERMS_REQUIRED=1` in `.env.local`, so a missing list fails the scan instead of
  quietly skipping the private-term check.
- If a private term is missing from the list, ask the owner to add it. Do not add it to a tracked
  file yourself.

### Commit trailers

The message scan skips `Co-authored-by:` lines only. Those are the one exception: a trailer that
the organization's tooling requires names a tool and an address, and no work content. Any other
private text in a commit message is a leak.

## Where names go

- **Internal tool directories** (agent state and caches that only one person uses) go in
  `.git/info/exclude`, not `.gitignore`. A name in a tracked `.gitignore` is itself published.
  Public tools (`.devenv/`, `node_modules/`) belong in `.gitignore`.
- **Service ids** (tracker account and board ids, tokens, hosts) live only in `.env.local`. `.env.example`
  lists names.
- **The plugin marketplace is opt-in.** A marketplace name can itself be a leak term. Write
  `extraKnownMarketplaces` and `enabledPlugins` into `.claude/settings.json` only when the owner names
  the marketplace and repo. The default is no marketplace block.

## The package registry

A private npm proxy in the user's `.npmrc` can end up in `pnpm-lock.yaml`. The lock stores integrity
hashes, and it can also store tarball URLs that point at a non-default registry. Those URLs name a
host that public CI cannot reach, and they publish the proxy.

- `just check-lock` fails if `pnpm-lock.yaml` names any host other than `registry.npmjs.org`. It runs
  inside `just check`.
- If it fails: remove the lock, reinstall with the public registry forced **on the command line**
  (`pnpm install --registry https://registry.npmjs.org/`), and run `just check-lock` again. Do not
  write the public registry into a tracked file, and do not hand-edit the lock.
- Never commit a tracked `.npmrc` that names a private registry.

## Decision graph and tracker

- Decision-graph prompts and session transcripts are public once committed. See deciduous.md.
- Card URLs carry the tracker's workspace slug. The Fizzy mirror runs with `--no-comment`, so no
  card URL reaches GitHub. See tracker.md.

## Before every commit

- `just check` (includes `leak-scan` and `check-lock`).
- `git diff --cached | grep -inE '/Users/|@[a-z0-9.-]+\.[a-z]{2,}'`, and the owner's terms from the list,
  checked by `leak-scan` rather than by you retyping them.

## If it leaks

- Found before push: remove it, amend or rewrite the unpushed commits, rerun the scan. Do not add
  an allowlist entry to hide a real leak.
- Already pushed: stop and tell the owner. Rewriting public history and rotating any exposed secret
  are the owner's call.
