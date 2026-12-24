# Filling the CI Lens template

Copy `template/ci-lens.html` to `docs/ci-lens.html` in the target repo. Replace only the script between `<!-- ci-lens:data:start -->` and `<!-- ci-lens:data:end -->`. The engine below that marker stays as it is. The data block in the template is a complete worked example (a fictional storefront repo); match its level of detail.

## Content rules

- **Today is facts.** Every Today time, count, and claim comes from the facts ledger, and each Today panel says where it comes from: a `meta` with "measured Ns" and a `link` to the workflow lines.
- **Not measured.** If a job has no run history, its `meta` says `not measured`, with the reason. Give no time. Say in `note` what the first measurement needs.
- **Proposed is a plan.** Proposed times are estimates built from Today's measured step times, written `~Ns est.`, and say what they come from.
- **Time and cost.** `meta.compare` holds the numbers that the reader compares: the critical path in seconds and the runner minutes for one PR run, each for Today (measured) and for Proposed (estimated). The page draws them as a strip under the lede, with the change in percent. Lower is better for both. When the runner labels have different prices, do not add raw minutes: give minutes of the cheapest label, with each label weighted by its price. Both values of a row count the same jobs. When the proposal adds a job that is not measured, or adds a step that is not measured to a job that the row counts, the Proposed value is only a floor: set `partial: true`, and the strip writes `≥` and no percent. Use `null` for a value that is not measured at all: the strip then says `not measured`. A row's `note` says what the number counts and what it leaves out, in at most 60 characters: the two cards sit side by side. The split per runner label goes in a panel `note`. `meta.lede` does not repeat these numbers. It says where they come from: the base commit and the measured runs. A panel whose change costs or saves minutes says so in `cmp` or `note`.
- **Settled decisions only.** The page holds what the grill settled. It has no open questions, no finding IDs, no "closes" lists, and nothing that invites a reply (comment buttons, "open for comments"). The reader cannot answer the page, so the page states things.
- **Declined changes stay as today.** A change that the user declined in the grill is not in the Proposed view: the node keeps its Today form, with no `change`. A gap the user kept stays a gap.
- **Plain words.** Short sentences. `lead` is one sentence. `does` fits on one node line.
- **Links.** A panel links to its own source with `link`. Set `src` when the lines are in another file. Without `src`, the link goes to `meta.source`.
- **HTML and plain text.** These fields take HTML (`<code>`, `<b>`, `<a>`, `<br>`): `meta.headline`, `meta.lede`, panel `lead`, `cmp`, `steps` text, `why`, `note`. Everything else is plain text, and the engine escapes it: `compare` rows (`label`, `unit`, `note`); node `name`, `does`, `tag`; column labels; panel `meta`, `title`, `stepsTitle`; step times; `code` lines; walkthrough step `t`. Write `&`, `<`, and `>` as entities in HTML fields.
- **No script end tag in data.** The data sits inside a `<script>` tag. Write `<\/script>` if a string needs that text.

## Shape

```js
const DATA = {
  meta: {
    title, crumb,              // <title>, and "repo · workflow" in the header
    headline, lede,            // HTML; the headline is two short lines split by <br>
    compare: [ { label, unit, today, proposed, note?, partial?, measured? } ],  // the time and cost strip
    today:    { label, sub },  // toggle labels, e.g. { label: 'Today', sub: 'main@abc1234' }
    proposed: { label, sub },
    source, sourceLabel,       // blob URL of the workflow at the base SHA, plus its file name
    select,                    // node id whose panel is open on load, in the Proposed view
  },
  columns: [ { id, w, h, label } ],   // left to right; label is a string or { today, proposed }
  views: { today: View, proposed: View },
  panels: { today: { [nodeId]: Panel }, proposed: { [nodeId]: Panel } },
};
View  = { nodes: Node[], edges: [fromId, toId][], steps: { t, n: nodeId[] }[] }
Node  = { id, col, name, does, kind?, change?, tag? }
Panel = { lead, meta?, link?: [fromLine, toLine], src?: { url, label }, title?,
          cmp?: [today, proposed], stepsTitle?, steps?: [text, time?, 'new' | 'slow'?][],
          code?: string[], why?, note? }
```

- **`compare`** rows take numbers, not text: `{ label: 'Critical path', unit: 's', today: 171, proposed: 102 }` draws `171s → ~102s` and `−40%`. A value is a number, or `null` when it is not measured: a missing key is a data problem. `note` is one short plain line under the numbers. `partial: true` draws `≥102s` with no percent. `measured: true` removes the mark from the Proposed value: set it only after the build.
- **Layout is automatic.** Nodes stack in their column in array order, centred on one line. Put a column's nodes in the order you want them read.
- **`kind`**: `trigger` (pill), `gate` (white card), or `gap` (dashed red with stripes, for something missing today, such as no ruleset). Leave it out for an ordinary job.
- **`change`** is used in the Proposed view only: `new`, `changed`, or `removed`. It sets the colour, the tag, and the panel chip. Removed nodes move to the "Removed in this proposal" lane. A node keeps its `id` across views, so the flip animates it.
- **`tag`** overrides the automatic tag, for example `'Not set'` on a gap. Write it in sentence case, like the automatic tags. A gap with no `tag` shows `Gap`.
- **Edges** go from a node's right side to another node's left side. Edge colours follow their nodes automatically.
- **Steps** are the walkthrough: one sentence each, and `n` lists the nodes it lights up. An edge lights up when both of its ends are in `n`. Use 4 to 6 steps per view, in the order a reader should learn.
- **Panel sections** render in this order, and each one only when its field is set: What changes (`cmp`), What it does / What it would do (`steps`, or `stepsTitle` to rename it), Workflow diff (`code`, where each line starts with `+`, `-`, or a space), Why, and Note. When `why` is missing, `note` is titled "Details".
- **A step time** is plain text, such as `'11s'` or `'~9s'`. Write `'not measured'` for a step with no run history.
- **`src`** sets the footer link of one panel: "View in {label}", with `url` plus `#L{link[0]}-L{link[1]}`. Without `link`, there is no footer link.
- **A removed node's panel** says where its work goes. Use `stepsTitle: 'Where its work goes'`, plus a `cmp`.
- Every node in each view has a panel.

## Data check

The engine checks the data before it draws. It logs each problem to the console, and it shows a red banner that lists them. It still draws what it can. These are problems:

- A node `col` that is not a column `id`. The node is left out.
- An edge that names a node not in its view. The edge is left out.
- A node without a panel.
- A walkthrough step that names an unknown node.
- `meta.select` that is not a Proposed node.
- A view without a `nodes`, `edges`, or `steps` list. The engine uses an empty list.
- A node `id` used twice in one view. The second node is left out.
- A walkthrough step without an `n` list.
- `meta.compare` with no rows. The strip is left out.
- A `compare` row whose `today` or `proposed` is not a number or `null`. The row is left out.

Fix every problem before you hand the page over.

The data check covers `views`, `panels`, and `meta.compare`. A mistake elsewhere in `meta`, or in `columns`, can still stop the script: the page is then blank, and the console has the error.

## Check before you hand it over

Open the file in a browser and check:

- Both views render, and no node text is cut off.
- The time and cost strip shows each row with a value or `not measured`, and its emphasis follows the view.
- The data check banner does not show, and the console has no `[ci-lens]` errors.
- Clicking one node of each kind that is present (job, new, changed, removed, gap, gate, trigger) opens its panel.
- A panel with `src` links to that file, and the others link to `meta.source`.
- `B` flips the views, and the nodes animate to their new places.
- The walkthrough plays. `Esc` stops it, returns to the overview, and closes an open panel.
- The page has no console errors.

With no browser tool, run the data check headless with any Chromium browser (`chromium`, `google-chrome`):

```bash
chromium --headless=new --disable-gpu --user-data-dir="$(mktemp -d)" --virtual-time-budget=3000 --dump-dom "file://$PWD/docs/ci-lens.html" > /tmp/ci-lens.dom
grep -c '<div id="banner" role="alert" hidden' /tmp/ci-lens.dom
grep -o 'class="node k-' /tmp/ci-lens.dom | wc -l
```

The first number is `1` when the data check found no problem. The second number is the count of nodes drawn in the Proposed view, removed nodes included: it must match your data, and `0` means the script stopped.

Then take one screenshot of each view, and read both images. The page opens the Today view when its URL ends in `#today`.

```bash
for view in today proposed; do
  chromium --headless=new --disable-gpu --user-data-dir="$(mktemp -d)" --window-size=1600,950 --virtual-time-budget=4000 --screenshot="/tmp/ci-lens-$view.png" "file://$PWD/docs/ci-lens.html#$view"
done
```

The screenshots cover the first check and the strip. The click, flip, and walkthrough checks need a real browser: tell the user which checks you could not do.

## After the build

When the CI is built, the page shows what was measured. The spec lists this as an outcome, with these fields, because the implementer cannot read this file:

- Proposed panel `meta`: replace `~Ns est.` with `measured Ns`, and name the run.
- Proposed step times: replace each estimate with the measured time.
- `meta.proposed.sub`: the commit that landed the change, for example `main@abc1234`.
- `meta.compare`: each Proposed value is the measured value, and the row has `measured: true`.
- `meta.lede`: says that Proposed is built, and links the measured run.

The checks in "Check before you hand it over" pass again.
