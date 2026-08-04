# ADR-001: Agent-agnostic skill format

## Status

Accepted

## Context

This project started as a Claude-specific "skill" concept. The user's
explicit requirement, however, is a skill usable by *any* AI agent —
Claude, GPT-based agents, Gemini, local LLM agents, IDE copilots —
not one locked to a single vendor's skill/plugin format.

Vendor-specific skill formats (e.g. tool-call schemas tied to one
provider's function-calling implementation) would make the skill
unusable outside that vendor's runtime, and would tie the project's
survival to that vendor's format staying stable.

## Decision

The skill's instruction surface is a single, plain Markdown file
(`skill/SKILL.md`) with YAML frontmatter for name/description/version
metadata, readable and actionable by any agent capable of reading
text and invoking a shell command. It does not depend on a
provider-specific plugin manifest, tool schema, or SDK.

The skill's execution surface is a plain command-line script
(`scripts/branding_gen.py`, Python + Pillow) invoked as
`python branding_gen.py <manifest.json> <output_dir>`. Any agent that
can run a shell command can use it, regardless of which model or
vendor runtime is driving it.

Where a specific runtime (e.g. Claude Code's Skills feature) wants to
register this as a native skill, that is a thin adapter around the
same `SKILL.md` + script — not a fork of the logic.

## Consequences

- No feature may be added that only works through one vendor's
  tool-calling mechanism.
- Input/output happens through files and a documented manifest
  (`schema/manifest.schema.json`), not through an in-process API tied
  to one agent runtime.
- Some ergonomics available in vendor-specific formats (e.g. rich
  structured tool-call parameters) are deliberately not used, in favor
  of portability.
