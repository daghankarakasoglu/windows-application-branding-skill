# RFC-001: Manifest schema v1

## Status

Draft — implemented in v0.1, open to revision before v1.0 of the
toolkit.

## Summary

Define the JSON manifest that is the contract between whatever
produces source artwork (an agent's image generation, a user-supplied
file) and the branding generation engine.

## Motivation

Without a documented, versioned contract, every integration would
re-guess the input shape, and the engine's behavior would be
implicit. A schema-validated manifest makes the skill's behavior
predictable and lets the engine reject malformed input with a clear
error instead of failing deep inside image processing.

## Proposed schema (v1)

```json
{
  "schemaVersion": 1,
  "appName": "MyApp",
  "source": {
    "image": "input/logo.png"
  },
  "targets": ["ico", "store-tiles", "favicon"],
  "options": {
    "background": "transparent",
    "padding": 0.1
  }
}
```

Field notes:

- `schemaVersion` (integer, required): schema contract version.
  Independent of the package's own release version (see
  [WORKFLOW.md](../../WORKFLOW.md)) so the schema can evolve without
  forcing a major package bump, and vice versa.
- `appName` (string, required): used for output file naming and any
  generated manifest fragments.
- `source.image` (string, required in v1): path to a single raster
  source image. v1 deliberately supports exactly one source image to
  keep the contract simple; multi-source (e.g. separate light/dark
  variants) is deferred to a later schema version.
- `targets` (array of string, required, non-empty): which output
  categories to produce. v1 valid values: `"ico"`, `"store-tiles"`,
  `"favicon"`. Unknown values are a validation error, not a silent
  skip — an agent should know immediately if it asked for something
  unsupported.
- `options.background` (string, optional, default `"transparent"`):
  `"transparent"` or a hex color, used when padding requires filling.
- `options.padding` (number 0–0.4, optional, default `0`): fractional
  padding added around the source image before export.

## Alternatives considered

- **YAML instead of JSON.** Rejected: JSON has a formally checkable
  schema story (JSON Schema) with broader tooling support across
  agent runtimes; YAML's added readability wasn't worth losing that.
- **Multiple source images in v1** (e.g. per-target overrides).
  Deferred rather than rejected — real usage from v0.1 will show
  whether this is actually needed before adding the complexity.

## Open questions for v2

- Should `source.image` accept SVG in addition to raster? (Tracked in
  [ROADMAP.md](../../ROADMAP.md) v0.2.)
- Should target-specific option overrides be supported (e.g. different
  padding for `favicon` vs `store-tiles`)?
