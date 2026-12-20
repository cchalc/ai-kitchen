# Profile: typescript-effect

The profile this skill adds on top of bootstrap-project. bootstrap-project has `python-uv`, `rust`
and `none`; this one is TypeScript with an [Effect UI](https://ui.effect.website/) app, Vite and
a Node production host. Versions below were checked on npm on 2026-12-19. Re-check before pinning
a newer set.

## Toolchain (devenv)

`ts-devenv.nix` gives the shell: nodejs_22, pnpm (owns the lockfile), bun (**only** for tear model
tests), just, jq and python3 (for `scripts/fizzy_sync.py`, stdlib only).

- `cachix.enable = false`: devenv evaluation fails with "Failed to get cachix caches" unless the
  user is a trusted nix user. Turn it back on only after that is fixed.
- `use devenv` in `.envrc` needs devenv's direnv helper, once per machine:
  `devenv direnvrc > ~/.config/direnv/direnvrc`. That file is user-global and affects every direnv
  project, so the owner runs it. Do not run it for them.
- devenv writes `.devenv.flake.nix` at the repo root. It is gitignored (see `ts-gitignore-additions`).

## Files and where they come from

| Target | Template in this skill |
|---|---|
| `devenv.nix`, `devenv.yaml` | `ts-devenv.nix`, `ts-devenv.yaml` |
| `.envrc` | `ts-envrc` |
| `.env.example` | `ts-env.example` |
| `.gitignore` additions | `ts-gitignore-additions` |
| `package.json` | `ts-package.json.tmpl` (fill `{{repo}}`, `{{description}}`) |
| `tsconfig.json` | `ts-tsconfig.json` |
| `justfile` | `ts-justfile` |
| `scripts/serve.mjs` | `ts-serve.mjs` |
| `scripts/leak-scan.sh` | `ts-leak-scan.sh` (chmod 755) |
| `.config/wt.toml` | `ts-wt.toml` |
| `.github/workflows/check.yml` | `ts-check.yml` |
| `.mcp.json` | `ts-mcp.json` (delete the `fizzy` entry if no board is used) |
| `AGENTS.md` | `ts-AGENTS.md.tmpl` (fill `{{description}}`, `{{repo}}`, `{{gh_account}}`) |

## Dependencies: pin everything up front, on main

The skeleton pins every dependency, so parallel streams never edit `package.json`:

| Package | Version | Note |
|---|---|---|
| `effect`, `@effect/platform-node`, `@effect/vitest` | 4.2.1 | **Lockstep.** Every `@effect/*` package matches `effect` exactly |
| `@anomaly/tear`, `@anomaly/tear-browser` | 0.3.1 | Property and model tests; the peer is `effect` ^4 |
| `@antithesishq/bombadil` | 0.8.1 | Browser exploration (`just test-ui`) |
| `@tanstack/oracles` | 0.0.7 | Peers: vitest ^4 or ^5, `fast-check` ^4 |
| `fast-check` | 4.11.0 | Oracles' peer, and tear's generators |
| `vitest` | 5.1.2 | |
| `vite` | 8.4.4 | |
| `typescript` | 6.0.3 | |
| `@types/node` | 22.20.8 | Matches the Node 22 engine |

Bumps change every `@effect/*` package together, on a dependency stream (see parallel-streams).
The first `pnpm install` on main creates `pnpm-lock.yaml`. Then `just check-lock` (see
public-hygiene.md for the private-registry case).

## tsconfig

`strict` with `exactOptionalPropertyTypes` (Effect UI requires it), `noUncheckedIndexedAccess`,
`verbatimModuleSyntax`, `noUnusedLocals` and `noUnusedParameters`. `allowImportingTsExtensions`
goes with `noEmit`: Vite and tsc both run from source. `#`-imports (`#App` → `src/App.ts`) come from
the `imports` map in `package.json`, so the same paths work in tsc, vitest and Vite.

## Effect UI

- **Docs are local.** `node_modules/effect/ai-docs/src/90_ui/*/LLMS.md` and
  `node_modules/effect/AGENTS.md` (core Effect). Read them before writing UI code. There is no
  scaffolder: write the entries by hand from those docs, not from older examples.
- **Vite.** `HtmlServerVite` (`effect/ui/html/HtmlServerVite`) renders each request in `vite dev`.
  `vite build` writes the client to `dist/` and the server bundle to `.vite/server`. Keep the server
  bundle outside `dist/`, because the two must not overlap. `MarkdownVite`
  (`effect/ui/html/MarkdownVite`) compiles Markdown at build time, with a closed vocabulary and a
  frontmatter schema checked at build. Add it only when the project has Markdown content.
- **Production host.** `vite preview` cannot return a real 404 status for an unknown URL, so
  `scripts/serve.mjs` runs the build on `@effect/platform-node`. It serves `dist/assets/*` as files,
  and renders every other URL through the server bundle. `just preview` builds and then runs it.
  Run it with `NODE_ENV=production`.
- **Entries.** The server entry default-exports a page handler built with `layerHttp(App, {routes,
  document, status})`, where `status` decides 404 for an unknown route. The client entry hydrates
  `App` into the server's `#app` element with `HtmlHydrate.hydrate`.
- **Favicon.** Browsers request `/favicon.ico` for every page. If the host serves only `/assets/*`
  as files, that request falls through to the router and returns a 404 page. Declare a small inline
  SVG icon as a data URI in the document head, so the browser never asks.
- **Tests.** `Story` and `Play` from `effect/ui/testing` render in memory. `HtmlPlay` and
  `HtmlLocator` from `effect/ui/html/testing` query by role. `Router.memory` tests a whole URL.
  See testing-ladder.md.

## First files (Phase 3)

Until there is app code, two files make the gate pass on an empty project:

- `src/index.ts`: `export {}`. Without a file under `src/`, `tsc` has no inputs and fails.
- `test/smoke.test.ts`: a `vitest` file with one passing assertion, so `just test` runs.

Remove the smoke test once real tests exist.

## Optional: a project Effect skill

The reference repo vendors a project-scoped Effect v4 skill under `.claude/skills/effect/`, pinned
to a commit in `skills-lock.json`. It is optional. If you use one, check its source, pin the commit,
and commit the lock file. Do not add it on main while streams are running. It is a shared file.
