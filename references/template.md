# Filling the CI Lens template

Copy `template/ci-lens.html` to `docs/ci-lens.html` in the target repo. Replace only the script between `<!-- ci-lens:data:start -->` and `<!-- ci-lens:data:end -->`. The engine below that marker stays as it is. The data block in the template is a complete worked example (EarShot); match its level of detail.

## Content rules

- **Today is facts.** Every Today time, count, and claim comes from the facts ledger, and each Today panel says where it comes from: a `meta` with "measured Ns" and a `link` to the workflow lines.
- **Proposed is a plan.** Proposed times are estimates built from Today's measured step times, written `~Ns est.` Once the new CI has run, replace them with measured times.
- **Settled decisions only.** The page holds what the grill settled. It has no open questions, no finding IDs, no "closes" lists, and nothing that invites a reply (comment buttons, "open for comments"). The reader cannot answer the page, so the page states things.
- **Plain words.** Short sentences. `lead` is one sentence. `does` fits on one node line.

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
Panel = { lead, meta?, link?: [fromLine, toLine], title?, cmp?: [today, proposed],
          stepsTitle?, steps?: [text, time?, 'new' | 'slow'?][], code?: string[], why?, note? }
```

- **Layout is automatic.** Nodes stack in their column in array order, centred on one line. Put a column's nodes in the order you want them read.
- **`kind`**: `trigger` (dark pill), `gate` (dark card), or `gap` (dashed red, for something missing today, such as no ruleset). Leave it out for an ordinary job.
- **`change`** is used in the Proposed view only: `new`, `changed`, or `removed`. It sets the colour, the tag, and the panel chip. Removed nodes move to the "Removed in this proposal" lane. A node keeps its `id` across views, so the flip animates it.
- **`tag`** overrides the automatic tag, for example `'NOT SET'` on a gap.
- **Edges** go from a node's right side to another node's left side. Edge colours follow their nodes automatically.
- **Steps** are the walkthrough: one sentence each, and `n` lists the nodes it lights up. An edge lights up when both of its ends are in `n`. Use 4 to 6 steps per view, in the order a reader should learn.
- **Panel sections** render in this order, and each one only when its field is set: What changes (`cmp`), What it does / What it would do (`steps`, or `stepsTitle` to rename it), Workflow diff (`code`, where each line starts with `+`, `-`, or a space), Why, and Note. When `why` is missing, `note` is titled "Details".
- **A removed node's panel** says where its work goes. Use `stepsTitle: 'Where its work goes'`, plus a `cmp`.
- Every node in each view has a panel.

## Check before you hand it over

Open the file in a browser and check:

- Both views render, and no node text is cut off.
- Clicking one node of each kind that is present (job, new, changed, removed, gap, gate, trigger) opens its panel.
- `B` flips the views, and the nodes animate to their new places.
- The walkthrough plays, and `Esc` returns to the overview.
- The page has no console errors.
