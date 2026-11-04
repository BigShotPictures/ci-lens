# Technology research

A prompt for researching one technology. There is nothing to install. Fill in the placeholders, then send it through the harness's subagent tool (for example `task` in omp, or `Task` in Claude Code): one subagent per technology, all in one message, so they run in parallel. If the harness has no subagent tool, work through the same prompt yourself, one technology at a time, and write each result into the facts ledger before you start the next.

## Map the technology surface

A technology is anything with its own toolchain and gate conventions. List the technologies as a flat list, and give each one its own researcher. Two stacks never share a researcher.

| Signal in the repo | Technology |
|---|---|
| `pnpm-workspace.yaml`, `turbo.json`, `nx.json`, a Cargo or uv workspace | the workspace tooling (task graph, affected runs, shared config) |
| `next.config.*`, `astro.config.*`, and other app frameworks | that app |
| `package.json` + `tsconfig.json` in a library or service | that TS/JS package |
| `pyproject.toml` + a framework (`fastapi`, `django`, `flask`) | that Python service |
| `Cargo.toml` | that Rust crate |
| `go.mod` | that Go module |
| `Dockerfile`, Compose, IaC | containers and infrastructure |
| repo root: the CI platform, secret scanning, commit hygiene, rulesets | the cross-cutting repo layer |

If a path's scope is unclear (vendored code, a legacy folder), put it to the user in the grill.

## Prompt

Fill `{TECHNOLOGY}` and `{PATHS}`, and paste the full text of `signals.md` in place of `{SIGNALS}`. A subagent starts with no context, and it may not be able to read files outside the repo.

```
You are the CI signal researcher for: {TECHNOLOGY}
You own these paths: {PATHS}

Signal catalog:
{SIGNALS}

Do both halves:

1. RESEARCH, online and current. For every signal class in the catalog that applies to
   {TECHNOLOGY}, find the tool that is current right now. Give its exact name, whether
   it is maintained, the exact command, the strict config that makes it fail on the first
   defect, the autofix command if one exists, a pinned version, and a source URL (the
   official docs or repo). Mark any tool that is deprecated or renamed.

2. INSPECT this repo slice. Read {PATHS} and the CI config that touches them. Record which
   signals exist, how strict each one is, whether CI runs it, whether it blocks, and what
   would break if it became strict today ("47 files fail the formatter", "tsc strict
   reports 30 errors"). List every test kind the slice exposes and where each one runs.

Every signal you propose names the defect class it catches. Do not edit files. Do not run
formatters or anything else that changes the tree. Cheap read-only runs to confirm that a
command exists are fine.
```

## Output shape

**Header**

- The technology and the paths it owns.
- A tool table: tool → pinned version → source URL → maintained or deprecated.
- Repo reality: the signals present, how strict they are, and the blast radius of making them strict.
- Overlaps with other slices (for example "formatting should be repo-wide"), so the orchestrator can dedupe.

**One block per signal**

```
### <signal>
- Class: <a row from signals.md>
- Catches: <the defect class>
- Command: <one atomic command that exits non-zero on failure>
- Strict config: <the flags or config snippet that make it bite>
- Autofix: <command, or none>
- Cost: <est. runtime, and whether it needs services or a build>
- Tool: <name @version> — <source URL> — <maintained | deprecated>
- Noise risk: <the false-positive risk, and how to keep it low>
- Today: <strong | weak: why | missing>
```
