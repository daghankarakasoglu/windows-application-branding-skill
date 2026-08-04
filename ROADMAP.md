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
feature-complete through v0.3 — ICO, Store tiles, favicon, ICNS,
AppxManifest fragment, SVG source, CLI. Further work here is
maintenance/hardening (v0.2's test coverage, v0.3's target set)
rather than net-new v1.0-scale scope.

Dates are intentionally omitted — this roadmap tracks sequence and
scope, not deadlines. See [CHANGELOG.md](CHANGELOG.md) for what has
actually shipped.
