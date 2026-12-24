# Writing the CI spec

Write `docs/ci-lens-spec.md` next to `docs/ci-lens.html`. The page shows why. The spec states the outcome: what is true when the CI is built, and what an observer reads to see it. A person or an agent with no access to this conversation builds the CI from it without asking a question.

The spec is not a runbook and not a guide. It never says how to build. The implementer has the repo, and chooses the files, the commands, and the order of work.

## Rules

- **Outcomes, not steps.** Every line states a fact about the finished CI: "`gates` is the only required check on `dev` and `main`", not "add a `gates` job, then call the rulesets API". Write no workflow YAML, no scripts, no config file contents, no request bodies, no command flags, no list of files to change, and no ordered procedure.
- **Each outcome has its proof.** Say what an observer reads to see that the outcome holds: a check run, a field of an API response, a log line, a refused merge. A read-only command is a good proof. A command that changes something is a step: leave it out.
- **Exact where the value is the outcome.** Names (jobs, checks, gate targets), runner labels, tool versions that the grill settled, targets, floors, and counts are exact. An implementation detail is not an outcome: leave it open.
- **Constraints, not instructions.** When the way to build carries a risk, state the condition that holds at all times, not the order of work: "no protected branch ever requires a check that has not reported green", not "apply the ruleset after the first green run".
- **Settled decisions only.** Every line comes from the facts ledger, a `ci-design.md` rule, or a grill answer. No "TBD", no options, no "consider".
- **Same names as the page.** Job names, gate names, times, and runner minutes match `docs/ci-lens.html`. If you change one file, change the other.
- **Plain words.** Short sentences. Tables for lists of gates, jobs, and outcomes.

Test each section with two questions. Can two implementers build it in two different ways and both pass? If not, the spec says too much: remove the how. Can one of them build something the user did not agree to and still pass? If so, the spec says too little: add the outcome that stops it.

## Outline

Use these sections, in this order. Leave a section out only when it has nothing, and say so in one line.

1. **Header.** Repo, base branch and SHA, date, and a link to `docs/ci-lens.html`. Two lines: "This spec states outcomes. How to reach them is the implementer's choice." and "Every decision below is settled. If a fact here is wrong, stop and re-run CI Lens."
2. **Goal.** What green `gates` means for this repo, in one or two sentences, from the Ship target answer.
3. **Settled decisions.** A table: id (`D1`, `D2`, …), decision, answer. One row per grill answer, the answers that keep today's setup too. Then one line that lists the `ci-design.md` rules the proposal applies without asking, and one row for each decision that a ledger fact settled, marked "not asked". A rule or a settled item that the user kept as today is not in that line: it is under Out of scope.
4. **Gates.** A table: gate (the name of its target), the defect it catches, the tool and version when the grill chose one, what makes it fail, where it runs (every pull request, pull requests into a named branch, a schedule, or locally only), and its adoption state: zero findings, a baseline with its finding count, or "not measured" for a tool the repo does not have yet. State once what holds for all of them: each gate is one target of the repo's task runner (name the runner) that exits non-zero on failure, CI and the local aggregate `gate` target call the same targets, and which gates stay out of the local aggregate: the ones that read a live feed, and the ones that the grill moved off the normal pull request run.

   When the user picked Tear, the table has one row for the journeys and one row for each other test kind the user accepted, not one row for Tear. Each row names the code that it covers, by `file:line` from the ledger, and the rule that must hold there: "no order of replies shows an old search result". Then list each journey of the old scripted suite with the kind of Tear test that replaces it, and state that no scripted browser journey remains. List each other test that uses the old runner, its config, or its package, by `file:line`: it still runs where it runs today, with what it needs. State that the runner, the config, and the package are gone only when that list is empty. State the rules of "As a gate" in [`e2e-tools.md`](e2e-tools.md) as facts, with the seed, the run count, and the journeys that the repeat rule covers. The tests do not exist yet, so the spec is what makes sure that each one is built.
5. **Pipeline.** A table of jobs: name, change (new, changed, removed, unchanged), the gates it holds, runner label, when it runs, and timeout. For a removed job, say where its signal goes. Then the properties that hold for every workflow, each as one fact: what starts the gate workflow and that nothing can skip it, `gates` is the one required check and is red unless every job matched its plan, what the token may do, what is pinned, superseded runs are cancelled, and nothing is uploaded to GitHub artifact storage. Leave out a property whose rule the user kept as today. Then what is true before each deploy starts.
6. **Time and cost.** The same numbers as the strip in `docs/ci-lens.html`: the critical path and the runner minutes for one pull request run, measured for today and estimated for the proposal, with the split per runner label and the jobs that are not measured. If the user gave a time target, state it as a number for one pull request run. Write the outcome as one line: "a normal green pull request run meets the time target". If the user gave no target, give the estimated critical path as the outcome. Mark it as an estimate, not a limit. Give the estimated runner minutes for one run and the estimated cost per month at the measured runs per month, with the rate and its source.
7. **Host state.** The end state of each protected branch and each environment, as facts: a pull request is required, the required check by its name and its source app, the bypass actors, force push and deletion, the merge methods, the merge queue, and the branches each environment accepts. Write no API call and no request body.
8. **Needs and constraints.** What the work needs and the implementer cannot make: the access (for example admin on the repo), the secrets by name only, and the accounts. Then the conditions that hold during the work and after it:
    - No protected branch requires a check that has not reported green.
    - No gate is weakened, no baseline grows, and no finding is suppressed to get a green run.
    - Nothing made to prove a gate reaches a protected branch.
    - No doc describes the old flow. List the docs that describe it today, with `file:line`.
    - When Tear replaces a scripted suite: each scripted journey runs, and blocks where it blocks today, until its Tear test has caught a planted defect and meets the repeat rule.
    - No test outside the browser journeys loses its runner, its config, or its place in CI.
9. **Acceptance.** A table: the outcome, the defect that shows it (in words, for example "an unused export in a new file"), and the proof (the job that goes red and what its reason names). One row for every gate, kept gates too. With Tear, that means one row for each replaced journey and one for each other test kind: its defect is one planted in the code that the test covers, and its proof has the replay token from the log. For a journey that the repeat rule covers, the proof also has the 20 runs on one commit. One row for `gates`: a failed or cancelled job makes it red. One row for the ruleset: a pull request with `gates` red cannot merge. One row for each deploy rule. The implementer chooses how to show each defect. A gate that runs only on a schedule can also start on demand, so that its row can be shown.
10. **Finished when.** A list of conditions, each with its proof:
    - The local `gate` target passes on a clean checkout.
    - `actionlint` and `zizmor` report nothing on the workflows. Name each runner label that GitHub does not host: `actionlint` accepts it.
    - Every Acceptance row has its evidence: the run ID, written in the row.
    - The host state is as section 7 says, read from the API.
    - A normal pull request is green, and within the time target when the user gave one. A results table holds the run ID, the measured critical path, and the measured runner minutes per label.
    - `docs/ci-lens.html` shows the measured values. Copy the field list from "After the build" in `template.md` into the spec: the implementer cannot read the files of this skill.
    - Nothing made for proof remains: no branch, no pull request, no file.

    End the section with this line: "Finished when every line above holds and every proof is recorded. If a line cannot hold, stop and report. Never weaken a gate to make it pass."
11. **Out of scope.** Each change the user declined, so the implementer does not make it: each signal or option the user kept as today, and each `ci-design.md` rule or settled item the user kept as today, with what stays. Give the user's reason when they gave one.
