# Roadmap

## v0.1 — Foundation Release (current)

- [x] Repository scaffolding and governance docs
- [x] `schema/manifest.schema.json` v1
- [x] `skill/SKILL.md` — agent-agnostic instruction surface
- [x] `scripts/branding_gen.py` — ICO + Store tile + favicon generation
- [ ] First tagged release, published to GitHub

## v0.2 — Hardening (shipped)

- [x] Automated tests covering every output category and edge sizes
- [x] SVG source support (best-effort via cairosvg — see
      [ADR-003](docs/adr/ADR-003-svg-rasterization-library.md))
- [x] Structured validation errors with a `field` path, surfaced back
      to the calling agent
- [x] Example manifests for common app types (desktop app, UWP, PWA)

## v0.3 — Toolkit expansion

- [ ] AppxManifest.xml branding fragment generation
- [ ] macOS `.icns` output target (toolkit stays useful beyond Windows-only agents)
- [ ] CLI wrapper (`branding-gen` entry point) for non-agent, human use

## v1.0 — Windows Developer AI Toolkit

- [ ] This skill promoted to a module inside the broader toolkit
- [ ] Shared manifest/schema conventions across sibling skills
  (packaging, installer scaffolding, signing checklists)
- [ ] Stable, documented versioning policy across all modules

Dates are intentionally omitted — this roadmap tracks sequence and
scope, not deadlines. See [CHANGELOG.md](CHANGELOG.md) for what has
actually shipped.
