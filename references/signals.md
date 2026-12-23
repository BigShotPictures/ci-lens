# Signal catalog

Every class below gets a verdict in the signal audit: strong, weak, missing, or n/a. A kept signal names the defect it catches. Tool names are leads, not the full list: research finds every current contender, and confirms each one is maintained before you offer it.

## Strictness bar

A signal is strong only when it fails on the first defect:

- Formatters run in check mode (`--check`, `--ci`) and never rewrite files inside the gate.
- Linters run with zero warnings allowed and the strictest sanctioned rule set, typed rules where the language has them.
- Type checkers run in strictest mode.
- Builds treat warnings as errors.
- Test jobs fail when zero tests ran but tests were expected.
- Installs are frozen or locked, so a drifted lockfile fails.
- Nothing ends in `|| true`, `continue-on-error`, or a warn-only mode.
- The same commit gives the same result. The tool, its version, and its config are pinned, and the check reads nothing that changes by itself: no live feed, no network call, no clock, no random order.
- The check does real work. It reads a known number of files or runs a known number of tests, the number is not zero, and its config turns on rules. A tool that prints no count, and a result that comes from a cache, can still be strong.

A check that a model decides, such as an AI code review, is never a gate signal: the same commit can get two results. Record it in the ledger, and keep it advisory. When a model review repeats one comment, the Project rules signal turns that comment into a rule.

## Code

| Signal | Catches | Leads |
|---|---|---|
| Format | noisy diffs, review churn | Prettier, Biome, oxfmt, Ruff format, `cargo fmt`, gofumpt |
| Lint | bug patterns, unsafe APIs | ESLint flat config, oxlint, Biome, Ruff, clippy `-D warnings`, golangci-lint |
| Framework checks | misuse of the framework that generic lint misses: hooks and effects, server/client boundaries, framework config | React Doctor (React, Next.js), `eslint-plugin-react-hooks`, Django `manage.py check --deploy`, `svelte-check`, `astro check`, `vue-tsc` |
| Types | type errors that tests miss | `tsc --noEmit` strict, mypy/pyright strict, `cargo check` |
| Build | code that compiles in dev but not in production mode | the production build command, warnings as errors |
| Dead code | unused files, exports, and dependencies that hide real changes | Fallow, Knip, deptry, cargo-machete, `staticcheck` (U1000), `deadcode` (golang.org/x/tools/cmd/deadcode) |
| Suppressions | a defect hidden behind `any`, `@ts-ignore`, `eslint-disable`, `# type: ignore`, `# noqa`, or `//nolint` | typescript-eslint `no-explicit-any` and `ban-ts-comment`, ESLint `--report-unused-disable-directives`, mypy `warn_unused_ignores`, Ruff `RUF100`, golangci-lint `nolintlint` |
| Architecture | an import that crosses a layer or package boundary, circular imports | dependency-cruiser, eslint-plugin-boundaries, Nx `enforce-module-boundaries`, madge `--circular`, import-linter, golangci-lint `depguard` |
| Complexity and size | functions and files too large to review or test | ESLint `complexity` and `max-lines-per-function`, Biome `noExcessiveCognitiveComplexity`, Ruff `C901`, clippy `too_many_lines`, golangci-lint `gocognit` and `funlen` |
| Project rules | a defect pattern from this codebase's own history that comes back | ast-grep, Semgrep custom rules, ESLint `no-restricted-syntax` and `no-restricted-imports`, Ruff `TID251` (banned API), clippy `disallowed-methods`, golangci-lint `forbidigo` |
| Generated artifacts | stale codegen, ORM types, or API clients | regenerate, then `git status --porcelain -- <generated paths>` must print nothing (`git diff --exit-code` misses new untracked files and fails on unrelated local changes) |

## Tests: every kind the codebase exposes

Every test kind in the ledger runs in CI, or the proposal records the user's decision about where it runs instead.

| Signal | Catches | Notes |
|---|---|---|
| Unit | logic regressions | fast, runs in every PR |
| Integration | wrong queries, broken wiring to real services | real services in containers, or PGlite / testcontainers, not mocks |
| Whole-flow / API | broken user flows across handlers | doubles only at network seams |
| End-to-end | broken UI and journeys | needs a production build; shard it on the critical path. Leads: Tear, Bombadil, Playwright, Cypress, Selenium. [`e2e-tools.md`](e2e-tools.md) says which to recommend, and which other test kinds Tear adds |
| Contract / schema | API drift between producer and consumer | OpenAPI or schema diff against the base |
| Migrations | multiple heads, bad SQL, model–migration drift, destructive ops | one head, upgrade on an empty database, model diff check, destructive-op guard |
| Live / external | regressions against real third-party models or APIs | flaky and paid, so usually advisory or local only; the user decides |
| Test count | a suite that silently ran nothing | fail when the expected suite reports zero tests |

Coverage floors reward test count, not test value. Treat coverage as a grill question, not a default.

## Security and supply chain

| Signal | Catches | Leads |
|---|---|---|
| Secret scan | leaked credentials in the diff or history | gitleaks |
| Dependency vulns | known CVEs in every lockfile, not only one | pnpm/npm audit, pip-audit, cargo-audit/deny, govulncheck |
| SAST | injection and unsafe data flow | CodeQL, Semgrep |
| Workflow security | script injection, excess permissions, unpinned actions | zizmor, actionlint (runs shellcheck only when `shellcheck` is on PATH; the official actionlint Docker image bundles it, otherwise install shellcheck as a separate prerequisite) |
| Action pinning | a moved tag that runs new code in CI | every `uses:` pinned by commit SHA |
| Tool pinning | unverified tools fetched with `curl` | lockfiles, or images pinned by digest |
| Container images | vulnerable base images, unpinned images | Trivy, digest pins |
| Least privilege | a token that can write when it only needs to read | `permissions: contents: read`, `persist-credentials: false` |
| License | a dependency the product cannot legally ship | license policy check, only if the product ships to others |

## Enforcement: the gate itself

These decide whether green actually means safe.

| Signal | Catches |
|---|---|
| Aggregate gate fails closed | a job that passes by being skipped or cancelled |
| Gate is required by a ruleset | a red PR that still merges |
| Required check always reports | a PR or merge queue entry that waits forever because the gate workflow did not start (a `paths` filter, no `merge_group` trigger) |
| Required check names its source | a green `gates` status that another app or token wrote |
| No bypass, no direct push | a change that reaches the branch without CI |
| Affected-only plans fail closed | a planning bug that skips a job that should run |
| Deploy waits on the gate | a deploy of code that never passed CI |
| Environment branch rules | a deploy from an unreviewed branch |
| Local parity | "passes on my machine" because CI runs other commands |

## Speed and cost

Speed is a signal too: a slow gate trains people to bypass it. Cost is the other half: runner minutes are the price of each signal.

| Signal | Lever |
|---|---|
| Critical path | parallel jobs, split the longest job, shard E2E |
| Install cost | caches keyed on lockfiles; one install per job |
| Runner size | more cores for parallel test runners and builds |
| Repeated work | build once and restore the output from a cache when the build is expensive |
| Cancelled runs | `concurrency` with `cancel-in-progress` per PR ref |
| Runner minutes | group gates that share setup; use a larger runner only where it cuts the critical path; skip jobs that a plan job proves unaffected |
| Wasted minutes | cancel superseded runs; fix flakes, so no one re-runs; give every job a timeout |
| Artifact storage | no upload to GitHub: a failure is read in the log and the job summary |
