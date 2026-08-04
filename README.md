# Windows Application Branding Skill

A portable, agent-agnostic *skill* that turns a source image into a
complete, correct set of Windows application branding assets —
multi-resolution `.ico`, Windows Store tile PNGs, and a favicon set.

Designed to be used by **any** AI agent (Claude, GPT-based agents,
Gemini, local LLM agents, IDE copilots) capable of reading a Markdown
instruction file and running a Python script — not tied to one
vendor's plugin format. See [ADR-001](docs/adr/ADR-001-agent-agnostic-skill-format.md).

This is the first module of a longer-term **Windows Developer AI
Toolkit** — see [VISION.md](VISION.md).

## Quick start

Run directly, no install needed (this is what AI agents do):

```bash
pip install -r scripts/requirements.txt
python scripts/branding_gen.py examples/manifest.json examples/output
```

Or install it as a CLI tool:

```bash
pip install .
branding-gen examples/manifest.json examples/output
```

For SVG source images, install the optional extra instead:
`pip install ".[svg]"` or `pip install -r scripts/requirements-svg.txt`.

This reads [`examples/manifest.json`](examples/manifest.json), processes
[`examples/input/logo.png`](examples/input/logo.png), and writes a full
asset set plus `report.json` into `examples/output/`.

## For AI agents

Read [`skill/SKILL.md`](skill/SKILL.md) — it is the complete,
self-contained instruction surface for using this skill correctly.

## Project layout

```
skill/SKILL.md              Agent-facing instructions
schema/manifest.schema.json Input contract (JSON Schema)
scripts/branding_gen.py     Reference engine (Python + Pillow)
examples/                   Worked example manifest + fixture
tests/                      Smoke tests
docs/adr/                   Architecture Decision Records
docs/rfc/                   RFCs for cross-cutting proposals
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together,
[ROADMAP.md](ROADMAP.md) for what's next, and
[WORKFLOW.md](WORKFLOW.md) for how to contribute.

## Status

**v0.1 — Foundation Release.** Core engine and governance docs are in
place; not yet tagged/published. See [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
