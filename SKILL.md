---
name: ci-lens
description: Assess a repo's CI from facts, grill the user on every decision, show today vs proposed in the CI Lens HTML, then implement the approved CI and prove every gate bites.
disable-model-invocation: true
---

# CI Lens

The goal is CI that works as a **ship signal**: green means the code is safe to ship, and red names the reason. Each check is a **signal**: it catches one class of defect before production. The work runs in six phases. Track them with a todo list, and finish each phase's completion criterion before you start the next.

## 1. Facts ledger

Build a **facts ledger** of today's CI. Every row cites its evidence: `file:line`, a command and its output, a run ID, or an API response. A row with no evidence goes back to research.

- **Workflows.** For every workflow file on the repo's CI platform, record its triggers, jobs, `needs`, runners, timeouts, services, caches, permissions, action pinning, `continue-on-error`, `|| true`, and every `if:` that can skip a job.
- **Enforcement.** Record the default branch, the rulesets and branch protection (`gh api repos/{owner}/{repo}/rulesets`, `…/branches/{branch}/protection`), the required checks, the bypass lists, the merge methods, and the deploy environments with their branch rules.
- **Timings.** From recent successful PR runs (`gh run list --workflow <file> --json databaseId,conclusion,event`, then `gh run view <id> --json jobs`), record the duration of each job and each step, the queue time, and the **critical path** (the longest chain of `needs`).
- **Reliability.** From the last 30 runs, record the failure rate, the cancel rate, the rerun attempts, and the step that failed each time.
- **Test surface.** List every kind of test the codebase exposes: package scripts, Make targets, pytest markers, Playwright or Cypress configs, integration folders, migrations, and flow or contract suites. For each, record where it runs today, or that it does not run in CI.
- **Local parity.** Record the task runner and the commands devs run, and whether CI calls those same commands.
- **Deploy path.** Record what triggers each deploy, and whether the deploy waits for the gate.
- **Technologies.** Map the technology surface with the table in [`references/research.md`](references/research.md). Research each technology with the prompt in that file, one subagent per technology, all in one message.

Done when every workflow job, ruleset, test kind, deploy trigger, and technology has a ledger row with evidence, and every technology's research has come back.

## 2. Signal audit

Check the ledger against every signal class in [`references/signals.md`](references/signals.md). Give each class one verdict:

- **strong**: present, strict, blocking, and required.
- **weak**: present, but it warns only, can be skipped, is not required, or is not blocking. State which.
- **missing**: say what defect can ship today because of it.
- **n/a**: give the reason from the ledger.

Validate the research before it counts. Check that each tool is current and not deprecated, that the pinned version exists, and that the command exits non-zero on failure (spot-run the cheap ones). Keep one tool per job across technologies, and make each kept tool name the defect it catches. If a technology comes back thin or stale, research it again.

Done when every signal class has a verdict, with evidence from the ledger.

## 3. Grill

Grill the user with [`references/grilling.md`](references/grilling.md) on the design tree in [`references/design-tree.md`](references/design-tree.md), seeded with the ledger and the audit. Finding facts is your job, and making decisions is the user's job. Each round, ask the whole frontier and give a recommended answer for each question.

The proposal holds only settled decisions. Anything you would write as "TBD", "open question", or "follow-up" is a question for the next round.

Done when the frontier is empty and the user confirms you share one understanding.

## 4. Proposal

Write `docs/ci-lens.html` from [`template/ci-lens.html`](template/ci-lens.html). Replace only the data block, and follow [`references/template.md`](references/template.md). Open the file in a browser and run the checks listed in that reference. Then give the file to the user and revise it until they approve.

Done when the user explicitly approves the proposal. Approval is the gate before any repo change.

## 5. Implement

Move the repo to the approved proposal, following [`references/ci-design.md`](references/ci-design.md).

- Give every gate one **atomic command**: one target that exits non-zero on failure. The local command and every CI job call these same targets.
- Use the harness's subagent tool to send one general subagent per technology slice, all in one message. Give each one its slice's part of the approved proposal. Each one edits its own manifests and configs and exposes its atomic commands. Subagents do not run installs, formatters, linters, or tests. Slices can share a lockfile, so you run one install per ecosystem after they finish. If the harness has no subagent tool, do the slices yourself, one at a time.
- You wire the cross-cutting parts yourself: the local command, the workflows, and the aggregate gate.
- Host settings (rulesets, the default branch, environments) change things outside the repo. Show the user the exact `gh api` calls, and run them only after an explicit yes.

Done when every gate in the proposal has its atomic command, its CI job, and its place in the aggregate gate.

## 6. Prove

- Run the local command on a clean tree. Every gate runs, and the tree passes.
- **Bite-test** every gate: plant one violation it should catch, see that gate go red, then revert. A gate that stays green is misconfigured.
- Lint the workflows with `actionlint` and `zizmor`.
- After the first CI run on the new workflow (push only with the user's yes), read its step times. Update `docs/ci-lens.html` so the Proposed view shows measured times instead of estimates.

Report the gate set, the local command, the CI jobs, the required check, the bite-test results, and the critical path before and after.
