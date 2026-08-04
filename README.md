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

Two ways an agent can use this skill:

1. **MCP (recommended for MCP-aware agents):** register
   `mcp_server/server.py` and the agent sees `generate_windows_branding`,
   `list_branding_targets`, and `build_branding_prompt` as native
   tools, no file-reading required. Ready-made config for each client
   below is in [`integrations/`](integrations/):

   | Agent | Setup |
   |---|---|
   | Claude Code | [`integrations/claude-code/`](integrations/claude-code/) |
   | VS Code / GitHub Copilot Chat | [`integrations/vscode/`](integrations/vscode/) |
   | Codex CLI (OpenAI/ChatGPT) | [`integrations/codex/`](integrations/codex/) |
   | ZCode (z.ai) | [`integrations/zcode/`](integrations/zcode/) |
   | Cursor, Windsurf, other MCP clients | generic snippet below — check that client's docs for the exact config file location |

   ```bash
   pip install -r mcp_server/requirements.txt
   claude mcp add windows-branding -- python mcp_server/server.py
   ```

   Generic snippet for any other MCP client (most use this shape,
   under either an `mcpServers` or `servers` root key — see
   [`integrations/README.md`](integrations/README.md)):

   ```json
   {
     "mcpServers": {
       "windows-branding": {
         "command": "python",
         "args": ["/absolute/path/to/mcp_server/server.py"]
       }
     }
   }
   ```

   See [ADR-004](docs/adr/ADR-004-mcp-server-for-discovery.md).
   ChatGPT's MCP/connector support varies by plan and changes often —
   check OpenAI's current docs; as of this writing it's more reliable
   for hosted (HTTP) MCP servers than for spawning a local script like
   this one, so option 2 below is the dependable path for ChatGPT.

2. **No MCP support / no git access (e.g. ChatGPT without a working
   local-MCP connector, or any other agent):** download the
   self-contained bundle from the
   [Releases page](https://github.com/daghankarakasoglu/windows-application-branding-skill/releases) —
   a zip with everything `skill/SKILL.md` needs (schema, scripts,
   ADRs/RFCs it references), no git required. For ChatGPT: create a
   Custom GPT (or use a normal chat with Code Interpreter/Advanced
   Data Analysis enabled), upload every file from the zip **keeping
   its folder structure**, enable Python code execution, and instruct
   it: "Read skill/SKILL.md and follow it for any Windows branding
   asset request." This works with **any** agent that can read text
   and run Python — that portability is the entire point of
   [ADR-001](docs/adr/ADR-001-agent-agnostic-skill-format.md).
   (To rebuild the bundle yourself: `python scripts/make_bundle.py`.)

## Project layout

```
skill/SKILL.md                  Agent-facing instructions
skill/localization/              Per-locale UI strings for agent<->user chat
mcp_server/server.py             MCP server (tool-based discovery)
integrations/                    Ready-made MCP config per agent (VS Code, Codex, ZCode, ...)
schema/manifest.schema.json      Asset-generation input contract
schema/brand_brief.schema.json   Prompt Builder input contract
scripts/branding_gen.py          Reference engine (Python + Pillow)
scripts/prompt_builder.py        Brand brief -> English prompt (no API calls)
examples/                        Worked example manifests + fixtures
tests/                           Smoke tests
docs/adr/                        Architecture Decision Records
docs/rfc/                        RFCs for cross-cutting proposals
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together,
[ROADMAP.md](ROADMAP.md) for what's next, and
[WORKFLOW.md](WORKFLOW.md) for how to contribute.

## Status

**v0.6 — ICO, Store tiles, favicon, ICNS, AppxManifest fragment, SVG
source, CLI, MCP server, localization layer, Prompt Builder.** Tagged
releases: `v0.1.0` through `v0.6.0`. See [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
