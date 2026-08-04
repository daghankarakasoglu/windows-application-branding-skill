# VS Code / GitHub Copilot Chat

Verified against VS Code's official docs:
https://code.visualstudio.com/docs/copilot/customization/mcp-servers

## Setup

1. `pip install -r mcp_server/requirements.txt`
2. Copy [`mcp.json`](mcp.json) into `.vscode/mcp.json` in the repo
   you want the tool available in (or merge its `servers` entry into
   an existing `.vscode/mcp.json`).
3. `${workspaceFolder}` resolves to that repo's root automatically —
   if this skill lives in a *different* folder than the one you're
   working in, replace it with the absolute path to
   `mcp_server/server.py` instead.
4. Reload the window (or use VS Code's "MCP: List Servers" command to
   start it). Copilot Chat's agent mode should then list
   `generate_windows_branding`, `list_branding_targets`, and
   `build_branding_prompt` as available tools.

## User-level instead of per-workspace

Run VS Code's **"MCP: Open User Configuration"** command and add the
same `servers` entry there instead — makes it available in every
workspace, not just one repo.
