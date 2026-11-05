# CI design tree

The decision branches for the grill. Each branch lists the decisions it holds and the ledger facts that seed your recommendation. A branch with several decisions is several questions: ask each one on its own. Many branches hang on earlier ones: for example, the bypass actors depend on the branch model. Ask a branch only after the branches it depends on are settled. Visit every branch. If one does not apply, the user confirms the reason.

A branch is settled when the user has answered all of its open questions. A decision that a rule in [`ci-design.md`](ci-design.md) settles is not an open question: do not ask it, and state the rule in the proposal.

1. **Ship target.** What does "safe to ship" mean here, and what must be true before each deploy? What starts a deploy: a push to a branch, a version tag (`v*`), a GitHub release, or a manual run? Seed with the deploy path and the environments.
2. **Branch model.** Offer the established models, not only variants of today's:
   - Trunk-based (GitHub flow): short-lived branches merge into `main`, and `main` deploys.
   - Trunk with release tags: `main` is always releasable, and a version tag deploys it.
   - Trunk with release branches: `release/*` branches cut from `main` take only fixes.
   - Environment branches: `dev` → `staging` → `main`, one branch per environment.
   - GitFlow: `develop`, `release/*`, and `hotfix/*` around `main`.

   Ask the merge method and the hotfix route as separate questions. Seed with the merge history, the tags, and the current branches.
3. **Enforcement: bypass actors.** Which bots or apps may push to protected branches or bypass the ruleset? Seed with the bots and apps the ledger found on the default branch, such as release bots (changesets, semantic-release). A release bot missing from the list breaks releases, so seed the list with every such bot. The required check (`gates`), the pull request rule, the empty bypass list for everyone else, and blocked force push and deletion are fixed by `ci-design.md`. State them in the proposal and do not ask.
4. **PR scope.** Run everything on every PR, or only affected tasks through a plan job. Affected-only must fail closed. Seed with the repo layout and today's wall time.
5. **Signals and tools.** One question per weak or missing signal class from the audit. Offer the validated candidates from the research output for that signal: the most used and the fast-rising leading tools. Never offer "none". The recommended answer adds the signal. Seed with the audit verdicts and the candidate tools.
6. **Adoption.** One question per new strict tool that fails on today's tree. Options: fix all findings in the same change that adds the tool; a baseline or ratchet file that fails only on new findings; scope the gate to changed paths first. The recommended answer still adds the tool. Seed with the finding counts from the research.
7. **Test tiers.** For each test kind in the ledger, where it runs: every PR, after merge, on a schedule, or only locally. Ask one question per test kind. Ask E2E sharding only when E2E blocks PRs and sits on the critical path. Ask real services or doubles once for each suite that needs services. Seed with the test surface and the timings.
8. **Flake policy.** Are retries allowed, and are they visible? Is there a quarantine, and who owns it? Seed with the rerun history.
9. **Coverage.** No floor, a floor on changed lines, or a global floor. Seed with current coverage, if it is measured.
10. **Security depth.** SAST, the audit failure level, license checks, and image scanning, each blocking or advisory. Seed with the stack and the deploy targets.
11. **Tool pinning.** Settled by `ci-design.md` (Hardening): each tool is pinned in a lockfile or in an image pinned by digest, and a downloaded binary gets a SHA-256 check. Name the pin for each tool in the proposal. Ask only for a tool that offers none of these. Seed with how each tool is installed today.
12. **Runners.** The runner provider and size: GitHub-hosted, GitHub larger runners, or the self-hosted and third-party runners the organisation already has. Offer a self-hosted runner for PR jobs only when the repo is private, or its runners are ephemeral and isolated. A public repo that takes fork PRs keeps PR jobs on GitHub-hosted or third-party hosted runners, such as Blacksmith. Mark org labels whose access is unconfirmed. Ask the runner cost budget as its own question. Caches follow the rules in `ci-design.md`. Seed with the runner labels, the org's runners, and the timings.
13. **Time budget.** The target wall time for the PR gate. Seed with the measured critical path.
14. **Local parity.** The local command is the aggregate gate target, as `ci-design.md` requires, so do not ask for it. Ask only whether pre-commit or pre-push hooks run it, and which. Seed with the task runner and how devs run checks today.
