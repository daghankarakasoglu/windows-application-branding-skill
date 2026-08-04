# ZCode (z.ai)

Verified against ZCode's official docs:
https://zcode.z.ai/en/docs/mcp-services

No raw config file is provided here — ZCode's exact underlying JSON
schema for `.zcode/config.json` isn't published on that page, so
rather than guess at field names, use the confirmed UI flow instead:

## Setup

1. `pip install -r mcp_server/requirements.txt`
2. In ZCode: **Settings → MCP Servers → New MCP Server**
3. In **Form** mode:
   - **Scope**: User (available everywhere) or Workspace (this repo only)
   - **Name**: `windows-branding`
   - **Type**: `stdio`
   - **Command**: `python`
   - **Args**: the absolute path to `mcp_server/server.py` on your machine
4. If ZCode's form has an **Environment variables** section and you
   need one, this server doesn't require any — leave it empty.
5. Save. `generate_windows_branding`, `list_branding_targets`, and
   `build_branding_prompt` should appear as available tools in your
   next ZCode session.
