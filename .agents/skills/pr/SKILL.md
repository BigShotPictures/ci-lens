---
name: pr
description: "Use when opening a PR, writing a PR body, or publishing PR evidence."
---

Tell the whole story in the PR body. A reviewer should understand the change, its consequences, and the evidence in one minute without reading code or following links. Use the same template for every PR. Trace impact from behavior, regardless of how many files changed.

Put supporting proof in [GitHub PR artifacts](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/adding-artifacts-to-a-pull-request), including for non-UI changes. For a draft body only, prepare the reports locally and stop before publishing.

## 1. Trace the blast radius

The **blast radius** is every Action whose behavior this PR can change. An **Action** is one thing that a person or a system does with the product. Name it with an `-ing` verb and the repo's domain words: `Auditing a repo's CI`, `Publishing PR evidence`. Each Action is in one **Feature** of one **Area**. Use the repo's domain index or glossary when it has one; otherwise infer the names from user-facing docs and entry points.

1. Diff against the PR's base branch. List every **changed surface**, the things that run or that running code reads: exported symbol, route, schema or migration, env var, config, workflow, dependency version. Summarize docs and tests without counting them as app Actions.
2. Follow the references of each changed surface upward until you reach the place where a person or a system starts it: a page, route, job, webhook, or CLI command. Name the Action that starts there, its Feature, and its Area. Done when every changed surface ends at an Action or reaches none.
3. Choose the **door**. Two-way: a revert restores the old behavior. One-way: a revert does not, because data, a migration, a published contract, or an external system changed.

## 2. Collect evidence

Work in a scratch folder outside the repo (`mktemp -d`). Record the full commit IDs you exercise. Compare the same scenario on the base and head. If there's no meaningful baseline, show the head result against the expected behavior. Label any missing comparison.

**Can someone perceive the difference in the UI?** Decide by behavior, even when only backend code changed. If yes, run the actual app locally or on an authorized preview with safe test data. Capture each distinct change:

- Prefer a short screen recording. Start just before the action, perform it, and hold on the result. Include the transition for interactions, loading, retries, or timing changes.
- Use screenshots when a still proves the whole claim, such as copy, spacing, or a final layout. Match route, data, state, theme, and viewport across revisions. Include desktop and mobile when the change affects both.
- Inspect the captures. If blocked, state why and how to reproduce the missing check. A diagram, mockup, or passing test cannot stand in for seeing the UI.

**What else needs proof?** Exercise non-UI behavior directly, including on mixed PRs. Keep the command or input and the decisive output.

For each changed behavior within an Action, record what you exercised and the outcome separately. **Passed** means the observed result matched the expectation. **Failed** means it contradicted it. **Unverified** means the check was skipped, blocked, or inconclusive. A passing happy path says nothing about an unchecked failure path.

### Choose the artifact by reviewer question

Use the fewest reports that answer the questions. Lead each with the observed result, then show how to reproduce it and what remains unchecked.

| Question | Report |
| --- | --- |
| How does the interaction work? | Markdown demo with the recording under the relevant step. Label before and after clips when comparing behavior. |
| What looks different? | Visual comparison: labeled, matched screenshots side by side in Markdown. Use self-contained HTML with a slider or viewport switcher when alignment or multiple sizes matter. |
| Did the behavior change as intended? | Markdown verification table: case, before, after. Use actual test results, API responses, job outcomes, or CLI output, including relevant failures. |
| Did performance improve? | Compare measurements with units and the same workload. Use HTML for an interactive breakdown when a table hides the difference. |
| What changed structurally, or with no app Actions? | Trace a concrete input through the changed boundaries, show a config or docs example in use, or report a validation check. Distinguish inspection from execution. |

Keep HTML assets inline so the report works without a running app. Review every file for secrets, private data, and unrelated screen content before upload.

## 3. Write the body

Write `<scratch>/body.md` in the repo's domain language (`GLOSSARY.md` when it exists). Use report names until you have verified artifact URLs.

```markdown
### Problem

<the problem the whole PR solves, in one or two sentences>

### Solution

<what will be different after merge, in one or two sentences>

**Decision:** <what we chose and why the alternative fell short>

**Tradeoff:** <what that choice costs and who bears it>

## Summary

<who sees what change, under which conditions, before and after>

## Impact

![<one line: which Actions change>](<canonical impact image URL>)

**Risk:** <what could go wrong, who would be affected, and how to tell>

**Door:** <one-way or two-way>. <one sentence: how to roll back, or what a revert cannot undo>

## Evidence

- **Failed:** <expected result versus what actually happened>. [<report>](<artifact URL>)
- <observed result, including the relevant condition or comparison>. [<report>](<artifact URL>)

**Unverified:** <what remains unknown, why, and how to check it>

> Can't see the artifacts? Click your GitHub profile picture → **Feature preview** → **Pull Request Artifacts** → **Enable**.
```

### Opening

State the problem as the person who has it feels it, then what is true after the merge. Write both at the level of the whole PR: every changed surface from step 1 fits under the opening. A ticket gives this level. Without a ticket, find the one **theme** that all the changes share. A batch (a refresh, a sweep, an upgrade) has the batch as its theme: say why the batch is necessary now, and put each part in the Summary. The file inventory belongs to the diff.

Include **Decision** and **Tradeoff** when a real choice affects the outcome. Explain the constraint that ruled out the alternative and the consequence we accept. Ground the rationale in the ticket, discussion, or evidence. Omit the pair rather than invent a debate.

### Summary

Explain how the change works in domain language. Name the affected roles, triggers, and outcomes, including exceptions that change the result. Use a before/after table for several cases, a short sequence for a process, or a tree for structure. A visual should clarify the story, not repeat the Impact map.

See [Summary examples and a complete PR body](references/summary-examples.md) for how to show a change without requiring the reviewer to read the implementation.

### Impact

Assess **Risk** even when every check passed. Describe the most consequential plausible failure and its observable symptom. Distinguish that potential failure from an accepted tradeoff or a known failed check. If you found no material risk, say why the impact is bounded.

With zero app Actions, replace the image with one line explaining what is affected instead and skip rendering. Keep the risk, rollback, and evidence.

Otherwise draw one static dark PR Lens map. `<skill>` is this skill's folder.

1. Write `<scratch>/graph.json` using [`references/example.graph.json`](references/example.graph.json) and the [graph format](references/graph-document.md). Use the PR body's language.
   - Three lanes: `Area` → `Feature` → `Action`. Areas, Features, and the edges between them are `unchanged`. Keep code off the map.
   - Give each Action and its incoming edge the delta a person sees: `added`, `modified`, or `removed`. The subtitle says what changes. `files` names the changed file nearest the Action's start. Give the headline Action's edge `hero` emphasis. Leave `animated` off every edge.
   - Aim for 12 nodes. Group Actions of one Feature that change alike (`14 Review pages`). Keep labels and subtitles to about 20 characters each to avoid clipping.
2. Run `node <skill>/scripts/pr-lens.mjs render <scratch>/graph.json`. Fix validation errors and check `still-dark.svg`.

### Evidence

Lead with what happened, then link the proof. Specify the environment or test boundary when it limits the claim. For recordings, include the duration if known. Group related findings under one link when they share a report.

List failures on the PR branch first. A failure reproduced on the base and fixed on the branch is a before/after result, not a current failure. Name missing checks under **Unverified**, even if other checks for the same Action passed. Omit **Failed** or **Unverified** only when there are none of that kind.

Read the body once with links and images hidden. Can the reviewer tell what changes for whom, why, what could break, and what actually worked or didn't? Fill any gaps in the body.

## 4. Publish and verify

1. Check `gh pr-artifact --help`. If missing, install the [official extension](https://github.com/github/gh-pr-artifact) with `gh extension install github/gh-pr-artifact` when authorized. Keep the reviewer note under **Evidence** in every PR until artifacts are generally available.
2. For a new PR, use `gh pr create --title "…" --base <branch> --body "<problem and solution>"` to get a PR URL. For an existing PR, use its URL and preserve unrelated body content. Set `pr` to that URL and `head` to the full commit ID tested. Compare `gh pr view "$pr" --json headRefOid --jq .headRefOid` with `$head`. If it moved, refresh the evidence first.
3. Check `gh pr-artifact list "$pr" --commit all`. Reuse your report's name and format to update it. From the scratch folder, run only the applicable commands:

   ```sh
   gh pr-artifact publish "$pr" --commit "$head" --name Demo --body-file demo.md --attach demo.mp4
   gh pr-artifact publish "$pr" --commit "$head" --name Comparison --body-file comparison.md --attach before.png --attach after.png
   gh pr-artifact publish "$pr" --commit "$head" --name "Visual diff" comparison.html
   gh pr-artifact publish "$pr" --commit "$head" --name Verification --body-file verification.md
   ```

   For Markdown, put `![](./demo.mp4)` in its own paragraph for playback or use `![Before](./before.png)` for images. Pass `--attach` once per file. HTML takes no attachments. When the PR has an impact map, put its image in one Markdown report and pass `--attach still-dark.svg` with that report. If artifact attachments are not allowed, keep the map out of the body and use the one-line impact description instead.
4. For each returned number, get `gh pr-artifact view "$pr" <number> --json url,commitOid`. Verify the commit and open the report to check the content, media, and controls. A failed attachment can leave a partial report. Fix and republish under the same name. If blocked, report the gap and keep the local files; never claim an upload succeeded.
5. Link each verified URL under **Evidence** in `body.md`. When the impact map upload succeeded, copy its canonical `https://github.com/user-attachments/assets/…` URL from the verified artifact into the impact image; never use a local, relative, redirected, or signed URL. From the scratch folder, run `gh pr edit "$pr" --body-file body.md`. Check the final PR body, links, and **Artifacts** tab against the current head.
