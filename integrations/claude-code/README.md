# Claude Code

Verified by actually registering and connecting this exact server
during development of this project.

## Setup

```bash
pip install -r mcp_server/requirements.txt
claude mcp add windows-branding -s user -- python /absolute/path/to/mcp_server/server.py
```

`-s user` registers it for every project/session, not just the
current one. Drop `-s user` (defaults to `-s local`) to scope it to
the current project only.

Verify it connected:

```bash
claude mcp get windows-branding
```

Should show `Status: ✔ Connected`. `generate_windows_branding`,
`list_branding_targets`, and `build_branding_prompt` are then
available as tools in any Claude Code session.

To remove: `claude mcp remove windows-branding -s user`
