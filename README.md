<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="CI Lens, an agent skill. Green means safe to ship, red names the reason. A small pipeline flips from Today, where nothing requires the gate, to Proposed, where a ruleset requires it.">
</p>

CI Lens is an agent skill for your CI. It audits the CI from facts, asks you every decision, and shows the plan as a Today vs Proposed page. Then it builds the CI you approved and proves that every gate catches what it should.

```bash
npx skills add BigShotPictures/ci-lens
```

## What you get

<p align="center">
  <img src="./assets/readme/proposal-flip.gif" width="100%" alt="A CI Lens page for a real repo. It flips from Today, with seven parallel jobs and no required check, to Proposed, with six jobs, a ruleset that requires the gate, and four removed jobs.">
</p>

Your agent writes `docs/ci-lens.html` in your repo. It is one page that shows today's CI next to the proposed CI.

- Press `B` to flip between the two views.
- Click a node to see what it does, what changes, and its workflow diff.
- Press `W` to play a step-by-step walkthrough.

The example above ships as [`template/ci-lens.html`](template/ci-lens.html). Open it in a browser to try it.

## How it works

<p align="center">
  <img src="./assets/readme/phases.svg" width="100%" alt="Six phases: facts ledger, signal audit, grill, proposal, implement, prove. You approve the proposal before the implement phase.">
</p>

1. **Facts ledger.** Workflows, rulesets, job timings, failure rates, test kinds, and the deploy path. Every row cites a file line, a command, a run ID, or an API response.
2. **Signal audit.** Each signal class in [`references/signals.md`](references/signals.md) gets one verdict: strong, weak, missing, or n/a.
3. **Grill.** The agent finds the facts. You make the decisions. The rounds continue until no question is open.
4. **Proposal.** The CI Lens page. Nothing in the repo changes until you approve it.
5. **Implement.** One command per gate, and local runs and CI call the same commands. One `gates` job is the only required check, and it fails closed.
6. **Prove.** For each gate, the agent plants a violation, sees the gate go red, and reverts. It lints the workflows with `actionlint` and `zizmor`, and replaces estimates with measured times.

The agent changes host settings (rulesets, default branch, environments) only after you say yes to the exact `gh api` calls.

## Install

```bash
npx skills add BigShotPictures/ci-lens
```

You also need:

- `gh`, signed in. The agent reads rulesets, branch protection, and run history with it.
- `actionlint` and `zizmor` for phase 6.

An agent with subagents is faster: research sends one subagent per technology. Without subagents, the agent does each technology in turn.

## Use

The skill does not start by itself. Open your agent in the repo you want to audit and call the skill by name. In Claude Code:

```text
/ci-lens
```

## What is in this repo

```text
SKILL.md              the six phases
references/
  research.md         research prompt, one per technology
  signals.md          the signal classes the audit checks
  design-tree.md      the decisions the grill walks through
  grilling.md         how the grill asks its questions
  ci-design.md        the rules for the CI it builds
  template.md         how to fill the CI Lens page
template/
  ci-lens.html        the page engine, with a worked example
```

## Limits

- Built for GitHub. Rulesets, branch protection, and run history come from `gh`.
- The CI Lens page loads the Geist font from Google Fonts. Offline, it uses system fonts.

## Credits

- [`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) by [Matt Pocock](https://github.com/mattpocock). Phase 3 follows it, copied into [`references/grilling.md`](references/grilling.md).
- [`pr-lens`](https://github.com/coldteadotai/pr-lens/blob/main/packages/agent-skill/SKILL.md) by [Coldtea AI](https://github.com/coldteadotai). The CI Lens page takes its idea from it.

Details and licenses are in [CREDITS.md](CREDITS.md).
