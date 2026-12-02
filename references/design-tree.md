# CI design tree

Show these decisions on the [decisions board](board.md), not one by one in the chat. Each branch lists the decisions it holds and the ledger facts that seed your recommendation. If a branch holds several decisions, show each on its own. Give each option one plain sentence and an official link when there is one, as the board's content rules say. Visit every branch. Put any branch that does not apply in `settled`, with the reason.

A branch is settled when the user has answered all of its open questions. A decision that a rule in [`ci-design.md`](ci-design.md) settles is not an open question: do not ask it, and state the rule in the proposal.

The board runs in rounds, as [`board.md`](board.md) says. A pick must never change what another decision on the same board means, so a decision is asked only after the decisions it hangs on.

**Round 1** holds the decisions that open the others, and no other:

- The branch model (2).
- The PR scope (4).
- The stack (5): each tool that would cover two or more signal classes.
- Where each test kind runs (7).

**Round 2** holds the rest, written for those answers. What starts each deploy (1), the merge method, the hotfix route, the merge queue, and the bypass actors (3) hang on the branch model. Each signal row (5), its adoption (6), and its security depth (10) hang on the stack answer that gives its tool. The flake policy (8), E2E sharding and the services (7), and the coverage floor (9) hang on the test tiers. The runner provider (12) and the time target (13) hang on the PR scope and the test tiers: their estimates are for the jobs that those answers give. Hooks (14) hang on the stack. A decision that hangs on a round 2 answer waits for round 3: the adoption of a tool that the user picked in round 2 against your recommendation.

1. **Ship target.** What does "safe to ship" mean here, and what must be true before each deploy? What starts a deploy: a push to a branch, a version tag (`v*`), a GitHub release, or a manual run? Seed with the deploy path and the environments.
2. **Branch model.** Offer the established models, not only variants of today's:
   - Trunk-based (GitHub flow): short-lived branches merge into `main`, and `main` deploys.
   - Trunk with release tags: `main` is always releasable, and a version tag deploys it.
   - Trunk with release branches: `release/*` branches cut from `main` take only fixes.
   - Environment branches: `dev` → `staging` → `main`, one branch per environment.
   - GitFlow: `develop`, `release/*`, and `hotfix/*` around `main`.

   Ask the merge method, the hotfix route, and the merge queue as separate questions. For the merge queue, the options are: off, or on for the protected branches. Recommend it only when the ledger shows a red run on a protected branch that followed a green pull request. A merge queue needs a repository that an organisation owns, and a private repository also needs GitHub Enterprise Cloud. Read the plan with `gh api orgs/<org> -q .plan.name`. When the repository cannot have a merge queue (a user-owned repository, or a private one on a plan below `enterprise`), do not ask, and state the reason. Seed with the merge history, the tags, the current branches, the number of pull requests merged per day, and those red runs.
3. **Enforcement: bypass actors.** Which bots or apps may push to protected branches or bypass the ruleset? Seed with the bots and apps the ledger found on the default branch, such as release bots (changesets, semantic-release). A release bot missing from the list breaks releases, so seed the list with every such bot. The required check (`gates`), the pull request rule, the empty bypass list for everyone else, and blocked force push and deletion are fixed by `ci-design.md`. State them in the proposal and do not ask.
4. **PR scope.** Run everything on every PR, or only affected tasks through a plan job. Affected-only must fail closed. Seed with the repo layout and today's wall time.
5. **Signals and tools.** First the stack, in round 1. The research output shows which tools cover two or more signal classes: a linter that also formats and holds the project rules, a code analyser that finds dead code, forbidden imports, and long functions, a scanner that reads dependencies, images, and config. Ask one decision for each such group of classes. Its options are the validated candidates that cover the group, alone or as a set ("Oxlint + Oxfmt"). Its `fact` names the classes.

   **Lint rules.** List this step in `opens` until the user picks a linter. In the next round, ask which rule set to use. Use `cards` and set `needs` to the decision that supplied the linter. Use the actual answer, not the recommended tool or the formatter. For Oxlint, offer the four GitHub projects in the order shown in `lint-rules` in the [round 2 example](../template/ci-board.example-2.json), with their short descriptions and links. For other linters, offer their own compatible rules: for example, typescript-eslint's type-checked presets for ESLint, or selected built-in rule groups for Biome. Link to the upstream source and say what each choice catches. Check version and framework requirements; flag any required upgrade. Include the option to keep the linter without adding rules. Carry only the chosen rules into the proposal and spec.

   In round 2, add one row per weak or missing signal class from the audit. A class that the stack answer covers has no tool question: its row names that tool and asks only where it runs and how it starts. When adoption depends on the rule set, ask it after that pick; never reuse findings from a different linter or preset. For every other class, offer the validated candidates from the research output for that signal: the most used and the fast-rising leading tools. Never offer "none". The recommended answer adds the signal. Seed with the audit verdicts and the candidate tools.
6. **Adoption.** One question per new strict tool that fails on today's tree. Options: fix all findings in the same change that adds the tool; a baseline or ratchet file that fails only on new findings; scope the gate to changed paths first. The recommended answer still adds the tool. Seed with the finding counts from the research.
7. **Test tiers.** For each test kind in the ledger, where it runs: every PR, after merge, on a schedule, or only locally. Ask one question per test kind. Ask E2E sharding only when E2E blocks PRs and sits on the critical path. Ask real services or doubles once for each suite that needs services. Seed with the test surface and the timings.
8. **Flake policy.** Are retries allowed, and are they visible? Is there a quarantine, and who owns it? Seed with the rerun history.
9. **Coverage.** No floor, a floor on changed lines, or a global floor. Seed with current coverage, if it is measured.
10. **Security depth.** SAST, the audit failure level, license checks, and image scanning, each blocking or advisory. A dependency audit reads a live advisory feed, so the same commit can pass today and fail tomorrow. Ask where it blocks as its own question: on every pull request; on pull requests that change a lockfile, plus a scheduled run on the default branch; or on the scheduled run only. Seed with the stack and the deploy targets.
11. **Tool pinning.** Settled by `ci-design.md` (Hardening): each tool is pinned in a lockfile or in an image pinned by digest, and a downloaded binary gets a SHA-256 check. Name the pin for each tool in the proposal. Ask only for a tool that offers none of these. Seed with how each tool is installed today.
12. **Runners.** The runner provider. Offer these options:
   - The provider the repo uses today.
   - The runners the organisation already has: self-hosted, GitHub larger runners, or third-party. Mark org labels whose access is unconfirmed.
   - The established third-party providers for GitHub Actions. Leads, not the full list: Blacksmith, Depot, Namespace, WarpBuild, Ubicloud. Check which are current.
   - GitHub-hosted runners, as one option.
   - The organisation's own machines.

   For each option, say who runs the machines and give the provider's listed rate for a 2 vCPU Linux runner. Use the provider's price page as the option's link and record its URL and the date in the ledger's Cost row. Give no rate for a page you did not read. Estimate what the proposed pipeline costs there per month at the measured runs per month. If the rate or estimate is unavailable, say why. Cost is information you give, not a question you ask.

   Offer a self-hosted runner for PR jobs only when the repo is private or its runners are ephemeral and isolated. A public repo that takes fork PRs keeps PR jobs on GitHub-hosted or third-party hosted runners. The proposal picks each job's runner size by the Job shape rules in `ci-design.md`. Use the timings to justify the size and state its cost. Do not ask the user to pick a size. Caches follow the rules in `ci-design.md`. Seed with the runner labels, the org's runners, the timings, the measured runner minutes per week, and the price pages.
13. **Time target.** Optional. The wall time that the PR gate aims for. The recommended answer is "as fast as possible", with no number. The other options are a few targets around the measured critical path. A target is a goal that the report checks, not a limit that the proposal can promise. No answer is a valid answer. Seed with the measured critical path and the estimate for the proposal.
14. **Local parity.** The local command is the aggregate gate target, as `ci-design.md` requires, so do not ask for it. Ask only whether pre-commit or pre-push hooks run it, and which. Seed with the task runner and how devs run checks today.
15. **Artifacts.** Settled by `ci-design.md` (No artifacts on GitHub): the proposal uploads nothing to GitHub artifact storage, and it removes every upload the ledger found. State it and do not ask. Ask only for an upload that something outside the run reads, and that cannot be made again or cached: first keep it or drop it, then where it goes. The options for where are the object stores the repo or the organisation already uses (Cloudflare R2, Backblaze B2, S3), then a new bucket. GitHub artifact storage is never the recommended answer. Seed with the uploads in the ledger, what reads each one, and the object storage the ledger found.
