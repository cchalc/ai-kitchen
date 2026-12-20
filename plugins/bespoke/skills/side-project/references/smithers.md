# Smithers (optional, spike only)

Smithers (`@smthrs/cli`) runs multi-step agent flows as TypeScript files, with a plan, an approval
and a start step. It is optional, and it stays a spike until it has proven itself on a throwaway
project. Do not add it to a repo that is in use.

## Keep it out of the repo until proven

- Run the spike in a **sibling sandbox directory outside the repo**, not in the project's worktree.
- Adopt it into the repo only after the spike has run a real flow end to end and the owner has
  decided to keep it. Adoption is a plan on main, reviewed like any dependency change.

## Versions and environment

- **Release candidates disappear.** The `rc` tags named in earlier notes are gone (`rc.28` no longer
  resolves; `rc.23` was used for a spike). On 2026-12-19 the npm `latest` tag was `0.35.0`. Check
  `npm view @smthrs/cli dist-tags` and `versions` before pinning anything, and pin an exact version.
- **jj ≥ 0.46 is required.** This machine's jj may be older. nixpkgs had 0.48 when this was written.
  If jj comes from home-manager, do not change the profile. Build the newer one into a spike-only bin
  directory (`nix build nixpkgs#jujutsu`, then link `result/bin/jj` into the sandbox's `bin/`) and put
  that directory first on the spike's PATH. Changing the nix profile is the owner's call.
- **Its packages pin their own `effect` version.** Check the pinned `effect` against the repo's
  before adding any Smithers package to an Effect repo. Two `effect` copies in one app is a bug
  waiting to happen. If they differ, the spike stays a spike.

## Models: pick the seat deliberately

The generated flow's model seat defaults to an Anthropic Claude model. The Smithers docs are written
for Codex. Choose the seat in the flow file on purpose, and note which model ran each step.

## Layout (once adopted)

- `.smithers/flows/<name>/flow.ts`: committed, reviewed like code.
- `.flows/`: the run journal. Gitignored (already in `ts-gitignore-additions`).

## Gates

- Flow: **plan, then approve, then start.** `smithers flow start` is a human gate (human-only-gates):
  the agent may prepare and explain a flow, and must not start one without the owner's yes for that
  specific flow.
- A flow that writes to GitHub, a tracker or a board is an outward action, and gated the same way.

## Failure modes to watch

- A jj older than 0.46 fails in ways that look like flow bugs. Check `jj --version` first.
- An rc tag that has been removed breaks a fresh install with no warning. Pin exact versions.
- Two `effect` versions in one app: type errors at package boundaries, or silent Layer duplication.
