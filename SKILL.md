---
name: ci-lens
description: Assess a repo's CI from facts, grill the user on every decision, and write a Today vs Proposed CI Lens report plus an exact implementation spec. Read-only except for those two files.
disable-model-invocation: true
---

# CI Lens

The goal is a proposal for CI that works as a **ship signal**: green means the code is safe to ship, and red names the reason. Each check is a **signal**: it catches one class of defect before production. The work runs in four phases. Track them with a todo list, and finish each phase's completion criterion before you start the next.

This skill writes a report and a proposal only. It does not change workflows, configs, code, dependencies, or host settings (rulesets, branch protection, environments). It writes two files only: `docs/ci-lens.html` and `docs/ci-lens-spec.md`. If the user asks to build the proposed CI, say that this is a separate task: the spec is its input.

## 1. Facts ledger

This skill covers GitHub Actions. If the repo's CI runs on another platform (GitLab CI, CircleCI, Buildkite, Jenkins), stop and tell the user.

Build a **facts ledger** of today's CI. Every row cites its evidence: `file:line`, a command and its output, a run ID, or an API response. A row with no evidence goes back to research.

- **Workflows.** For every workflow file on the repo's CI platform, record its triggers, jobs, `needs`, runners, timeouts, services, caches, permissions, action pinning, `continue-on-error`, `|| true`, and every `if:` that can skip a job.
- **Runners.** Record the runners the repo uses and the runners its organisation has.
  - Repo: the `runs-on:` values in each workflow file. Read multi-line and matrix values in the file itself.
  - Organisation: get the owner with `gh api repos/{owner}/{repo} -q '.owner.type + " " + .owner.login'`. Only when the type is `Organization`, use that login literally: `gh api orgs/<org>/actions/runners`, `…/actions/runner-groups`, and `…/actions/hosted-runners`. These need admin rights. When they refuse, record that.
  - Other repos in the org: `gh search code "runs-on:" --owner <org> --extension yml --limit 100 --json path,repository --jq '.[] | .repository.nameWithOwner + " " + .path'`, then the same with `--extension yaml`. Open each matched file to read its `runs-on` values. A label seen only in other repos is "seen in the org, access unconfirmed". The grill asks the user to confirm access.
- **Enforcement.** Record the default branch and the protection. Use these calls:
  - Default branch: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name`. Use that literal name in every call below. Never use `{branch}`: `gh api` fills it with the checked-out branch.
  - Effective rules, which work with read access: `gh api repos/{owner}/{repo}/rules/branches/<default>`.
  - Rulesets: `gh api repos/{owner}/{repo}/rulesets`, then each one by id, `gh api repos/{owner}/{repo}/rulesets/<id>`, for its rules and bypass actors.
  - Classic protection: `gh api repos/{owner}/{repo}/branches/<default>/protection`. It needs admin. Record a 403 or 404 as "not readable", not as "unprotected".
  - Record the required checks, the bypass lists, the merge methods, and the deploy environments with their branch rules.
  - Bots and apps that push to protected branches: scan recent commits on the default branch (`git log -n 200 --format='%an <%ae>' <default>`) for release bots such as changesets or semantic-release. They seed the bypass question.
- **Timings.** From recent successful PR runs (`gh run list --workflow <file> --event pull_request --limit 30 --json databaseId,conclusion,event,createdAt`, then `gh run view <id> --json jobs`), record the duration of each job and each step, the queue time, and the **critical path** (the longest chain of `needs`).
- **Reliability.** From the last 30 runs of each workflow (`gh run list --workflow <file> --limit 30 --json databaseId,conclusion,event,createdAt`), record the failure rate, the cancel rate, the rerun attempts, and the step that failed each time.
- **Test surface.** List every kind of test the codebase exposes: package scripts, Make targets, pytest markers, Playwright or Cypress configs, integration folders, migrations, and flow or contract suites. For each, record where it runs today, or that it does not run in CI.
- **Local parity.** Record the task runner and the commands devs run, and whether CI calls those same commands.
- **Deploy path.** Record what triggers each deploy, and whether the deploy waits for the gate.
- **Toolchains.** Map the toolchain surface with the table in [`references/research.md`](references/research.md). Use one researcher per toolchain, not per package: each researcher inspects its packages itself. Research each toolchain with the prompt in that file, all in one message.

Done when every workflow job, ruleset, runner source, test kind, deploy trigger, and toolchain has a ledger row with evidence, and every toolchain's research has come back.

## 2. Signal audit

Check the ledger against every signal class in [`references/signals.md`](references/signals.md). Give each class one verdict:

- **strong**: present, strict, blocking, and required.
- **weak**: present, but it warns only, can be skipped, is not required, or is not blocking. State which.
- **missing**: say what defect can ship today because of it.
- **n/a**: give the reason from the ledger.

Validate the research before it counts. Check that each candidate tool is current and not deprecated, that the pinned version exists, and that the command exits non-zero on failure (spot-run the cheap ones). Keep every valid candidate for the grill, deduped across toolchains so one tool covers one job repo-wide, and make each one name the defect it catches. If a toolchain comes back thin, stale, or with only one candidate for a signal that has several, research it again.

Done when every signal class has a verdict, with evidence from the ledger.

## 3. Grill

Grill the user with [`references/grilling.md`](references/grilling.md) on the design tree in [`references/design-tree.md`](references/design-tree.md), seeded with the ledger and the audit. Finding facts is your job, and making decisions is the user's job.

Do not send the whole design tree at once. Each round, ask only the frontier: the questions whose answers do not hang on another open question. Give a recommended answer for each. Wait for the answers, then ask the questions they unlock.

When the harness has a question tool (for example `ask` in omp, or `AskUserQuestion` in Claude Code), ask each round with it: one question per decision, with your recommended answer as the first option. Use the text format in `grilling.md` only when no such tool exists.

`AskUserQuestion` takes at most 4 questions per call, and 2 to 4 options per question. Split a round into calls of at most 4 questions. When a decision has more than 4 established options, ask it in the text format from `grilling.md`. Never drop an established option to fit the tool.

Each question must be one real decision:

- **One decision per question.** When options differ in more than one way, split them into separate questions.
- **Only open decisions.** When a rule in [`references/ci-design.md`](references/ci-design.md) or a ledger fact settles a question, do not ask it. State the rule in the proposal. The design tree marks which branches a rule settles.
- **Established options.** Give the choices that teams commonly use for this decision, including today's setup when it is different. Do not give only variants of your recommendation.
- **Tool choices list the leading tools.** Offer the most used tools and the fast-rising ones from the candidates in the research output (for web lint: oxlint, Biome, ESLint). Do not spend an option on "none": the user can always type their own answer.
- **Never recommend leaving a signal out.** For a weak or missing signal, the recommended answer adds or strengthens it. When the tool is noisy today, recommend adding it too, and ask the Adoption question for how to add it.
- **Runner choices include the org's runners.** When the organisation already has self-hosted, larger, or third-party runners, offer them next to GitHub-hosted runners. Offer a self-hosted runner for PR jobs only when the repo is private, or its runners are ephemeral and isolated. A public repo that takes fork PRs keeps PR jobs on GitHub-hosted or third-party hosted runners, such as Blacksmith. Mark any org label whose access is unconfirmed.

The proposal holds only settled decisions. Anything you would write as "TBD", "open question", or "follow-up" is a question for the next round.

Done when the frontier is empty and the user confirms you share one understanding.

## 4. Report, proposal, and spec

Write two files from the same settled decisions:

- `docs/ci-lens.html`, from [`template/ci-lens.html`](template/ci-lens.html). Replace only the data block, and follow [`references/template.md`](references/template.md). The Today view is the report: the measured facts and the audit verdicts. The Proposed view is the proposal. Open the file in a browser and run the checks listed in that reference.
- `docs/ci-lens-spec.md`, following [`references/spec.md`](references/spec.md). It is the implementation spec: exact commands, workflow changes, host-setting calls, rollout, and acceptance tests.

Job names, gate names, and times must match in both files. Give both files to the user and revise them until they approve.

Do not commit the files unless the user asks. Warn the user when the repo is public or `docs/` is served by GitHub Pages: the files list CI weaknesses.

Done when the user explicitly approves both files. Then report their paths, the signals that are weak or missing today, and the gate set, required check, and critical path the proposal plans.
