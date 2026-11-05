# Writing the CI spec

Write `docs/ci-lens-spec.md` next to `docs/ci-lens.html`. The page shows why. The spec says exactly what to build and how to prove it works. A human or an agent with no access to this conversation must be able to implement it without asking a question.

## Rules

- **Settled decisions only.** Every line comes from the facts ledger, a `ci-design.md` rule, or a grill answer. No "TBD", no options, no "consider".
- **Exact.** Give the full command for every gate, the runner label for every job, the cache key for every cache, the pinned version or digest for every tool, and the exact `gh api` call for every host setting. Write `<digest>` or `<sha>` only for a value that the implementer must read at build time, and say how to read it.
- **Same names as the page.** Job names, gate names, and estimated times match `docs/ci-lens.html`. If you change one file, change the other.
- **Plain words.** Short sentences. Tables for lists of gates, jobs, and tests.

## Outline

Use these sections, in this order. Leave a section out only when it has nothing, and say so in one line.

1. **Header.** Repo, base branch and SHA, date, and a link to `docs/ci-lens.html`. One line: "Every decision below is settled. If a fact turns out wrong while implementing, stop and re-run CI Lens."
2. **Goal.** What green `gates` means for this repo, in one or two sentences, from the Ship target answer.
3. **Settled decisions.** A table: id (`D1`, `D2`, …), decision, answer. One row per grill answer. Then one line that lists the `ci-design.md` rules the proposal applies without asking.
4. **Gate commands.** A table: target, exact command, what makes it fail. Name the task runner and the file (for example the root `Makefile`). Mark the checks that run in CI only (live advisory feeds) and the aggregate `gate` target.
5. **Workflow changes.** Per workflow file, a table: job, change (new, changed, removed, unchanged), runner, and steps in order. Then the workflow-wide settings: triggers, concurrency, permissions, timeouts, checkout settings, action pinning. For a removed job, say where its work goes. Put any non-trivial step as a diff, or point to the panel in `docs/ci-lens.html` that has it.
6. **Tool setup.** Per new tool: version, where it is pinned (lockfile, image digest, checksum), its strict config, and the Adoption answer (fix all findings, baseline file and its path, or changed paths first), with the finding count from the research.
7. **Host settings.** The exact `gh api` calls in the order to run them: rulesets, environments and their branch policies, default branch, merge methods. Put full request bodies in the appendix. Say that they apply only at the rollout step that follows the first green `gates` run.
8. **Rollout.** Numbered steps: the PRs that land the change, reading the exact check name from the first green run, applying the host settings, and updating any docs that describe the old flow.
9. **Acceptance.** A table: gate, the violation to plant, the expected result. One row for every gate and for the ruleset (a merge with `gates` red is blocked). Then the other done checks: the local `gate` passes on a clean checkout, `actionlint` and `zizmor` are clean, the first green PR meets the time budget, and `docs/ci-lens.html` gets the measured times.
10. **Out of scope.** Each signal or option the user chose not to add, with the user's reason from the grill, so the implementer does not add it.
11. **Appendix.** Full request bodies (ruleset JSON), long diffs, and config files.
