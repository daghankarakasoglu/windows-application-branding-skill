---
name: windows-application-branding
version: 0.7.1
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

This skill's core job is turning an *existing* image into a
spec-correct Windows asset set — it does not call any image-generation
API itself. If the user has no source image yet, see "If the user has
no source image yet" below: this skill can build you an English
prompt to generate one with your *own* image-generation capability,
but the actual image generation always happens outside this skill
(see [ADR-008](../docs/adr/ADR-008-image-provider-out-of-scope.md)).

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

## If the user has no source image yet

If the user wants an icon designed rather than converted from an
existing file, run this pipeline before "How to use it" below:

1. **Collect a brand brief from the user, in their language** (using
   the localized strings above): the app's name, a short visual
   concept (what the icon should depict), a style preference, and
   optionally a primary color and target platform. Full field list:
   [`schema/brand_brief.schema.json`](../schema/brand_brief.schema.json).

2. **Translate the concept into English yourself** and build the
   brief object:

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

3. **Get the prompt:**

   ```bash
   python scripts/prompt_builder.py brief.json
   ```

   This returns `{"prompt": "..."}` — a deterministic English prompt.
   It does **not** call any image API; see
   [ADR-008](../docs/adr/ADR-008-image-provider-out-of-scope.md).

4. **Generate the image yourself**, using whatever image-generation
   capability you have access to, with that exact prompt. The user
   never sees this prompt or the intermediate English text — only the
   resulting image and, eventually, the generated asset files.

5. **Continue with "How to use it" below**, using the generated image
   as `source.image`.

Full design: [RFC-004](../docs/rfc/RFC-004-brand-architect-prompt-builder.md).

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

4. **Package the output as a single zip and give the user a way to
   get it — always, without waiting to be asked.** Do not just list
   file names or a server-side path; that isn't something most users
   can act on directly. Concretely:
   - If your environment can produce a downloadable link for a file
     (e.g. a sandboxed code-execution tool that exposes generated
     files), zip `output/` and provide that single download link.
     List the individual files too, but the zip is the thing to lead
     with — don't make the user ask for "one link for everything"
     themselves.
   - If you're running locally with direct filesystem access the user
     already has (e.g. a CLI session on their own machine), the
     `output_dir` path itself is sufficient — no zip needed, just
     state the path clearly.
   - Either way, surface `output/report.json`'s `warnings` array if
     non-empty (e.g. a source image smaller than the recommended
     minimum) before declaring the task complete.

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
