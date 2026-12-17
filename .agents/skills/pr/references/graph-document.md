# The PR Lens graph document

Condensed from the [PR Lens](https://github.com/coldteadotai/pr-lens) docs (MIT, © Coldtea) for CLI 0.15.1, schema 0.3.1, the version `scripts/pr-lens.mjs` pins. The `pr` skill draws one static architecture view.

[`example.graph.json`](example.graph.json) is a complete document that validates. Copy its shape.

Every schema is **strict**: an unknown key is a rejection. A field with a default may be left out.

## The document

```json
{
  "schemaVersion": "0.3.1",
  "kind": "graph",
  "title": "Batch broadcast sending through Postmark",
  "summary": "One paragraph: what does this change do?",
  "lenses": ["architecture"],
  "provenance": {
    "repo": { "owner": "…", "name": "…" },
    "base": { "sha": "…" },
    "head": { "sha": "…" },
    "pullRequest": { "number": 42 }
  },
  "lanes": [],
  "nodes": [],
  "edges": [],
  "flows": [],
  "stats": {},
  "views": []
}
```

- `provenance`: owner and name from `git remote get-url origin`. `base.sha` is `git merge-base <base branch> HEAD`, `head.sha` is `git rev-parse HEAD`. Lowercase hex, 7 to 40 characters. `pullRequest` only when the PR exists.
- `stats`: `{ "filesChanged": 8, "additions": 287, "deletions": 34 }`, from `git diff --stat <merge base>...HEAD`.

## Ids

`^[A-Za-z0-9][A-Za-z0-9._:/-]*$`, at most 128 characters, unique in their own collection. Readable kebab-case: `broadcast-sender`, not `n1`.

## Deltas

Every node and edge has one: `added`, `modified`, `removed`, `unchanged`.

## Lanes

1 to 16. Each node is in exactly one.

```json
{
  "id": "functions",
  "label": "Cloud Functions",
  "subtitle": "Node 20",
  "order": 1
}
```

`order` (0-64) sets the position from left to right.

## Nodes

1 to 256.

```json
{
  "id": "send-broadcast-bulk",
  "label": "sendBroadcastBulk",
  "kind": "function",
  "delta": "added",
  "lane": "functions",
  "subtitle": "one call per batch",
  "summary": "Claims the broadcast, builds one bulk payload and posts it.",
  "files": [
    {
      "path": "functions/src/broadcast/sendBroadcastBulk.ts",
      "startLine": 1,
      "endLine": 142
    }
  ]
}
```

- `kind`: `service app module function route job queue datastore cache external ui config test package other`. It sets the icon only.
- `files` (up to 64) become diff links. Paths are relative to the repo root, with no leading `/` and no `..`. Lines are 1-based, and `endLine` needs `startLine`. Add `"revision": "base"` on a node the change removes.
- `group` clusters nodes inside a lane. `badges` (up to 6) are extra chips. The delta badge is drawn for you.

## Edges

Up to 512. `from` and `to` must be node ids you declared. This is the most common failure.

```json
{
  "id": "bulk-to-postmark",
  "from": "send-broadcast-bulk",
  "to": "postmark",
  "kind": "http",
  "delta": "added",
  "label": "POST /email/bulk",
  "emphasis": "hero"
}
```

- `kind`: `call http rpc event queue data dependency render other`.
- `emphasis`: `normal` (default), `hero` or `muted`. One hero edge: the connection the change is really about.

## Views

Leave `flows` empty. Show all nodes in one view:

```json
"views": [
  { "id": "overview", "title": "What the PR reaches", "lens": "architecture", "defaultOpen": true, "scope": { "kind": "all" } }
]
```

## Length limits

Labels 120 characters, summaries 2000. The diagram cuts a node label or subtitle after about 20 characters.

## What the validator catches

| Code | What you did |
| --- | --- |
| `BROKEN_REFERENCE` | an edge or view names an id you did not declare |
| `INVALID_DOCUMENT` | an invented field |
| `DUPLICATE_ID` | two nodes, edges or views with the same id |
| `UNSUPPORTED_SCHEMA_VERSION` | `schemaVersion` is not `0.3.1` |

Fix each failure the validator names. Keep the element it names: the fix is the reference, not a deletion.
