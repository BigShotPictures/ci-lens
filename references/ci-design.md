# CI design rules

The rules every proposed CI follows. The grill settles the choices that differ per repo (scope, tiers, and added tools). These rules hold for every repo, so the grill does not ask about them. The proposal states them. The user can still keep the part of the CI that a rule would change as it is today, from the board's settled list: that rule then does not apply to this proposal.

## Everything lands complete

The proposal describes one finished state, built when the user says so. It has no phases.

- A new check is strict and blocks from its first run. The change that adds it fixes everything it finds. A leaked key in the git history is fixed by revoking it, never by rewriting history: the secret scan reads new commits.
- A replacement takes over in one change. The old tool, its config, and its job leave in that change, except for a part that something else still uses.
- Do not propose, offer, or mention a baseline or ratchet file, a gate on changed paths first, a trial or report-only period, or an old tool that runs next to the new one for a while.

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

A check whose result depends on the day rather than the code, such as a dependency audit against a live advisory feed, stays out of the aggregate local target. It still runs in CI. The grill settles where it blocks: see Security depth in `design-tree.md`.

## Job shape

- Group gates that share setup (the same install, the same services) into one job. One job per gate repeats installs and runner starts, so it costs more and is usually slower. It is never the default.
- Split only jobs on the critical path. With a time target, split only if it brings the wall time under that target. With no target, split only if it saves more time on the critical path than the extra installs take. Each part keeps its own install.
- Jobs run in parallel. Use `needs` only for a real dependency, for example a deploy job needs the gate.
- A grouped job runs every gate step after the first gate step with `if: ${{ !cancelled() }}`, so one run reports every failure. The job still fails.
- Install once per job, with a cache keyed on the lockfile. A job that needs another job's output builds it again, or restores it from a cache keyed on the commit.
- State the cost of every change. The proposal gives the runner minutes for one PR run, per runner label: measured for today, estimated for the proposal. A split job or a larger runner buys wall time with minutes: say how many.

## No artifacts on GitHub

The proposed CI uploads nothing to GitHub artifact storage: no `actions/upload-artifact`, no test reports, no coverage, no traces, no logs, no build output. Artifacts cost storage, they fill the quota, and almost nobody opens them. Remove every upload the ledger found.

- A failure is read in the job log. A short result table can go in the job summary (`$GITHUB_STEP_SUMMARY`): that is not an artifact.
- A report that someone wants to open is made again on their machine, with the same gate target.
- A job that needs another job's output builds it again, or restores it from a cache.

An upload stays only when something outside the run must read a file that cannot be made again or cached, and the user confirms it in the grill. It then goes to object storage that the organisation already has (Cloudflare R2, Backblaze B2, S3), with a short lifetime, and not to GitHub: see Artifacts in `design-tree.md`.

## Aggregate gate: fail closed

One job, `gates`, is the only required check:

```yaml
gates:
  if: always()
  needs: [lint, typecheck, test]
  runs-on: ubuntu-latest
  timeout-minutes: 5
  steps:
    - name: Every job succeeded
      env:
        RESULTS: ${{ toJSON(needs.*.result) }}
      run: |
        echo "$RESULTS" | jq -e 'all(. == "success")'
```

`if: always()` makes it run when a dependency fails. Checking for `success` rejects `skipped` and `cancelled` too. When a planned skip is legitimate (affected-only scope), `gates` validates the plan as well as the results. A job missing from the plan must never pass. Keep `gates` also when the pipeline has one job: the name of the required check then stays the same when a job is added.

## Enforcement lives on the host

The workflow YAML says what runs. A ruleset or branch protection says what must pass. Require `gates` on every protected branch. Also require a pull request before merge: required checks alone allow direct pushes. Keep the bypass list empty, except for the bots and apps the user approved in the grill. Block force push and deletion. A ruleset cannot restrict the head branch, so a promotion rule such as "`main` only accepts `dev`" is a step inside `gates`.

Job names are the contract between the YAML and the ruleset. A renamed `gates` job needs the ruleset changed in the same change, or merges stop being gated. The check name can include the workflow name, so the spec does not guess it: it says that the ruleset requires the name that the check run reports, with that run's app as its source. Both are in `gh api repos/{owner}/{repo}/commits/<sha>/check-runs --jq '.check_runs[] | "\(.name)\t\(.app.slug)\t\(.app.id)"'`. The ruleset names both: the check name as `context`, and the app id as `integration_id`. With no `integration_id`, any app or token that can write commit statuses can report `gates` green.

A required check must always report. GitHub keeps a required check pending, and the merge blocked, when its workflow does not start. So the workflow that holds `gates`:

- has no `paths`, `paths-ignore`, or `branches-ignore` filter on `pull_request`, and its `branches` filter, if it has one, lists every protected branch. To skip work, skip jobs inside the workflow with a plan job (affected-only scope), not the workflow.
- also triggers on `merge_group` when a protected branch uses a merge queue. Without it, every queue entry waits for `gates` until it times out.

A commit message with `[skip ci]` skips the workflow too, so the pull request stays blocked until the next push. State this in the proposal.

A ruleset must never require a check that has not reported green: every pull request then waits forever. The spec states this as a constraint, not as an order of work. Two cases follow from it. A new required check reports green once before a ruleset names it. A ruleset that requires a check which the change renames or removes stops requiring it before that change merges: the old check never reports again.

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

When a deploy must wait for the gate on the same commit, the deploy workflow calls the gate workflow as a reusable workflow (`workflow_call`), and the deploy job `needs` it. Give the two workflows different `concurrency` groups: one shared group is a deadlock, and GitHub cancels the run.
