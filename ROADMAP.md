# Roadmap

## v0.1 — Foundation Release (shipped)

- [x] Repository scaffolding and governance docs
- [x] `schema/manifest.schema.json` v1
- [x] `skill/SKILL.md` — agent-agnostic instruction surface
- [x] `scripts/branding_gen.py` — ICO + Store tile + favicon generation
- [x] First tagged release, published to GitHub

## v0.2 — Hardening (shipped)

- [x] Automated tests covering every output category and edge sizes
- [x] SVG source support (best-effort via cairosvg — see
      [ADR-003](docs/adr/ADR-003-svg-rasterization-library.md))
- [x] Structured validation errors with a `field` path, surfaced back
      to the calling agent
- [x] Example manifests for common app types (desktop app, UWP, PWA)

## v0.3 — Toolkit-adjacent features (shipped)

- [x] `appx-manifest` target: generates a `<uap:VisualElements>`
      fragment wired to the `store-tiles` output — see
      [RFC-002](docs/rfc/RFC-002-appx-manifest-fragment.md)
- [x] `icns` output target (macOS icon, via Pillow) — this skill's
      output isn't Windows-exclusive, which helps agents that target
      multiple platforms from one branding pass
- [x] CLI wrapper: `pip install .` gives a `branding-gen` command,
      packaged via `pyproject.toml`, without changing how agents
      invoke the script directly (`python scripts/branding_gen.py ...`
      still works with zero install)

## v0.4 — Discoverability (shipped)

The skill being *usable* (v0.1-v0.3) turned out not to be the same
problem as the skill being *discoverable* — nothing made an agent or
a person aware this repo existed short of already having the link.

- [x] MCP server (`mcp_server/server.py`): exposes
      `generate_windows_branding` and `list_branding_targets` as
      native tools to any MCP-aware agent (Claude Code, Claude
      Desktop, others) — no `SKILL.md` reading required. See
      [ADR-004](docs/adr/ADR-004-mcp-server-for-discovery.md).
- [x] GitHub repo description + topics (`claude-skill`, `mcp`,
      `ai-agent-skill`, etc.) for search discoverability.
- [ ] PyPI publication (`pip install windows-application-branding-skill`)
      — deliberately not done automatically; claiming a PyPI package
      name is a one-way action, done only with explicit user
      confirmation at publish time.

## v0.5 — Localization layer (shipped)

Separates three distinct "language" questions that were previously
conflated: the language of the repository itself, the language an
agent uses to talk to a human user, and the language of AI
image-generation prompts. Recorded as ADRs *before* the parts that
don't exist yet (prompt building) are implemented, specifically so
that later work doesn't silently default to the wrong answer.

- [x] [ADR-005](docs/adr/ADR-005-repository-language.md) — repository
      language is English, always (codifies existing practice)
- [x] [ADR-006](docs/adr/ADR-006-localization-layer.md) +
      [RFC-003](docs/rfc/RFC-003-localization-file-format.md) —
      `skill/localization/*.json`, a per-locale UI string layer an
      agent uses when talking to the user. Ships with `en-US`,
      `tr-TR`, `de-DE`, `fr-FR`.
- [x] [ADR-007](docs/adr/ADR-007-prompt-language.md) — AI
      image-generation prompts are always English regardless of the
      user's language, decided ahead of building the pipeline that
      needs it (see v0.6 below)
- [x] `language` field added to the manifest schema (optional,
      BCP-47, default `en-US`) — recorded for future use, the engine
      itself ignores it; asset generation stays language-independent
- [x] `tests/test_localization.py` — every locale file must match
      `en-US.json`'s key set exactly (5 tests, 34 total across the repo)

## v0.6 — Brand Architect / Prompt Builder pipeline (shipped)

Lets an agent generate source artwork itself via an AI image model,
instead of requiring the user to supply a source image — up to, but
deliberately not including, the actual image-generation API call.

```
User (any language)
  -> Localization Layer (v0.5, shipped)
  -> Brand Architect   (an agent role, not new code — SKILL.md documents it)
  -> Prompt Builder    (scripts/prompt_builder.py — deterministic, English-only)
  -> Image Provider    (the calling agent's own capability — ADR-008, out of scope here)
  -> branding_gen engine (v0.1-v0.4, shipped)
```

- [x] [RFC-004](docs/rfc/RFC-004-brand-architect-prompt-builder.md) —
      brand brief format and prompt composition design
- [x] [ADR-008](docs/adr/ADR-008-image-provider-out-of-scope.md) —
      why this repo stops at composing the prompt and never calls an
      image-generation API (no provider lock-in, no credentials held)
- [x] `schema/brand_brief.schema.json` + `scripts/prompt_builder.py`
      — pure, dependency-free, deterministic function; 14 tests
- [x] MCP tool `build_branding_prompt`, alongside the existing
      `generate_windows_branding` / `list_branding_targets`
- [x] `skill/SKILL.md` documents the full pipeline, including that
      the calling agent must translate the user's concept into
      English itself before calling the Prompt Builder

**What's still not in this repo, by design:** any actual call to
GPT Image, Gemini, Ideogram, Recraft, or any other image-generation
API. That step is always the calling agent's own responsibility — see
ADR-008. If a future need for a built-in provider integration is
demonstrated by real usage, it needs its own ADR explicitly
superseding ADR-008, not a quiet addition.

## v1.0 — Windows Developer AI Toolkit (out of this repo's scope)

This item is intentionally **not** something a single skill repo can
"finish" — it describes a multi-repo/multi-module toolkit, of which
this skill is module one. Tracked here so the intent isn't lost, not
as a checklist this repository will complete on its own:

- [ ] Additional sibling skills (packaging manifest generation,
  installer scaffolding, code-signing checklists) as separate,
  independently versioned repositories following the same
  agent-agnostic pattern established in
  [ADR-001](docs/adr/ADR-001-agent-agnostic-skill-format.md)
- [ ] A shared manifest/schema convention document that sibling
  skills opt into (this repo's `schema/manifest.schema.json` is the
  first concrete example, not yet a cross-project standard)
- [ ] A toolkit-level index/README linking the sibling skill repos
  together once more than one exists

**Current status of this repo (windows-application-branding-skill):**
feature-complete through v0.5 — ICO, Store tiles, favicon, ICNS,
AppxManifest fragment, SVG source, CLI, MCP server, localization
layer. v0.6 (Brand Architect/Prompt Builder) is the next real
expansion in scope; v1.0 above is a separate, multi-repo horizon.

Dates are intentionally omitted — this roadmap tracks sequence and
scope, not deadlines. See [CHANGELOG.md](CHANGELOG.md) for what has
actually shipped.
