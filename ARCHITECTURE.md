# Architecture

## Overview

```
┌─────────────────────┐     manifest.json      ┌──────────────────────┐
│   Calling AI agent   │ ──────────────────────▶│  branding_gen engine │
│ (Claude, GPT, Gemini,│    (validated against   │   (scripts/*.py)     │
│  local agent, IDE...)│     schema/manifest.    │                      │
│                       │     schema.json)        │                      │
└─────────────────────┘                          └──────────┬───────────┘
                                                              │
                                                              ▼
                                                  ┌───────────────────────┐
                                                  │  Windows asset bundle │
                                                  │  .ico, Store tiles,   │
                                                  │  favicon, manifest    │
                                                  │  fragment             │
                                                  └───────────────────────┘
```

## Components

### 1. `skill/SKILL.md` — the instruction surface

The single file an agent needs to read to understand *when* and *how*
to use this skill. Written for agent consumption first, human
consumption second. Contains no implementation details that would go
stale — those live in `ARCHITECTURE.md` and the code itself.

### 2. `schema/manifest.schema.json` — the contract

A JSON Schema describing the input manifest: source image path(s),
target app name, requested output categories (ICO / Store tiles /
favicon / splash), and optional overrides (padding, background,
corner radius). This is the stable contract between "whatever produced
the source artwork" (an agent's own image generation, a designer's
file, a logo) and the generation engine. Versioned independently —
see [RFC-001](docs/rfc/RFC-001-manifest-schema.md).

### 3. `scripts/branding_gen.py` — the reference engine

A dependency-light Python script (Pillow only) that:

1. Loads and validates a manifest against the schema.
2. Loads the source image(s).
3. For each requested output category, resizes/pads/exports to the
   Windows-correct dimensions and format.
4. Writes a manifest-driven report (`output/report.json`) listing
   every file produced, so the calling agent can verify completeness
   without re-deriving the spec.

Python + Pillow was chosen deliberately for portability across agent
execution environments — see
[ADR-002](docs/adr/ADR-002-python-pillow-core-engine.md).

### 4. `examples/` — worked examples

A minimal manifest and expected output listing, used both as
documentation and as a smoke test fixture.

### 5. `mcp_server/server.py` — tool-based discovery

An MCP server exposing the engine as native tools
(`generate_windows_branding`, `list_branding_targets`,
`build_branding_prompt`) to any MCP-aware agent, so the skill can be
discovered and called without an agent reading `SKILL.md` first. Thin
layer only — it builds an in-memory manifest/brief and calls
`branding_gen.run_manifest()` / `prompt_builder.build_prompt()`
directly. See [ADR-004](docs/adr/ADR-004-mcp-server-for-discovery.md).

### 6. `skill/localization/` — user-facing strings

Flat per-locale JSON files (`en-US.json`, `tr-TR.json`, ...) an agent
uses to talk to a human user in their own language while collecting
manifest inputs. Read by the *agent*, never by `branding_gen.py` or
the MCP server — asset generation itself has no language. See
[ADR-006](docs/adr/ADR-006-localization-layer.md) and
[RFC-003](docs/rfc/RFC-003-localization-file-format.md).

This is a different concern from the *language of the repository
itself* (English, always — [ADR-005](docs/adr/ADR-005-repository-language.md))
and from the *language of AI image-generation prompts* (English,
always, regardless of what language the agent used with the user —
[ADR-007](docs/adr/ADR-007-prompt-language.md)).

### 7. `scripts/prompt_builder.py` — Prompt Builder

A pure, dependency-free function turning a structured "brand brief"
(`schema/brand_brief.schema.json`) into a deterministic English
image-generation prompt, per [ADR-007](docs/adr/ADR-007-prompt-language.md).
Does not call any image API — the calling agent generates the actual
image with its own capability. See
[ADR-008](docs/adr/ADR-008-image-provider-out-of-scope.md) and
[RFC-004](docs/rfc/RFC-004-brand-architect-prompt-builder.md).

## Extensibility

New output categories (e.g. macOS `.icns`, Linux desktop icon sets)
are added as new "providers" inside `branding_gen.py` behind the same
manifest contract, not as new top-level tools. The manifest schema's
`targets` array is the extension point: adding a target name and a
corresponding provider function is the whole integration surface.

## Non-goals

- Calling an image-generation API to produce the source artwork.
  `prompt_builder.py` (v0.6) composes the English prompt; actually
  generating the image is always left to the calling agent's own
  image-generation capability — see
  [ADR-008](docs/adr/ADR-008-image-provider-out-of-scope.md).
- A GUI. This is a skill for agents and CLI users, not an end-user
  application.
- Code signing or installer packaging — future toolkit modules, not
  this skill's responsibility.
