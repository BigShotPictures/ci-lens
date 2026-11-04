# CI design tree

The decision branches for the grill. Each branch lists the decision and the ledger facts that seed your recommendation. A branch is settled only when the user has answered it. Visit every branch. If one does not apply, the user confirms the reason.

1. **Ship target.** What does "safe to ship" mean here? Which branch deploys where, and what must be true before each deploy? Seed with the deploy path and the environments.
2. **Branch model.** The default branch, how work reaches it, any promotion flow (for example `dev` → `main`), hotfix routes, and merge methods. Seed with the merge history and the current branches.
3. **Enforcement.** One aggregate required check or many required checks, the bypass list, direct pushes, and who applies the host settings. Seed with the rulesets and protection responses.
4. **Job shape.** One job per gate, or jobs grouped by shared setup (the same install, the same services). One job per gate gives one status per gate but repeats installs. Grouped jobs share one install, and use `if: ${{ !cancelled() }}` so every step still reports. Seed with step timings and install costs.
5. **PR scope.** Run everything on every PR, or only affected tasks through a plan job. Affected-only must fail closed. Seed with the repo layout and today's wall time.
6. **Test tiers.** Which test kinds block PRs, which run after merge, and which run only locally. Also decide E2E sharding, and real services or doubles. Seed with the test surface and the timings.
7. **Flake policy.** Are retries allowed, and are they visible? Is there a quarantine, and who owns it? Seed with the rerun history.
8. **Coverage.** No floor, a floor on changed lines, or a global floor. Seed with current coverage, if it is measured.
9. **Security depth.** SAST, the audit failure level, license checks, and image scanning, each blocking or advisory. Seed with the stack and the deploy targets.
10. **Tool pinning.** Lockfile, digest-pinned image, or download plus checksum, for each tool. Seed with how each tool is installed today.
11. **Runners and caching.** The runner provider and size, the cache keys, and the budget. Seed with the runner labels and the timings.
12. **Time budget.** The target wall time for the PR gate. Seed with the measured critical path.
13. **Local parity.** The one local command, and any pre-commit or pre-push hooks. Seed with the task runner and how devs run checks today.
14. **Deploy coupling.** Does the deploy wait on the gate? Do environments restrict which branches can deploy? Seed with the deploy workflows.
15. **Rollout.** The order of the switch (workflow first, then the ruleset), and who runs the host settings. Seed with who has admin on the repo.
