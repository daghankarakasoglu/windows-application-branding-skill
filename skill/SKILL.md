---
name: windows-application-branding
version: 0.5.0
description: >
  Turn a source image into a complete, correct set of Windows
  application branding assets — multi-resolution .ico, Windows Store
  tile PNGs, and favicon set. Agent-agnostic: works with any AI agent
  that can read a manifest file and run a Python script.
license: MIT
---

# Windows Application Branding Skill

## When to use this skill

Use this skill whenever you (an AI agent) need to produce Windows
application icon or branding assets from a source image — for
example, after generating or receiving an app logo, when a user asks
for "an icon for my Windows app," or when scaffolding a new Windows
project that needs `.ico` / Store tile / favicon assets.

Do **not** use this skill to generate the source artwork itself (the
logo/icon design). Produce that first with your own image-generation
capability, or ask the user for a source file. This skill only turns
an existing image into a spec-correct Windows asset set.

## Prerequisites

- Python 3.9+ available in your execution environment.
- `pip install -r scripts/requirements.txt` (installs `Pillow`). For
  SVG sources, install `scripts/requirements-svg.txt` instead.
- A source image: PNG/JPEG (ideally square, ≥512×512px, transparent
  background if the icon shouldn't have a fill), **or** an SVG.
  SVG support is best-effort and requires `cairosvg` plus the native
  Cairo library — see
  [ADR-003](../docs/adr/ADR-003-svg-rasterization-library.md). If SVG
  rasterization fails in your environment, rasterize to a large PNG
  yourself first (this is the reliable fallback) and use that as the
  source instead.

## Talking to the user in their own language

Before asking the user anything, determine their language (detect it
from how they're writing to you, or ask). Load
`skill/localization/<language>.json` — e.g. `tr-TR.json` for Turkish —
and use *those* strings for every question and status message you
show the user (app name prompt, target choices, "done"/"warning"
messages). If no file exists for their language, fall back to
`skill/localization/en-US.json`. If a specific key is missing from
their locale file, fall back to that one key's English value rather
than the whole file. Full format and fallback rules:
[RFC-003](../docs/rfc/RFC-003-localization-file-format.md).

This localization layer governs **only how you talk to the user** —
it has no effect on the manifest, the generated files, or the engine,
which are language-independent by design (see
[ADR-006](../docs/adr/ADR-006-localization-layer.md)). Record the
user's language in the manifest's optional `language` field (BCP-47,
e.g. `"tr-TR"`) purely so a future step of the pipeline can know it —
the engine itself ignores this field.

**Important — this does not apply to AI image-generation prompts.**
If you generate source artwork yourself (a separate step from this
skill — see "When to use this skill" above), the prompt you send to
an image model must always be in English, regardless of what language
you're speaking with the user in. See
[ADR-007](../docs/adr/ADR-007-prompt-language.md). The user never
sees this prompt; do not ask them to write or approve it.

## How to use it

1. **Write a manifest** as a JSON file that validates against
   [`schema/manifest.schema.json`](../schema/manifest.schema.json).

   Minimal example:

   ```json
   {
     "schemaVersion": 1,
     "appName": "MyApp",
     "source": { "image": "input/logo.png" },
     "targets": ["ico", "store-tiles", "favicon"],
     "language": "en-US"
   }
   ```

2. **Run the engine:**

   ```bash
   python scripts/branding_gen.py manifest.json output/
   ```

3. **Read `output/report.json`** to confirm what was produced before
   telling the user the task is complete. It lists every file written,
   keyed by target.

4. **Report to the user** which files were generated and where, and
   surface `output/report.json`'s `warnings` array if non-empty (e.g.
   a source image smaller than the recommended minimum).

## What each target produces

| Target          | Output                                                                          |
|-----------------|-----------------------------------------------------------------------------------|
| `ico`           | `<appName>.ico` — a single multi-resolution ICO (16, 32, 48, 256px)             |
| `store-tiles`   | `<appName>-tile-{44,71,150,310}.png` — Windows Store tile sizes                  |
| `favicon`       | `favicon-{16,32,48}.png` and `favicon.ico`                                      |
| `icns`          | `<appName>.icns` — multi-resolution macOS icon (16, 32, 128, 256, 512px)         |
| `appx-manifest` | `<appName>.VisualElements.xml` — a `<uap:VisualElements>` fragment referencing the `store-tiles` output. **Requires `store-tiles` also in `targets`.** See [RFC-002](../docs/rfc/RFC-002-appx-manifest-fragment.md). |

## Error handling

If the manifest fails schema validation or the source image cannot be
read, the script exits non-zero and writes a JSON error to stderr
(`{"error": "..."}`). Surface that message to the user rather than
retrying blindly — most failures are fixable input problems (missing
file, wrong schema field), not transient errors.

## Extending

New target types are added inside `scripts/branding_gen.py` and the
enum in `schema/manifest.schema.json`, following the pattern already
used for `ico`/`store-tiles`/`favicon`. See
[ARCHITECTURE.md](../ARCHITECTURE.md#extensibility) for the extension
contract.
