# Filling the CI Lens template

Copy `template/ci-lens.html` to `docs/ci-lens.html` in the target repo. Replace only the script between `<!-- ci-lens:data:start -->` and `<!-- ci-lens:data:end -->`. The engine below that marker stays as it is. The data block in the template is a complete worked example (a fictional storefront repo); match its level of detail.

## Content rules

- **Today is facts.** Every Today time, count, and claim comes from the facts ledger, and each Today panel says where it comes from: a `meta` with "measured Ns" and a `link` to the workflow lines.
- **Not measured.** If a job has no run history, its `meta` says `not measured`, with the reason. Give no time. Say in `note` what the first measurement needs.
- **Proposed is a plan.** Proposed times are estimates built from Today's measured step times, written `~Ns est.`, and say what they come from.
- **Settled decisions only.** The page holds what the grill settled. It has no open questions, no finding IDs, no "closes" lists, and nothing that invites a reply (comment buttons, "open for comments"). The reader cannot answer the page, so the page states things.
- **Plain words.** Short sentences. `lead` is one sentence. `does` fits on one node line.
- **Links.** A panel links to its own source with `link`. Set `src` when the lines are in another file. Without `src`, the link goes to `meta.source`.
- **HTML and plain text.** These fields take HTML (`<code>`, `<b>`, `<a>`, `<br>`): `meta.headline`, `meta.lede`, panel `lead`, `meta`, `cmp`, `steps` text, `why`, `note`. Everything else is plain text, and the engine escapes it: node `name`, `does`, `tag`; column labels; panel `title`; `code` lines; walkthrough step `t`. Write `&`, `<`, and `>` as entities in HTML fields.
- **No script end tag in data.** The data sits inside a `<script>` tag. Write `<\/script>` if a string needs that text.

## Shape

```js
const DATA = {
  meta: {
    title, crumb,              // <title>, and "repo · workflow" in the header
    headline, lede,            // HTML; the headline is two short lines split by <br>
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

- **Layout is automatic.** Nodes stack in their column in array order, centred on one line. Put a column's nodes in the order you want them read.
- **`kind`**: `trigger` (dark pill), `gate` (dark card), or `gap` (dashed red, for something missing today, such as no ruleset). Leave it out for an ordinary job.
- **`change`** is used in the Proposed view only: `new`, `changed`, or `removed`. It sets the colour, the tag, and the panel chip. Removed nodes move to the "Removed in this proposal" lane. A node keeps its `id` across views, so the flip animates it.
- **`tag`** overrides the automatic tag, for example `'NOT SET'` on a gap.
- **Edges** go from a node's right side to another node's left side. Edge colours follow their nodes automatically.
- **Steps** are the walkthrough: one sentence each, and `n` lists the nodes it lights up. An edge lights up when both of its ends are in `n`. Use 4 to 6 steps per view, in the order a reader should learn.
- **Panel sections** render in this order, and each one only when its field is set: What changes (`cmp`), What it does / What it would do (`steps`, or `stepsTitle` to rename it), Workflow diff (`code`, where each line starts with `+`, `-`, or a space), Why, and Note. When `why` is missing, `note` is titled "Details".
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

Fix every problem before you hand the page over.

## Check before you hand it over

Open the file in a browser and check:

- Both views render, and no node text is cut off.
- The data check banner does not show, and the console has no `[ci-lens]` errors.
- Clicking one node of each kind that is present (job, new, changed, removed, gap, gate, trigger) opens its panel.
- A panel with `src` links to that file, and the others link to `meta.source`.
- `B` flips the views, and the nodes animate to their new places.
- The walkthrough plays. `Esc` stops it, returns to the overview, and closes an open panel.
- The page has no console errors.
