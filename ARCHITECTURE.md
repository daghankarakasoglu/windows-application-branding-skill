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

## Extensibility

New output categories (e.g. macOS `.icns`, Linux desktop icon sets)
are added as new "providers" inside `branding_gen.py` behind the same
manifest contract, not as new top-level tools. The manifest schema's
`targets` array is the extension point: adding a target name and a
corresponding provider function is the whole integration surface.

## Non-goals (v0.1)

- Generating the source artwork itself (logo/icon design). That is
  left to the calling agent's own image-generation capability.
- A GUI. This is a skill for agents and CLI users, not an end-user
  application.
- Code signing or installer packaging — future toolkit modules, not
  this skill's responsibility.
