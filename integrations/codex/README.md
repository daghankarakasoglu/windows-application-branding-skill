# Codex CLI (OpenAI / ChatGPT)

Verified against OpenAI's official docs:
https://learn.chatgpt.com/docs/extend/mcp?surface=cli

## Setup

1. `pip install -r mcp_server/requirements.txt`
2. Edit `~/.codex/config.toml` (global) or `.codex/config.toml`
   (project-scoped) and add the block from [`config.toml`](config.toml),
   replacing `/absolute/path/to/mcp_server/server.py` with the real
   path on your machine — e.g. on Windows:
   `C:\\path\\to\\windows-application-branding-skill\\mcp_server\\server.py`.
   TOML doesn't expand `~` or environment variables here, so use a
   full absolute path, not a relative one.
3. Restart Codex CLI. `generate_windows_branding`,
   `list_branding_targets`, and `build_branding_prompt` should now be
   available as tools.
