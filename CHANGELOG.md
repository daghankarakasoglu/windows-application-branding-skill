# Changelog

All notable changes to this project are documented here. Format loosely
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this
project does not yet follow strict SemVer pre-1.0.

## [Unreleased]

## [0.2.0] - Hardening

### Added

- SVG source support via `cairosvg` (optional, best-effort — see
  `docs/adr/ADR-003-svg-rasterization-library.md`), plus
  `source.svgRenderSize` manifest field.
- `scripts/requirements-svg.txt` for the optional SVG dependency.
- Structured `ManifestError` with a `field` path on every validation
  error, surfaced in both the Python API and the CLI's JSON stderr
  output.
- 19 smoke tests covering every target category, edge sizes (tiny
  source, exact minimum-recommended size, non-square input, RGB→RGBA
  conversion, padding), SVG rasterization, and every validation error
  path.
- `examples/manifests/{desktop-app,uwp-app,pwa-app}.json` — worked
  examples for the three most common Windows app types, with a
  README explaining the target/option choices for each.

## [0.1.0] - Foundation Release

### Added

- Governance docs (README, VISION, ARCHITECTURE, ROADMAP, WORKFLOW,
  CONTRIBUTING, CODE_OF_CONDUCT, LICENSE, SECURITY).
- `docs/adr/ADR-001` — agent-agnostic skill format decision.
- `docs/adr/ADR-002` — Python + Pillow as the core engine.
- `docs/rfc/RFC-001` — manifest schema proposal.
- `schema/manifest.schema.json` v1.
- `skill/SKILL.md` — agent-facing instruction surface.
- `scripts/branding_gen.py` — reference engine: generates a
  multi-resolution `.ico`, Windows Store tile PNGs, and a favicon set
  from a source image.
- `examples/` and `tests/` smoke-test fixtures.
