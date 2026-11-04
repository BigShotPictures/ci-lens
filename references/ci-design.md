# CI design rules

How to build the approved proposal. The grill settles choices that differ per repo (job shape, scope, tiers). These rules hold for every repo.

## One atomic command per gate

Each gate is one target that exits non-zero on failure. The local command and every CI job call these targets. Spell a gate's command in one place only, so local and CI cannot drift.

Pick the runner the repo already has (`make`, `just`, `mise`, `turbo`, `nx`, or package scripts). In a polyglot repo with no runner, add a Makefile: one target per gate, plus an aggregate `gate` target that runs all of them.

```makefile
.PHONY: gate lint typecheck test
gate: lint typecheck test
lint:      ; biome lint --error-on-warnings .
typecheck: ; tsc --noEmit
test:      ; vitest run
```

A check whose result depends on the day rather than the code, such as a dependency audit against a live advisory feed, stays out of the aggregate local target. It still runs, and blocks, in CI.

## Job shape

- Jobs run in parallel. Use `needs` only for a real data dependency, for example E2E needs the build artifact.
- A grouped job (several gates on one install) runs every step after the first with `if: ${{ !cancelled() }}`, so one run reports every failure. The job still fails.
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

The workflow YAML says what runs. A ruleset or branch protection says what must pass. Require `gates` on every protected branch, with an empty bypass list and with force push and deletion blocked. A ruleset cannot restrict the head branch, so a promotion rule such as "`main` only accepts `dev`" is a step inside `gates`.

Job names are the contract between the YAML and the ruleset. If you rename `gates`, update the ruleset in the same change, or merges stop being gated.

## Hardening

- Set `permissions: contents: read` at the top level. Widen it per job only where needed.
- Use `persist-credentials: false` on checkout.
- Pin every `uses:` by commit SHA, with the version in a comment.
- Pin tools in a lockfile, or in an image pinned by digest. A system binary downloaded in the workflow gets a SHA-256 check.
- Set `concurrency` per PR ref with `cancel-in-progress: true`. Use a separate constant group for jobs that share an external resource, such as a hosted database branch.
- Give every job a `timeout-minutes`.
- Do not use `pull_request_target` with a checkout of the head.

## Deploy coupling

A deploy runs only from a branch the gate protects. Environment branch rules limit which branches each environment accepts.
