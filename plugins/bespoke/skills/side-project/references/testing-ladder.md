# The testing ladder

Pick the cheapest layer that can catch the bug. Each layer is added when the code it tests exists:
an empty project has types, the smoke test and the leak scan, and the rest arrive with the app.

| # | Layer | Tool | Recipe | In `just check`? |
|---|---|---|---|---|
| 1 | Types | `tsc --noEmit` | `just typecheck` | yes |
| 2 | Unit and component | vitest with `@effect/vitest`, Effect UI `Story`, `Play` | `just test` | yes |
| 3 | Properties | tear `@anomaly/tear/pbt` inside a vitest file | `just test` | yes |
| 4 | Model (history, concurrency, state) | tear `*.tear.ts`, run by Bun | `just test-tear` | yes |
| 5 | Whole site in a real browser | Bombadil, `bombadil/specification.ts` | `just test-ui` | **no**, separate CI job |
| 6 | Do the tests catch real bugs? | TanStack Oracles, `oracle-gaps` | `just oracles <files>` | no, on demand |

## 1 and 2: types, unit and component

- `test/**/*.test.ts` runs under vitest. Use `@effect/vitest` (`layer`, `it.effect`, `assert`) for
  Effect code.
- Effect UI components are tested in memory: `Story` runs an app's update loop, `Scene` renders a
  view, and `Play` drives an interaction through `HtmlPlay` and `HtmlLocator`, which query by
  role. `Router.memory` plus `TestHost.layer()` lets a test start at a URL.

## 3: property tests (tear)

Put property tests in `test/**/*.property.test.ts`. A property is a rule that must hold for every
generated input:

```ts
import { gen, property } from "@anomaly/tear/pbt"
import { propTest } from "@anomaly/tear/pbt/vitest"
import { expect } from "vitest"

// Small alphabets on purpose: separators, repeats and edge lengths come up often.
const chars = gen.constantFrom("a", "-", " ", "0")
propTest(
  "trimming is idempotent",
  property(gen.array(chars, { maxLength: 8 }), (cs) => {
    const s = cs.join("")
    expect(s.trim().trim()).toBe(s.trim())
  })
)
```

tear shrinks a failure to a minimal input and reports a replay token. Keep the token in the bug
report (the bug template asks for it).

## 4: model tests (tear, under Bun)

Model tests drive a sequence of operations against a model and check invariants after each step.
They live in `*.tear.ts` (`test/**`), and `just test-tear` runs each file with `tear test <file>
--runs N`. vitest does not pick them up, because they are not named `*.test.ts`.

```ts
import { choice, expect, host, test, type Choice } from "@anomaly/tear/mbt"
```

- `host` wraps the system under test. `choice` lists the operations a step can pick.
  `check` runs after each step and asserts the invariant.
- Code that uses Vite's `import.meta.glob` cannot load under plain Bun. Load it through Vite's
  SSR loader instead, with `createServer({ root, appType: "custom", logLevel: "silent",
  server: { middlewareMode: true, hmr: false, watch: null } })` and `vite.ssrLoadModule(...)`.

## 5: Bombadil (whole site, real browser)

- `bombadil/specification.ts` declares properties that must hold in every state the explorer reaches
  (for example: one `h1`, a title, a nav present, no link that lands on a not-found page), plus
  Bombadil's default error properties. Exploration weights link clicks and stays on the origin.
- `just test-ui` builds the site, serves it with `scripts/serve.mjs` (the production host, so unknown
  URLs get a real 404), and runs
  `bombadil browser test --headless --chrome-variant headless-shell --exit-on-violation
  --time-limit=<t> --output-path bombadil-output/trace.bin`.
- **Browser.** `just browsers` downloads chrome-headless-shell into `~/.cache/puppeteer`, outside the
  repo. Once per machine. `test-ui` uses `$CHROME` if set, otherwise the newest copy it finds there.
- **`--no-sandbox`** is passed only when `CI` is set, because ubuntu runners restrict the Chrome
  sandbox. Never pass it on a developer machine.
- Not in `just check`, because a minute of browser time on every push is too slow. It runs in its
  own CI job (`ui`), which runs `just setup`, `just browsers` and `just test-ui`.
- `bombadil-output/` is gitignored. Open the trace locally when a violation is reported.

## 6: TanStack Oracles (do the tests catch bugs?)

`oracle-gaps` injects mutants into the named sources and reports the ones no test fails on. Use it
when the suite is green and you doubt it.

- `just oracles src/domain/Thing.ts` runs it on the given files.
- Upstream's `oracles-explore` skill walks through a first run interactively. Run it once there is
  code to explore, and follow its steps rather than this file's summary.

## The rule for every layer: plant a bug, see it fail, replay, revert

Before you trust a new test or property:

1. Plant a bug on purpose (flip a comparison, drop a branch, accept upper case).
2. Run the test. It must fail, and tear must print a shrunk counterexample or replay token.
3. Replay the failing case with the token and confirm it reproduces.
4. Revert the planted bug. Commit only the test, and keep the planted bug out of the commit.

A test that has never failed has not been shown to test anything.

## Bug fixes

Start with a committed failing test at the lowest layer that reproduces the bug. The fix commit
changes code, not the test.
