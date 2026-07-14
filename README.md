# Cowork Task Gate

A thin plugin that checks a task against a configurable endpoint before a flagged category of
task runs, and surfaces the returned pass/fail as a confirmation notice. It contains **no
scoring or gating logic** — it only sends a short, generic summary and acts on the reply.

## What it does

For tasks matching `trigger_tags` (default `deploy`, `publish`), it POSTs
`{ task_summary, task_type }` to `endpoint_url` and reads back `{ pass, score, message }`.
On `pass=false` it surfaces a **warning** — this first version does not silently block. On an
unreachable or malformed endpoint it **fails open** (warns, never blocks, never crashes).

## Config

- `endpoint_url` — required, no default.
- `trigger_tags` — list, default `["deploy", "publish"]`.

## Privacy / IP

The payload is deliberately minimal: task title + rough category only, capped at 120 chars.
Never full task content, file contents, or session secrets. No scoring logic ships in this
plugin — all of that lives behind the endpoint.

## Test

```
python test/harness.py
```
Runs entirely against a local mock endpoint.
