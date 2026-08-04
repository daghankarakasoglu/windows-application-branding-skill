# RFC-004: Brand Architect & Prompt Builder

## Status

Draft — implemented in v0.6.

## Summary

Specify a "brand brief" input format and a deterministic function that
turns it into an English image-generation prompt, completing the
pipeline described in
[ADR-007](../adr/ADR-007-prompt-language.md):

```
User (any language)
  -> Localization Layer   (ADR-006, shipped v0.5)
  -> Brand Architect       (an agent role, not new code — see below)
  -> Prompt Builder        (this RFC — deterministic, English output)
  -> Image Provider        (the calling agent's own capability — ADR-008)
  -> branding_gen engine   (shipped v0.1-v0.4 — turns the resulting image into assets)
```

## What "Brand Architect" means here

It is **not a new component this repo implements** — it's the name
for the role an agent plays while collecting a brand brief from the
user: asking about the app's purpose, a visual concept, a style
preference, and a color, in the user's own language (via
`skill/localization/`), and turning the answers into the structured
`brand_brief` object this RFC defines. This repo does not need to
"implement" a Brand Architect any more than it needs to implement the
agent itself — `skill/SKILL.md` documents what fields to collect and
how to phrase the questions (localized), not new source code.

## The `brand_brief` object

Validated against `schema/brand_brief.schema.json`:

```json
{
  "schemaVersion": 1,
  "appName": "TaskFlow",
  "concept": "a checklist with a bold checkmark",
  "style": "flat",
  "primaryColor": "#0078D7",
  "background": "transparent",
  "platform": "windows-desktop"
}
```

| Field | Required | Notes |
|---|---|---|
| `schemaVersion` | yes | `1` |
| `appName` | yes | Used verbatim in the prompt. |
| `concept` | yes | Short phrase describing the icon's visual subject. **Must already be in English** — see below. |
| `style` | no (default `flat`) | One of `flat`, `gradient`, `glassmorphism`, `line-art`, `minimal`, `3d-render`. |
| `primaryColor` | no | Hex color, e.g. `"#0078D7"`. |
| `background` | no (default `transparent`) | `transparent`, `solid`, or `gradient`. |
| `platform` | no (default `windows-desktop`) | `windows-desktop`, `uwp`, `web`, or `cross-platform` — adjusts a composition hint in the prompt (e.g. UWP tile safe-padding). |

### Why `concept` must already be in English

The Prompt Builder is deliberately a **pure, dependency-free
function** — no translation API, no LLM call, no network access (see
[ADR-008](../adr/ADR-008-image-provider-out-of-scope.md) for why this
repo avoids adding API dependencies). Translating the user's own-language
description into a short English concept phrase is squarely something
the calling agent (itself a language model) already does well and is
already doing as part of collecting the brief — asking it a second
time, via a translation API this repo would have to depend on and
authenticate, would be redundant. `skill/SKILL.md` states this
requirement explicitly so it isn't missed.

## The Prompt Builder function

`scripts/prompt_builder.py`'s `build_prompt(brief: dict) -> str`:
validates the brief, then deterministically composes an English
prompt from fixed, per-style/per-platform/per-background template
phrases plus the brief's own fields (`appName`, `concept`,
`primaryColor`). Same input always produces the same output — no
randomness, no external calls, fully unit-testable.

Example output for the brief above:

> Create a premium, professional application icon for "TaskFlow".
> Concept: a checklist with a bold checkmark. Render it as a modern
> flat design illustration with bold solid colors and simple
> geometric shapes, on a transparent background, primary color
> #0078D7. Optimized as a Windows desktop application icon. Centered
> square composition, no text, no watermark, no signature, clean
> edges suitable for scaling from 16x16 up to 1024x1024 pixels.

## Alternatives considered

- **Have the Prompt Builder call an LLM to compose a richer prompt.**
  Rejected per [ADR-008](../adr/ADR-008-image-provider-out-of-scope.md):
  would require an API key this repo has no way to hold, and the
  calling agent (already an LLM) can enrich the template output itself
  if it wants to, using this function's output as a strong,
  deterministic starting point rather than writing one from scratch.
- **Free-text prompt field instead of structured brief.** Rejected:
  a free-text field reintroduces exactly the "raw passthrough of the
  user's own-language message" problem ADR-007 exists to prevent — no
  structure to guarantee the output is English or well-formed.

## Open questions

- Should `style`/`platform` enums grow over time based on real usage?
  Likely yes — this is additive and doesn't need a new RFC, same as
  how `manifest.schema.json`'s `targets` enum grew across v0.1-v0.3.
- Should there be a `negativePrompt` or similar exclusion field? Not
  in v0.6 — revisit if generated results show a recurring, specific
  problem (e.g. "watermark" showing up despite the boilerplate
  exclusion) that structured negative prompting would fix.
