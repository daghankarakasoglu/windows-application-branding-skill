# ADR-003: SVG rasterization via cairosvg (optional, best-effort)

## Status

Accepted (supersedes an earlier draft of this ADR that proposed
svglib + reportlab)

## Context

[ROADMAP.md](../../ROADMAP.md) v0.2 calls for SVG source images, since
vector logos are a common deliverable and rasterizing at the largest
required size (rather than starting from a fixed-resolution PNG)
gives sharper output at every target size.

Pillow has no built-in SVG rasterizer, so a dependency is required.
Per [ADR-002](ADR-002-python-pillow-core-engine.md), portability
across arbitrary AI agent execution sandboxes is a goal for any new
dependency — but it turned out not to be fully achievable for SVG
specifically, and pretending otherwise would be worse than being
explicit about the trade-off.

Two candidates were evaluated, with an actual rasterization attempt,
not just installability:

- **svglib + reportlab**: installs cleanly from PyPI as wheels with no
  system package required. However, as of reportlab 4.5.x/5.x built
  for current Python (3.13, this project's dev environment),
  `reportlab.graphics.renderPM` — the piece that actually rasterizes
  to PNG — requires either `rlPyCairo` (which itself needs `pycairo`,
  which needs the native Cairo library) or a compiled `_rl_renderPM`
  extension that current reportlab wheels no longer ship. In practice
  this combination **fails to rasterize anything** without Cairo
  already present — the exact dependency it was chosen to avoid. It
  was tested directly against
  [`examples/input/logo.svg`](../../examples/input/logo.svg) and
  raised `RenderPMError: cannot import desired renderPM backend`.
- **cairosvg**: also depends on the native Cairo shared library
  (`libcairo-2`), but unlike svglib+reportlab it rasterizes correctly
  the moment that library is present, and Cairo is commonly
  preinstalled or trivially installable (Linux: `libcairo2` package,
  present in most CI base images; macOS: `brew install cairo`;
  Windows: via GTK runtime or MSYS2). It was tested directly against
  the same fixture and produced a correct 512×512 RGBA PNG.

## Decision

Use `cairosvg` for SVG rasterization, and treat SVG support as an
**explicitly optional, best-effort** feature rather than something
guaranteed to work in every environment:

- `scripts/requirements.txt` stays Pillow-only. `scripts/requirements-svg.txt`
  adds `cairosvg`.
- `branding_gen.py` imports `cairosvg` lazily, only when a manifest's
  `source.image` ends in `.svg`.
- If `cairosvg` is missing, or importable but unable to find the
  native Cairo library at runtime, the engine raises a `ManifestError`
  with an actionable message (install `requirements-svg.txt`; on
  Linux install `libcairo2`; on macOS `brew install cairo`) rather
  than a raw traceback.
- [skill/SKILL.md](../../skill/SKILL.md) tells agents up front that
  SVG sources may not work in every sandbox, and that converting to a
  large PNG first is the reliable fallback.

## Consequences

- SVG support genuinely cannot be made 100% portable without bundling
  a rasterizer binary, which is out of scope for this project. This
  ADR chooses honesty about that constraint over a solution that
  looks more portable on paper but does not actually rasterize
  anything.
- Manifests using only raster sources are completely unaffected and
  need no extra dependency.
- If a future release wants guaranteed-portable SVG support, revisit
  this decision — options would include bundling a WASM-based
  rasterizer or shelling out to `resvg` (a static Rust binary with no
  shared-library dependency), which was not evaluated in this ADR.
