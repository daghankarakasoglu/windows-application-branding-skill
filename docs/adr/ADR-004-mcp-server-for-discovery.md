# ADR-004: MCP server as the primary discovery mechanism

## Status

Accepted

## Context

Through v0.3, this skill was usable by any agent, but only if that
agent (or the person driving it) already knew the repo existed and
manually read `skill/SKILL.md`. Nothing made the skill *discoverable*
— no agent would find and offer it on its own.

The project's core requirement, per
[ADR-001](ADR-001-agent-agnostic-skill-format.md), is to stay usable
by any AI agent, not just one vendor's. The Model Context Protocol
(MCP) is the closest thing to a cross-vendor standard for this: it is
supported natively by Claude Code, Claude Desktop, and a growing set
of other agent runtimes, and clients that support it list an MCP
server's tools automatically — the agent sees
`generate_windows_branding` as a callable tool with a typed signature,
no `SKILL.md` reading required.

## Decision

Add `mcp_server/server.py`, a thin MCP server (using the official
`mcp` Python SDK's `FastMCP`) that exposes two tools:

- `generate_windows_branding(source_image, app_name, output_dir, targets, ...)`
  — calls `branding_gen.run_manifest()` directly (in-memory manifest,
  no manifest.json file needed) and returns the same report dict the
  CLI produces, or `{"error": ..., "field": ...}` on invalid input
  instead of raising — MCP tool calls should return actionable data,
  not tracebacks.
- `list_branding_targets()` — lets an agent inspect what each target
  produces before calling the generator, without reading
  `skill/SKILL.md`.

This required a small refactor of `scripts/branding_gen.py`:
`run()` (file-based) now delegates to a new `run_manifest(manifest,
base_dir, output_dir)` that takes an already-in-memory manifest dict —
the MCP server builds a manifest from its typed arguments and calls
this directly, without writing a temporary `manifest.json`.

The **script and CLI remain the primary interface** — the MCP server
is an additional, optional entry point layered on top, not a
replacement. Agents without MCP support still work exactly as before
via `skill/SKILL.md` + `scripts/branding_gen.py`.

## Consequences

- New dependency: `mcp` (Python SDK), isolated to
  `mcp_server/requirements.txt` — not required for CLI/script usage.
- `scripts/branding_gen.py`'s public API surface now includes
  `run_manifest()` alongside `run()`; both are covered by existing
  tests since `run()` is a thin wrapper over `run_manifest()`.
- Registering this server with a specific client (e.g. `claude mcp
  add`) is a per-user, per-client setup step this project cannot do on
  a user's behalf — `README.md` documents the registration command,
  it is not run automatically.
