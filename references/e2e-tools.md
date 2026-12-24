# Browser test tools

Read this file when the repo has a browser UI. Playwright, Cypress, and Selenium suites run the journeys that someone wrote. Tear and Bombadil also look for the failing order of steps that nobody wrote. So the grill recommends Tear in place of a scripted suite, never next to it.

The facts below come from the official docs of Tear 0.4.0 and Bombadil 0.9.0. The research checks them again for the current versions.

## The question

Ask it in round 1, as a `cards` decision: "What tests the browser UI?" Where the browser tests run stays its own decision (Test tiers). Both are on the same board, so the texts of that decision say "browser tests" and name no tool.

| Option | What it is | Offer it |
|---|---|---|
| [Tear](https://github.com/anomalyco/tear) | Runs the real app through many orders of actions, replies, and timers. It cuts a failure down to the shortest steps and prints a token that replays it. It also tests code outside the browser. It replaces the scripted suite: each journey becomes a Tear test. | Always. Recommended. |
| [Bombadil](https://github.com/antithesishq/bombadil) | Explores a running site by itself, and checks rules after each step. Its default rules find uncaught errors and HTTP errors with no test code. It does not promise to walk a given journey, so a scripted suite stays next to it. | Always |
| The scripted suite | The suite the repo has today, or Playwright when it has none. | Always. It is `today` when the repo has a suite. |
| Skip | No browser tests. | Only when the repo has no suite. It is then `today`. |

Recommend Tear for three reasons, and put the one that fits the repo in the option's `desc`:

- **It covers more than the browser.** One tool gives the test kinds in the table below.
- **It can block a merge.** With a fixed seed and a fixed number of runs, Tear makes the same choices each time. Where it also controls the clock and the network, the same commit gives the same result. Where it does not, a test blocks a merge only after it has shown that it repeats: see "As a gate". Bombadil has no seed option and stops on a time limit, so two runs of one commit can differ.
- **A failure is read in the log.** The replay token is one line of text. Bombadil replays from a trace file, which the No artifacts rule in [`ci-design.md`](ci-design.md) does not upload, and its docs do not guarantee that the replay succeeds.

Recommend Bombadil instead only when no row of the table below has a target in the repo.

The board shows a `note` only for a pick against the recommendation, so put a limit of Tear that applies in the option's `desc` or in the `fact`:

- Its model, component, and system tests need Bun on the runner, also in a Node project.
- Its browser host runs Chromium only, serves the page from static files, and refuses service workers. The next section says where the other journeys go.

## Replacing the scripted suite

When the user picks Tear, the proposal has no scripted suite. Each journey of the old suite goes to one of these:

| The journey | Becomes |
|---|---|
| A page built to static files | A browser system test. Tear controls the clock, the network, and the order of messages. |
| A page that a server renders (Next.js, Django, Rails), a page with a service worker, or a run in Firefox or WebKit | A model test whose host starts the production build and drives a real browser. |
| One component with no server | A component test |

In the second case, Tear controls the actions and their order, but not the clock or the network of the page. The same commit can then pass once and fail once, and a failure that hangs on timing can fail to replay. A scripted suite has the same weakness. Say so in the proposal, hold these journeys to the repeat rule in "As a gate", and cover the races with component tests.

The host drives the browser through the `playwright-core` library, which Tear's own browser package uses too. That is a browser driver, not a second suite.

**Remove only what the journeys used.** The specs of the journeys and their job steps go away. The test runner, its config, and its package go away only when nothing else in the repo uses them: a Playwright setup can also run API request tests, component tests, or visual checks. Those are not browser journeys. They keep their runner, their config, and the place where they run today. Name each one in the proposal by `file:line`, or say that the ledger found none.

The proposal states these as outcomes:

- Every journey of the old suite has a Tear test, listed by the old `file:line`.
- A scripted journey goes away only when its Tear test has caught a planted defect and meets the repeat rule. Until then the scripted journey still runs, and still blocks where it blocks today.
- Every other test that uses the old runner still runs.
- The job keeps its name, so `gates` does not change. The page shows it as changed.

## What Tear opens

When the user picks Tear, round 2 asks about every kind that has a target in the ledger. Do not stop at the browser: the other kinds are the reason for the recommendation.

| Kind | Catches | Target in the ledger | Runs in |
|---|---|---|---|
| Browser system | a page and its backend that disagree when replies and pushes arrive in another order | a page built to static files, with a Bun, Node, or Workers backend | `tear test`, `*.system.ts` |
| Component | an old search result over a new one, a double submit, a timer race | a stateful UI component: debounce, async search, dialog, optimistic submit | `tear test`, `*.tear.tsx` |
| Model | wrong state after a sequence of actions, lost updates, two workers that claim one job | a cache, a queue, a cart, a state machine, or an API with rules across several calls | `tear test`, `*.tear.ts` |
| Property | an input that breaks a rule: a round trip, a total, an order | a parser, an encoder, a data structure, or a pure function, in TypeScript, Rust, or Swift | the test runner the repo has |
| Outside service | a cut stream, an error at a bad moment, a request sent twice | calls over HTTP to an LLM, payment, or login service whose base URL can be set | a model, component, or system test |
| Database race | two transactions that both pass a check | concurrent transactions on MySQL 8.4.3 or newer. Tear has no PostgreSQL support. | `tear test`, with its own `mysqld` |
| Cloudflare | two requests that reach a Durable Object in a bad order | Workers, Durable Objects, D1, or KV | `tear test`, `*.system.ts` |
| Mobile | wrong state after a sequence of actions in the app | an iOS or Android app, with a simulator or emulator on the runner | `tear test --listen` |

Plain create, read, update, and delete with no rule across calls is not a target: unit tests cover it.

- **One `signal` row for each kind with a target**, with `round: 2`, `verdict: "missing"`, and `needs` set to this question and to the decision about where the browser tests run. The `fact` names the target by `file:line`. The recommended answer adds the kind. `today` is "skip". Use the kind's defect as `catches`. The journeys have no row: the user accepted them with Tear.
- **One `settled` entry for the kinds with no target**, with the ledger fact that rules them out.
- **One `settled` entry for the repeat rule**, when a journey is on a page whose clock and network Tear does not control.
- **Recommend the pull request** for a kind that needs only the repo's own code. Recommend a schedule for a kind that needs a simulator, or when its measured time does not fit the time target.
- **Group the kinds that `tear test` runs into the browser test job.** Property tests stay in the job of their test runner.
- **A "PR" option says that it blocks the merge only when its job runs on pull requests.** Put the decision that places that job in `needs`: the browser tests for the `tear test` kinds, the unit tests for property tests. When the answer took the job off pull requests, the "PR" option runs the kind in a job of its own: add that job as a node, and say so in the `desc`.
- **A "nightly" option changes the pipeline.** Put one node for the nightly Tear job in `pipeline` with lane `off`. The "nightly" option of every kind sets its lane to `other`, and no other option sets it.

When the user picks Bombadil, round 2 has one row: where it runs. Give it its own job. Recommend a schedule, and say in the `note` of the "PR" option that a pull request can fail on a page it did not change.

## As a gate

These rules hold for the journeys and for each kind the user accepts. State them in the proposal:

- The seed is fixed. The property test runner does not fix it by default: `PBT_SEED` does.
- The run count is fixed. A time limit makes the result depend on the speed of the runner.
- **The repeat rule.** A test whose host does not control the clock and the network blocks a merge only after 20 runs in a row on one commit, on the CI runner, gave the same result. Until then it runs on a schedule and reports. A test that later gives two results on one commit leaves the gate until it is fixed. A retry is not a fix: it hides the difference.
- A test of message or task order runs with a schedule that explores orders. Without one, `tear test` uses the default order only.
- A run that executes no trial fails.
- Each kind has been seen to catch a planted defect.
- A failure that was fixed stays as a pinned test. For TypeScript model, component, and system tests, `tear pin` and `tear export --pins` make one.
