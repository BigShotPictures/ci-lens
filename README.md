<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="CI Lens: a pipeline with an optional gate today and a required gate in the proposal.">
</p>

**CI Lens** is an agent skill that finds gaps in your GitHub Actions checks. You decide what should block a merge. It writes a plan **without changing your CI**.

## Quick start

Sign in to the GitHub CLI (`gh`), then install the skill:

```bash
npx skills add BigShotPictures/ci-lens
```

In the repo you want to audit, run **`/ci-lens`** in Claude Code or **`$ci-lens`** in Codex.

## What you get

- **`docs/ci-lens.html`** — an interactive report comparing today’s pipeline with your proposal.
- **`docs/ci-lens-spec.md`** — what each check must catch and how to prove it works.

<p align="center">
  <img src="./assets/readme/proposal-flip.gif" width="100%" alt="Storefront example: a failing gate allows merges today. The proposed ruleset blocks them.">
</p>

In this example, running tests and builds in parallel cuts the timed part of the wait from **171s to 102s** and takes **at least 11 runner minutes instead of 9** per PR. The new Tear tests aren't timed yet, so the report shows minimums and claims no overall speedup.

Open the [example report](template/ci-lens.html) locally. Press `B` to switch views or `W` for a walkthrough.

## How it works

<p align="center">
  <img src="./assets/readme/phases.svg" width="100%" alt="The agent reads workflows and run logs, audits checks, asks for your decisions and writes both files for review.">
</p>

- **Review** the agent’s recommendations on a local board. Without `python3` or a browser, answer in chat.
- **Pick** what tests your browser UI: [Tear](https://github.com/anomalyco/tear) (recommended, replaces Playwright, Cypress or Selenium), [Bombadil](https://github.com/antithesishq/bombadil) or the suite you have. With Tear, the plan also covers its other tests, such as component, model and property tests.
- **Compare** how your choices affect the pipeline, wait time and estimated monthly cost.
- **Save** both files locally (default), ignore them in Git or open a PR. You can also open the report in your browser.

<details>
<summary>Try the decisions board without an agent</summary>

From a checkout of this repo, run both sample rounds:

```bash
demo=$(mktemp -d)
cp template/ci-board.example*.json "$demo/"
python3 scripts/board.py "$demo/ci-board.example.json"
python3 scripts/board.py "$demo/ci-board.example-2.json" --no-open
```

1. Set **PR scope** to **affected jobs**. Find the new `plan` job in **Pipeline**.
2. Select **Send and next round**. Round two uses preset answers.
3. Under **Decisions → Needs you**, choose who can bypass the ruleset. Select **Write the report**, choose any option and close the tab.

The demo saves answers in the temporary directory. It doesn’t generate a report.

</details>

[Audit checklist](references/signals.md) · [Design rules](references/ci-design.md) · [Credits](CREDITS.md) · [MIT license](LICENSE)
