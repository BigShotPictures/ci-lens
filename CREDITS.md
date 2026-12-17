# Credits

Phase 3 (**Grill**) follows [Matt Pocock](https://github.com/mattpocock)'s [`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md) skill, copied word for word into [`references/grilling.md`](references/grilling.md). `ci-lens` does not depend on `grilling` as a skill: a hard dependency would break standalone installs, so the content is copied in rather than pointed at. This file is the attribution a dependency would otherwise have carried. `grilling` is MIT licensed; its notice is reproduced below.

The CI Lens page ([`template/ci-lens.html`](template/ci-lens.html)) takes its idea from the [PR Lens](https://github.com/coldteadotai/pr-lens) skill ([`pr-lens`](https://github.com/coldteadotai/pr-lens/blob/main/packages/agent-skill/SKILL.md)) by [Coldtea AI](https://github.com/coldteadotai): a change drawn as cards in lanes, green for new, amber for changed, red for removed, a side panel for each card, and a walkthrough on `W`. PR Lens draws a pull request; CI Lens draws a CI pipeline, today next to proposed. The PR skill in [`.agents/skills/pr`](.agents/skills/pr) also includes a condensed copy of the PR Lens graph documentation and a helper that invokes the pinned PR Lens CLI. PR Lens is MIT licensed, Copyright (c) 2026 Coldtea AI.

## `grilling` license

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
