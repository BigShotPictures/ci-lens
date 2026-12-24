# The decisions board

The grill runs on a page in the user's browser, not in the chat. It runs in rounds. The page shows every decision of one round at once. Each decision opens on your recommended answer, with the fact behind it. The user changes only what they disagree with, then sends. The user can always decline a change: every decision has an option that keeps today's setup, and every settled item that changes something has a "Don't change" button.

Three files do the work:

- `scripts/board.py` checks the data, serves the page on `127.0.0.1`, and waits for the answers. It needs `python3` only.
- `template/ci-board.html` is the page. Do not edit it and do not copy it.
- `template/ci-board.example.json` and `template/ci-board.example-2.json` are a complete worked example (a fictional storefront repo): round 1, then round 2 for its answers. Match their level of detail.

## Run a round

Keep the data outside the repo: `d=$(mktemp -d)`. Write `$d/board.json`, then run:

```bash
python3 <skill folder>/scripts/board.py "$d/board.json" --check   # prints the data problems, exit 1 when there are any
python3 <skill folder>/scripts/board.py "$d/board.json"           # opens the browser, waits for Send
```

The second command prints `Board: http://127.0.0.1:4517/` on stderr and opens that page. It blocks until the user sends: that can take many minutes. Run it with no time limit, or in the background. When the user sends, it writes `$d/answers-<round>.json`, prints the same JSON on stdout, and exits 0. `--port <n>` changes the port. `--no-open` does not open a browser.

Fix every problem that `--check` prints before you open the page. The user never sees a broken board.

## Rounds

One run of `board.py` is one round. A round asks only the decisions that are ready. A decision is ready when the user has answered every decision that it hangs on.

- **A pick never changes what another decision on the same board means.** When a pick in one decision changes the options, the counts, or the recommended answer of a second decision, the second one hangs on the first: ask it in a later round. The one exception is the parts of one signal row.
- **Round 1 is short.** It holds only the decisions that open the others. [`design-tree.md`](design-tree.md) names them: the branch model, the PR scope, the stack (a tool that several signal classes share), the browser test tool, and where each test kind runs. No decision in round 1 hangs on another one. Every other decision waits in `opens`. `pipeline` still shows the whole proposal, with each waiting decision on your recommended answer.
- **Round 2 holds the rest**, written for the answers of round 1: the tool names, the finding counts, the options, and the recommended answers. Each of these decisions has `round: 2` and names the decisions that it is written for in `needs`. A decision that hangs on a round 2 answer waits for round 3.
- When the user changes a decision of an earlier round, the page dims each decision that needs it and marks it "asked again next round". The page leaves those picks out of the estimate and out of `changed`, and lists the decisions in `waiting`. Write each one again for the new answer in the next round, with `round` set to that round.
- `opens` says what comes next. Write one entry for each group of decisions that wait, not one for each decision: the `title` names the group ("Merge rules and bypass actors"), and `hangs` names what it waits for ("the branch model"). Give an entry a `when` if the group exists only for some answers: E2E sharding exists only when E2E blocks pull requests.
- After a send, write the next `board.json`: add 1 to `meta.round`, set `picked` on every part to the answer you got (leave `picked` out when the answer is `null`), add the decisions that the answers opened with `round` set to the new round, and update `opens` and `settled`. A decision that you show again for a new parent answer gets its new `rec` and no `picked`: an old pick would hide the new recommendation. Keep `pipeline` as the state with every part on its `rec`: the page applies the effects of the kept picks again, so a pick that you also write into `pipeline` counts twice. Change `pipeline` only for a new node or a new estimate. Then run `board.py` again with `--no-open` on the same port. The open tab waits and shows the new round by itself.
- The page shows an `opens` entry when it has no `when`, when a picked option is one that its `when` names, or, for a `when` with no `option`, when the part is off its recommended answer. While no entry is shown and no decision waits, the button says "Write the report". That send is the user's confirmation, and the grill is done: the answers have `final: true`.
- Before that last send, the page asks what to do with the report: leave it ignored, keep it local, or open a pull request. It also asks whether to open the report in the browser. The answers have the choice in `delivery`. `SKILL.md` (phase 4) says what each choice means. After the send, the page tells the user to close the tab and to check with the agent: say in the chat when the report is ready.
- With `final: false`, the tab waits for a next round. Always send one, even when the answers opened nothing: a board with an empty `opens` list, for the confirmation.
- When the user keeps a settled item as today, or takes back an earlier keep, the page lists it under "Next round": that send has `final: false`. Write the next round for it: set `kept: true` on that entry in `settled`, show again each decision that it changes, with `round` set to the new round and the reason in its `fact`, and leave out the decisions that no longer apply.
- When an answer makes your estimate or your recommendation for another decision wrong, show that decision again in the next round with `round` set to the new round, and say why in its `fact`.

## Data

`board.json` is one JSON object. Every string is plain text: the page shows HTML as text.

```
{
  meta: {
    repo, base,                 // 'acme/storefront', 'main@3f9a1c2'
    round,                      // 1, 2, …
    runsPerMonth,               // measured PR runs per month, from the ledger
    unit,                       // the runner minute that the page counts and that `rate` prices, for example '2 vCPU Linux minute'
    rate,                       // the list price of one unit in US$, from the price page of today's provider. null when not read
    today: { seconds, minutes, cost },  // measured: critical path, runner minutes for one PR run, cost per month. cost is null when rate is null
    exposure?                   // one sentence, only when a pull request for the report is public: the repo is public, or GitHub Pages serves `docs/`. The page shows it next to that choice
  },
  sections: [ { id, title, intro? } ],  // in page order
  decisions: [ {
    id, section,
    title,                      // a `cards` decision asks a question. Every other decision is a name: 'Merge method on dev'
    short,                      // a shorter name for the list of the user's changes, for example 'Merge on dev'
    fact,                       // one ledger fact behind the recommendation, with its source
    view,                       // 'cards' | 'row' | 'checks' | 'signal'
    learn?: { label, url },
    optional?,                  // true: no answer is a valid answer
    verdict?, catches?,         // signal rows: today's audit verdict ('strong' | 'weak' | 'missing'), and the defect the signal catches
    fold?,                      // true: the row sits under "N more rows" until the user opens them
    round?,                     // the round that first asked it. Leave it out in round 1
    needs?,                     // the ids of the decisions that this one is written for. Each one was asked in an earlier round
    nodes?,                     // the ids of the pipeline nodes that this decision is about: ['static']. A click on a node lists its decisions
    parts: [ {
      id,                       // 'pick', or 'tool' | 'runs' | 'starts' on a signal row
      multi?,                   // true: the user can pick several options
      rec,                      // the recommended option id. null: no safe default. With multi: a list with at least one id, or null
      today,                    // the option id that keeps today's setup: the user's way to say "don't change that". With multi: a list. Required, except on a signal row's `tool` and `starts`
      picked?,                  // the answer kept from an earlier round
      options: [ {
        id, label,              // label: the name alone, a few words
        desc,                   // one plain sentence: what happens when the user picks this option
        meta?,                  // one short line of numbers, for example a rate and an estimate
        link?: { label, url },
        note?,                  // what this option costs or opens. Shown when the user picks it against the recommendation
        alone?,                 // multi parts only. true: this option cannot go with another one, for example "no one"
        effect?: {
          nodes?: { <node id>: { lane?, does?, change?, seconds?, perMinute? } },
          add?: { <node id>: <seconds> },   // the seconds that this pick adds to a job. A negative number takes them away
          rate?,                // this option changes the price of a runner minute
          unmeasured?,          // true: the time estimate comes from today's runners and is not measured for this pick. The page keeps the number and drops the "faster" claim
          edges?                // [ [from, to], … ]: the whole edge list while this option is picked. Use it when the pick changes the shape of the flow
        }
      } ]
    } ]
  } ],
  opens: [ { title, hangs, when?: { decision, part, option? } } ],   // what waits for the next round. option: one id or a list. Left out: any answer that is not rec
  settled: [ { id, title, fact, today?, kept? } ],   // decided by a ci-design.md rule or a ledger fact. Not asked. today: what stays when the user keeps today's setup, for an entry that changes it. kept: true when the user kept it in an earlier round
  pipeline: {
    columns: [ { id, label } ],         // left to right
    nodes: [ {
      id, col, name, does,
      kind?,                    // 'trigger' | 'gate'. Leave it out for a job or a host setting
      change?,                  // 'new' | 'changed', against today
      lane?,                    // 'pr' (the default) | 'other' | 'off'
      seconds?,                 // jobs only. null: not measured. Leave it out on a node that is not a job
      perMinute?                // how many units of `meta.unit` one minute of this job costs. 1 when left out. 4 on a runner at four times the price
    } ],
    edges: [ [from, to] ]
  }
}
```

### Views

| View | Use it for | Parts |
|---|---|---|
| `cards` | A big choice whose options each need a sentence: what starts a deploy, the branch model, the runner provider | one, `pick` |
| `row` | A small choice: the merge method, a test tier, the coverage floor, the time target | one, `pick` |
| `checks` | A list where the user picks several: the bypass actors | one, `pick`, with `multi` |
| `signal` | One row per signal class from the audit | `tool`, `runs`, `starts`, in that order. Leave out a part that has no open decision |

On a signal row, `tool` is the tool choice, `runs` is where it runs or blocks (every pull request, the default branch, a schedule), and `starts` is a lasting choice of what the check holds the code to: a score target, or which of two checks runs. Most rows have no `starts` part. It never offers a gradual start: `ci-design.md` (Everything lands complete) settles that. The `starts` options are written for the recommended tool. When the user picks another tool, the page marks `starts` as "asked again next round": show that row again in the next round, for the new tool. When the stack answer of round 1 gives the tool of a signal class, the row has no `tool` part: its `fact` names the tool, and the row needs the stack decision. Put the signal rows of one section next to each other: the page draws them as one table. A signal class gets a row only when it has an open decision. A class that a rule settles, or that does not apply, goes in `settled`.

Every signal row has a `runs` part, and its `today` keeps the whole row as it is today. On a missing signal, that is a "skip" option: the signal is not added. On a weak signal, it is an "as today" option: the check stays exactly as it runs now. A `runs` option that adds blocking, moves the check, or comes with a new tool or a new `starts` choice is never `today`, even when it runs in the same place as today. When the option for today's place changes nothing on the row (a strong row, or a weak row whose fix is another decision, such as the stack), it is `today`, and no extra option is needed. While the user picks the `runs` today option, the page greys out `tool` and `starts` as "kept as today", applies the effect of their `today` option when they have one, and sends `null` for them. Give that option the effect that returns the row's nodes to today: `lane: 'off'` for a job that only this signal adds.

Every `tool` option of a signal row is a tool that each `runs` option of that row can run. A host setting (GitHub secret scanning, Dependabot alerts) or a service that does not run on the row's schedules is not a `tool` option: give it its own `row` decision, or put it in `settled`.

### The pipeline

`pipeline` is the proposed pipeline with every decision on its recommended answer. An option's `effect` says what changes when the user picks it: `nodes` gives new values for fields of a node, and `rate` gives a new price. The recommended option needs an `effect` too when another option of the same part has one. The page applies the effects of the picked options, in the order of `decisions`, and draws the result. When two picked options set the same field of one node, the later decision wins: keep each field of a node under one decision. The one exception is a job that several decisions can add, such as one nightly job for several tests: each option that adds it sets the same lane, and no option sets another value. An effect cannot add a node. For a job that only one option adds, put the node in `pipeline` with lane `off`, and let that option set its lane. When that node sits between others (a plan job between the trigger and the jobs it picks), give the option `edges`: the full edge list of the flow with that pick, so that the page does not draw the old direct edges next to the new ones. The page uses the same edges for the drawing and for the critical path.

Several decisions can change the time of one job: each test kind that runs in a shared test job, each check in a shared static job. Those options use `add`, not `seconds`: the page sums the `add` values of the picked options on top of the job's `seconds`. Give `add` the measured time of the step that the pick moves, from the ledger: `-18` on the option that takes an 18 second suite out of the job, `18` on the option that puts it in. Every option that moves work into or out of a PR job changes the numbers. When the time of that work is not measured, the option's `note` says so.

- A job with lane `other` runs, but not on every pull request: on a schedule, after a merge, or only on pull requests into one branch. Its `does` says when. The page draws it in the "Not on every PR" band, and leaves it out of the three numbers. A node with lane `off` is not drawn. Lanes are for jobs. A node that is not a job (a ruleset, a deploy, an environment) stays in the main flow, in its column, with its edges: the user must see the order from the gate to the deploy.
- **Critical path**: the longest chain of edges through the nodes in the `pr` lane, as the sum of their `seconds`.
- **Runner minutes for one PR run**: for each job in the `pr` lane, its `seconds` as whole minutes, rounded up as the bill does, times its `perMinute`. The sum is in `meta.unit`. When the runner sizes have different prices, `perMinute` holds the weight: one minute on a runner that costs 4 units counts as 4.
- **Cost per month**: runner minutes × `runsPerMonth` × `rate`. It is the list price of the minutes for 30 days. It has no plan fee, no credit, and no included minutes: say so in the `fact` of the runner decision when the provider has them.
- A `pr` job with `seconds: null` is not measured. The page then writes `≥` before the number, and names the job. When the user's picks add such a job to the `pr` lane, the page drops the "faster" claim and says how many jobs the picks added with no timing.

## Write little

The user reads the board in a few minutes. The board shows the `title`, the `fact`, and the option labels of each decision. It shows `desc`, `meta`, and `link` only when the user points at an option or opens a row. Each word must earn its place: the report and the spec hold the detail.

- **Name it, do not ask it.** "Root script tests", not "Where do the root script tests run?". Only a `cards` decision is a question.
- **A label is the name alone.** "Gitleaks", not "Gitleaks CLI 8.30.1": the version goes in the spec. Where a check runs: "PR", "main", "nightly", "local". What it holds to: "current scores", "upgrade + check".
- **A fact is one number or one state, then one source.** "28 of the last 30 merges are squash · gh pr list". No ledger row ids such as W5 or TC13: the user does not have the ledger.
- **A `desc` says what happens.** Do not repeat the label. "Blocks the merge when a script test fails", not "Every pull request runs the root script tests".
- **Four options in a `row` or a `signal` part.** The recommended one, the one that keeps today's setup, and the two strongest others. A decision that needs more is a `cards` decision.

`--check` enforces these lengths, in characters:

| Text | Most |
|---|---|
| section `title` / `intro` | 28 / 100 |
| decision `title`: `cards` / `row`, `checks` / `signal` | 48 / 36 / 24 |
| decision `short` / `fact` / `catches` | 22 / 80 / 140 |
| option `label`: `cards` / other views | 26 / 20 |
| option `desc` / `meta` / `note` | 120 / 44 / 120 |
| the `label` of a link | 24 |
| `opens`: `title` / `hangs` | 48 / 64 |
| `settled`: `title` / `fact` / `today` | 48 / 110 / 80 |
| node `name` / `does`, column `label` | 16 / 36, 16 |
| options in one part: `cards` / `checks` / `row`, `signal` | 8 / 6 / 4 |

## Content rules

- **Every decision opens answered.** `rec` is your recommended answer. Use `rec: null` only when a wrong default does harm and no ledger fact picks one, such as the bypass actors. The page marks that decision "needs you" and holds Send until the user answers it.
- **Every decision can keep today.** Each part names in `today` the option that changes nothing. When today's setup is one of the established options, that option is `today`. Otherwise add one that changes nothing, in plain words: "skip", "none", "as today", "keep 2-core". Its `desc` says what stays: "Adds no secret scan: a leaked key reaches main unnoticed." On a `multi` part, add an `alone` option such as "as today" when no set of the other options matches today. The page marks it "Today". It is not the recommendation for a weak or missing signal (Live / external tests aside), but it is always there.
- **One decision per part.** When options differ in more than one way, split them into parts or into separate decisions.
- **Every option explains itself.** `desc` says what the option means in this repo, in words that a reader with no CI background understands. No tool name without what the tool does.
- **Links go to official pages.** A link goes to a page that you opened: the tool's own docs (the Source in the research output), GitHub's docs, or the provider's price page. No link when there is none. Never link to a search. When every option of a part would carry the same link, give the decision one `learn` link and no option link.
- **Options differ in their words.** Two options of one part never share a `desc`. Numbers that the user compares across options use one basis: on the runner cards, `meta` is the listed rate and the compute cost per month, and a plan fee or a credit goes in `desc`.
- **A text stays true for every pick.** The user can change any part, so a `desc`, a `note`, a `catches` line, and a node's `does` must be true whatever is picked in the other parts of the row and in the other decisions of the board. A `tool` text says what the tool finds. A `runs` text says when it runs and whether it blocks. A `starts` text says what the check holds the code to. A `catches` line names only what every `tool` option of the row can find. None of them names a tool that is the pick of another part. The answers of the decisions in `needs` are the exception: the decision is written for them, so its texts name them.
- **Facts cite the ledger.** `fact` gives the number or the state, and where it comes from: a file and line, a command, a run ID.
- **Cost is information, not a question.** Never ask for a cost budget. The page works out the cost of the picks. On the runner decision, each option's `meta` gives the provider's listed rate and your estimate per month. A rate comes from the provider's price page, with the page as the option's `link`. Give no rate for a page that you did not read.
- **The time target is optional.** Its recommended answer is "as fast as possible". A target is a goal that the report checks, not a limit that the proposal can promise.
- **Fold what is strong.** A `signal` or `row` decision gets `fold: true` when its recommended answer is today's setup, the audit did not mark it weak or missing, and today's setup works. Never fold a `cards` or `checks` decision. Never fold a decision whose fact says that something fails, is missing, or is paused today: the user must see it. Never fold a decision in round 1: that round is short, and each of its decisions opens others.
- **Settled is not asked.** A decision that a `ci-design.md` rule or a ledger fact settles goes in `settled`, with the rule or the fact. When the entry changes today's setup, `today` says in one plain line what stays if the user keeps it: "4 of 11 uses: lines keep their tag". The page shows a "Don't change" button only for an entry with `today`, so give it to every entry that changes something. An entry that only states today's setup ("No merge queue": the plan cannot have one) has no `today`.
- **Names match the proposal.** Node names and gate names are the ones that `docs/ci-lens.html` and the spec will use.
- **Every job leads back to its decisions.** Give `nodes` to each decision that shapes a job, a gate, or a host setting: a lint tool names the job that runs lint. The user clicks a node to see the picks behind it, so a node with no decision must be one that only `ci-design.md` rules shape. A decision about the whole pipeline (the runner provider, the PR scope) gets no `nodes`: the page shows a change to it once, above the diagram, and does not mark every job.

## Answers

```
{
  round: 1,
  answers: { <decision id>: { <part id>: <option id> } },   // a list with multi. null for an optional part with no answer, and for a signal row's `tool` and `starts` while its `runs` is on its `today`
  kept: [ <settled id>, … ],                                // the settled entries that the user keeps as today, from earlier rounds too
  changed: [ <decision id>, … ],                            // the answer differs from rec now. Not "changed since the last round": compare with the last answers file for that
  waiting: [ <decision id>, … ],                            // dimmed when the user sent: a decision in its needs changed, or its tool changed. Ask it again
  final: false,                                             // true: the button said "Write the report". The grill is done
  delivery: { mode, open },                                 // only with final. mode: 'ignored' | 'local' | 'pr'. open: true when the user wants the report opened in the browser
  estimate: { seconds, minutes, cost, partial }             // what the page showed when the user sent. partial: a pr job is not measured
}
```

Every decision on the board is in `answers`, the unchanged ones too. `changed`, `kept`, and each `note` you wrote tell you what to look at first. An answer on a part's `today` option, and every entry in `kept`, is a change the user declined: leave it out of the proposal.

## What `--check` reports

- A missing or empty required field: `meta.repo`, `meta.base`, `meta.round`, `meta.runsPerMonth`, `meta.unit`, `meta.today.seconds`, `meta.today.minutes`, a section's `id` and `title`, a decision's `id`, `section`, `title`, `short`, `fact`, `view`, and `parts`, a part's `id`, `options`, and `today` (not on a signal row's `tool` or `starts`), an option's `id`, `label`, and `desc`, a node's `id`, `col`, `name`, and `does`, a settled entry's `id`, `title`, and `fact`, and its `today` when it has `kept: true`.
- A signal row with no `runs` part.
- A duplicate id: sections, decisions, parts in one decision, options in one part, columns, nodes, settled entries.
- An unknown name: a decision's `section`, a `view`, a part's `rec`, `today`, or `picked` that is not one of its options, a node's `col`, `kind`, `change`, or `lane`, an edge end, a node in an `effect` or in a decision's `nodes`, a `when` that names no decision, part, or option, a `needs` that names no decision.
- A decision that needs a decision of its own round or of a later round. Ask it one round later.
- A wrong shape: a part with `multi` whose `rec`, `today`, or `picked` is not a list, or whose `rec` or `today` is an empty list (give an option such as "no one" for the empty choice), a `signal` part id other than `tool`, `runs`, `starts`, a `cards`, `row`, or `checks` decision with a part other than `pick`, a `seconds`, `perMinute`, or `rate` that is not a number or `null`, an `add` value that is not a number, a node with `minutes` (the page counts minutes from `seconds` and `perMinute`), a `url` that does not start with `https://` or `http://`, a settled `kept` that is not `true` or `false`.
- A text that is too long for its place, or a part with too many options: the table in "Write little" has the limits. Say the rest in `desc`, or leave it for the report.
- A part with no `rec` key. Write `rec: null` when you mean no safe default.

## No board

Grill in the chat, with [`grilling.md`](grilling.md), when `python3` is not on `PATH`, or when the user cannot open a browser on the machine that runs the agent (a remote session). The decisions, the options, and the content rules above stay the same.
