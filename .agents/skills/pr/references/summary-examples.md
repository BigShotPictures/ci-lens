# Summary examples

Pick the view that explains the behavior. The same PR template applies whether the change touches one file or fifty.

## A rule: state the condition and the consequence

Publishing evidence now happens only after the tested head commit matches the PR's current head. If the branch moves, the agent refreshes the evidence before linking it. Reviewers no longer see results for a commit the PR no longer contains.

## A process: show where the order changes

An agent can now publish evidence as PR artifacts instead of hiding large reports in comments or local files.

```diff
  Exercise the change
  Write the report
- Attach screenshots or logs to the PR body
+ Publish each report as a PR artifact
+ Verify the artifact commit and content
  Link the verified reports in Evidence
```

## A screen: show the states people can reach

The evidence now stays with the PR revision it proves.

```text
Pull request
├── Body: links the verified reports
└── Artifacts
    ├── Demo: watch the interaction
    ├── Comparison: inspect before and after
    └── Verification: read what passed, failed, or remains unverified
```

## A handoff: show who owns the next step

Publishing an artifact does not finish the PR body. The agent still has to verify the upload and link it.

```mermaid
sequenceDiagram
    participant Agent
    participant GitHub
    participant Reviewer
    Agent->>GitHub: Publish report for head commit
    GitHub-->>Agent: Return artifact number
    Agent->>GitHub: Verify commit and content
    Agent->>GitHub: Update body with artifact links
    GitHub-->>Reviewer: Show body and Artifacts tab
```

## A change in responsibility: say what stays the same

GitHub PR artifacts now carry demos, comparisons, and verification reports. The PR body still carries the problem, impact, risk, rollback, and the evidence summary. Local scratch files remain the working copy, not the reviewer-facing record.

## Complete PR body

This example uses the [PR artifacts map](example.graph.json). The rationale, results, and links are illustrative, not evidence from that PR.

```markdown
### Problem

PR evidence is hard to review when recordings, screenshots, and verification output are split across comments, local files, and inline images.

### Solution

The PR skill publishes each evidence report as a GitHub PR artifact for the tested head commit, verifies the upload, and links the report from the PR body.

**Decision:** Use PR artifacts instead of packing large proof into the body. Artifacts keep interactive reports and media together while the body stays readable.

**Tradeoff:** Reviewers need the public-preview feature enabled before they can open artifact links.

## Summary

| When an agent… | Before | After |
| --- | --- | --- |
| Writes a PR body | Links local files or inline proof | Links verified artifact reports |
| Publishes visual proof | Attaches images directly to the body | Publishes a comparison artifact with its media |
| Publishes verification | Pastes decisive output in the body | Publishes a verification artifact and summarizes the result |
| Renders the impact map | Uses an ad hoc diagram or none | Validates the graph and attaches a static dark SVG |

## Impact

![Writing PR bodies, publishing evidence, and rendering impact maps now use artifacts](https://github.com/user-attachments/assets/example-impact-map)

**Risk:** An upload can fail or attach to the wrong commit. The skill checks the artifact commit and content before linking it, and leaves unverified gaps explicit when publication is blocked.

**Door:** Two-way. Reverting removes the artifact publishing instructions; existing artifacts on already published PRs remain as historical evidence.

## Evidence

- **Failed:** The first comparison artifact omitted the after image. The republished artifact contains both images. [Comparison report](https://example.org/artifacts/1)
- A verification artifact for the tested head commit showed the graph validator and renderer passing. [Verification report](https://example.org/artifacts/2)
- The final PR body linked only artifacts whose commit matched the current head. [Demo · 24s](https://example.org/artifacts/3)

**Unverified:** The reviewer-side Artifacts tab depends on GitHub's public-preview flag. Check it in a browser with Pull Request Artifacts enabled.

> Can't see the artifacts? Click your GitHub profile picture → **Feature preview** → **Pull Request Artifacts** → **Enable**.
```
