# CI design rules

The rules every proposed CI follows. The grill settles the choices that differ per repo (scope, tiers, added tools, and adoption). These rules hold for every repo, so the grill does not ask about them. The proposal states them.

## One atomic command per gate

Each gate is one target that exits non-zero on failure. The local command and every CI job call these targets. Spell a gate's command in one place only, so local and CI cannot drift.

Use the runner the repo already has (`make`, `just`, `mise`, `turbo`, `nx`, or package scripts). In a polyglot repo with no runner, propose a Makefile: one target per gate, plus an aggregate `gate` target that runs all of them.

```makefile
.PHONY: gate lint typecheck test
gate: lint typecheck test
lint:      ; biome lint --error-on-warnings .
typecheck: ; tsc --noEmit
test:      ; vitest run
```

A check whose result depends on the day rather than the code, such as a dependency audit against a live advisory feed, stays out of the aggregate local target. It still runs, and blocks, in CI.

## Job shape

- Group gates that share setup (the same install, the same services) into one job. One job per gate repeats installs and runner starts, so it costs more and is usually slower. It is never the default.
- Split a job only when it is on the critical path and the split brings the wall time under the time budget. Each part keeps its own install.
- Jobs run in parallel. Use `needs` only for a real data dependency, for example E2E needs the build artifact.
- A grouped job runs every step after the first with `if: ${{ !cancelled() }}`, so one run reports every failure. The job still fails.
- Install once per job, with a cache keyed on the lockfile. Share an artifact between jobs only when producing it costs more than the upload, the download, and an extra runner start.

## Aggregate gate: fail closed

One job, `gates`, is the only required check:

```yaml
gates:
  if: always()
  needs: [lint, typecheck, test]
  runs-on: ubuntu-latest
  steps:
    - name: Every job succeeded
      env:
        RESULTS: ${{ toJSON(needs.*.result) }}
      run: |
        echo "$RESULTS" | jq -e 'all(. == "success")'
```

`if: always()` makes it run when a dependency fails. Checking for `success` rejects `skipped` and `cancelled` too. When a planned skip is legitimate (affected-only scope), `gates` validates the plan as well as the results. A job missing from the plan must never pass.

## Enforcement lives on the host

The workflow YAML says what runs. A ruleset or branch protection says what must pass. Require `gates` on every protected branch. Also require a pull request before merge: required checks alone allow direct pushes. Keep the bypass list empty, except for the bots and apps the user approved in the grill. Block force push and deletion. A ruleset cannot restrict the head branch, so a promotion rule such as "`main` only accepts `dev`" is a step inside `gates`.

Job names are the contract between the YAML and the ruleset. A renamed `gates` job needs the ruleset changed in the same change, or merges stop being gated. The check name can include the workflow name, so the proposal says to read the exact name from the first green run (`gh api repos/{owner}/{repo}/commits/<sha>/check-runs`) before the ruleset requires it.

The proposal states the rollout order: the workflow lands first, through a PR. Host settings (rulesets, environments) apply only after the first green `gates` run on that PR, so the ruleset never waits for a check that has not reported.

## Hardening

- Set `permissions: contents: read` at the top level. Widen it per job only where needed.
- Use `persist-credentials: false` on checkout.
- Pin every `uses:` by commit SHA, with the version in a comment.
- Pin tools in a lockfile, or in an image pinned by digest. A system binary downloaded in the workflow gets a SHA-256 check.
- Set `concurrency` per PR ref with `cancel-in-progress: true`. Use a separate constant group for jobs that share an external resource, such as a hosted database branch.
- Give every job a `timeout-minutes`.
- Do not use `pull_request_target` with a checkout of the head.

## Deploy coupling

A deploy runs only from a branch or tag the gate protects. Environment deployment rules limit which branches and tags each environment accepts. When version tags deploy, a tag ruleset limits who can create them.
