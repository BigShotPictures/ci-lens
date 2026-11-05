<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="CI Lens, an agent skill. Green means safe to ship, red names the reason. A small pipeline flips from Today, where nothing requires the gate, to Proposed, where a ruleset requires it.">
</p>

CI Lens is an agent skill for your CI. It audits the CI from facts, asks you every decision, and writes two files: a page that shows today's CI next to the CI you agreed on, and an exact spec to build it. It does not change your CI.

```bash
npx skills add BigShotPictures/ci-lens
```

## What you get

<p align="center">
  <img src="./assets/readme/proposal-flip.gif" width="100%" alt="The CI Lens example page for a sample storefront repo. It flips from Today, with six parallel jobs and no required check, to Proposed, with seven jobs, a ruleset that requires the gate, and two removed jobs.">
</p>

Your agent writes two files in your repo:

- **`docs/ci-lens.html`**: one page that shows today's CI next to the proposed CI.
  - Press `B` to flip between the two views.
  - Click a node to see what it does, what changes, and its workflow diff.
  - Press `W` to play a step-by-step walkthrough.
- **`docs/ci-lens-spec.md`**: the implementation spec. It has every settled decision, the exact gate commands, each job's runner and steps, the `gh api` calls for rulesets and environments, the rollout order, and one acceptance test per gate: plant a violation, see the gate go red. A person or an agent can build the CI from it without asking anything.

The example page ships as [`template/ci-lens.html`](template/ci-lens.html). Open it in a browser to try it.

## How it works

<p align="center">
  <img src="./assets/readme/phases.svg" width="100%" alt="Four phases: facts ledger, signal audit, grill, then the report, proposal, and spec. You approve them at the end.">
</p>

1. **Facts ledger.** Workflows, rulesets, runners, job timings, failure rates, test kinds, and the deploy path. Every row cites a file line, a command, a run ID, or an API response.
2. **Signal audit.** Each signal class in [`references/signals.md`](references/signals.md) gets one verdict: strong, weak, missing, or n/a.
3. **Grill.** The agent finds the facts. You make the decisions. The rounds continue until no question is open.
4. **Report, proposal, and spec.** The CI Lens page: Today is the report, and Proposed is the plan. The spec turns the plan into exact steps: one command per gate, one `gates` job as the only required check, the rulesets it needs, and acceptance tests.

The skill only reads your repo and GitHub settings. The only files it writes are `docs/ci-lens.html` and `docs/ci-lens-spec.md`, and it commits them only when you ask.

## Install

```bash
npx skills add BigShotPictures/ci-lens
```

You also need:

- `gh`, signed in. The agent reads rulesets, branch protection, and run history with it.
- Optional: `actionlint` and `zizmor`, so the audit can run them on today's workflows. actionlint checks shell steps only when `shellcheck` is installed too.

An agent with subagents is faster: research sends one subagent per toolchain. Without subagents, the agent does each toolchain in turn.

## Use

The skill does not start by itself. Open your agent in the repo you want to audit and call the skill by name:

| Agent | Call |
|---|---|
| Claude Code | `/ci-lens` |
| Codex | `$ci-lens` |

## What is in this repo

```text
SKILL.md              the four phases
references/
  research.md         research prompt, one per toolchain
  signals.md          the signal classes the audit checks
  design-tree.md      the decisions the grill walks through
  grilling.md         how the grill asks its questions
  ci-design.md        the rules every proposed CI follows
  template.md         how to fill the CI Lens page
  spec.md             how to write the implementation spec
template/
  ci-lens.html        the page engine, with a worked example
agents/
  openai.yaml         Codex settings: start only when called
```

## Limits

- GitHub Actions only. When the repo's CI runs on another platform, the skill stops and tells you.
- Rulesets, branch protection, and run history come from `gh`. Some org runner calls need admin rights. Without them, the agent finds org runners from the other repos' workflow files.
- The CI Lens page loads the Geist font from Google Fonts. Offline, it uses system fonts.

## License

MIT. See [LICENSE](LICENSE).

## Credits

- [`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) by [Matt Pocock](https://github.com/mattpocock). Phase 3 follows it, copied into [`references/grilling.md`](references/grilling.md).
- [`pr-lens`](https://github.com/coldteadotai/pr-lens/blob/main/packages/agent-skill/SKILL.md) by [Coldtea AI](https://github.com/coldteadotai). The CI Lens page takes its idea from it.

Details and licenses are in [CREDITS.md](CREDITS.md).
