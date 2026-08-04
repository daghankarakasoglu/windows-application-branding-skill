# Agent integrations

Ready-made MCP config snippets for popular coding agents, so you don't
have to look up each client's config format yourself.

All of them point at the same file — `mcp_server/server.py` — just
using each client's own config location and key names. The server
itself doesn't change per client; only how you register it does.

| Agent | Config file | Confidence |
|---|---|---|
| [Claude Code](claude-code/) | `claude mcp add` CLI, or `.mcp.json` | ✅ Verified — actually registered and connected in this project |
| [VS Code / GitHub Copilot Chat](vscode/) | `.vscode/mcp.json` | ✅ Verified against [VS Code's official MCP docs](https://code.visualstudio.com/docs/copilot/customization/mcp-servers) |
| [Codex CLI (ChatGPT/OpenAI)](codex/) | `~/.codex/config.toml` | ✅ Verified against [OpenAI's Codex MCP docs](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) |
| [ZCode (z.ai)](zcode/) | Settings UI → MCP Servers | ✅ UI steps verified against [ZCode's docs](https://zcode.z.ai/en/docs/mcp-services); exact underlying JSON schema isn't published, so no raw config file is provided — use the UI form |

## Not included

**Antigravity** (Google) isn't covered here — it's new enough that we
couldn't verify its current MCP config format against its own
documentation, and we'd rather say nothing than give you a config that
might be wrong. Its Settings UI likely has an MCP servers section
similar to the others above; check there directly. If you confirm the
format, a PR adding `integrations/antigravity/` is very welcome.

## Generic fallback

Any other MCP client not listed above almost certainly uses the same
shape as one of these — try the VS Code-style `{"servers": {...}}` or
the more common `{"mcpServers": {...}}` shape first; check that
client's own docs for which one and where the file lives.
