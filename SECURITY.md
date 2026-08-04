# Security Policy

## Supported versions

Pre-1.0: only the latest `0.x` release receives fixes.

## Reporting a vulnerability

Please do not open a public issue for security vulnerabilities. Instead,
open a GitHub private security advisory on this repository, or contact
the maintainer directly. Include:

- A description of the issue and its impact
- Steps to reproduce
- Affected version/commit

We aim to acknowledge reports within 5 business days.

## Trust model

This is a local tool: it reads the image path and writes the files a
manifest tells it to, with the same filesystem permissions as whatever
process runs it (you, a CLI, an agent, or the MCP server). It doesn't
sandbox itself from the account running it — no local tool of this
kind does. Treat a manifest the way you'd treat any script input: only
run manifests from sources you trust, the same as you wouldn't run a
random `.sh`/`.ps1` file from an untrusted source.

## What this project does and does not do — auditable, not just claimed

Rather than asserting "this is safe," here's what's actually true of
the code as of this writing, and how to check it yourself:

- **No network calls.** Neither `scripts/branding_gen.py`,
  `scripts/prompt_builder.py`, nor `mcp_server/server.py` make any
  outbound network request. Verify: `grep -rn "requests\.\|urllib\|socket\.\|urlopen" scripts/ mcp_server/`
  returns nothing.
- **No dynamic code execution.** No `eval`, `exec`, `subprocess`,
  `os.system`, or shell invocation anywhere in this codebase. Verify:
  `grep -rn "eval(\|exec(\|subprocess\|os\.system\|shell=True" scripts/ mcp_server/`
  returns nothing.
- **No unsafe deserialization.** No `pickle`, no `yaml.load` without a
  safe loader. Only `json.loads`, which cannot execute code.
- **Output stays inside the requested output directory.**
  `branding_gen.py` builds every output path through a single
  `safe_output_path()` helper that resolves and rejects any path that
  would fall outside `output_dir` — see
  [ADR-009](docs/adr/ADR-009-output-path-containment.md), written
  after a real path-traversal issue (`appName` containing `../..`)
  was found, fixed, and proven fixed with a reproducing test.
- **`appName` is restricted and escaped.** It can't contain path
  separators or Windows-reserved filename characters (ADR-009), and
  is XML-escaped (`xml.sax.saxutils.quoteattr`) before being written
  into the `appx-manifest` target's generated fragment.
- **Decompression bombs:** Pillow's default `Image.MAX_IMAGE_PIXELS`
  limit (~89 megapixels) is never overridden or disabled in this
  codebase, so Pillow's own built-in protection against
  decompression-bomb images applies unmodified.

## Known, accepted trust boundaries (not bugs)

- **`source.image` is read as given**, with no containment check
  against `output_dir` or any allowlist — a manifest can point it at
  any file path the running process can read. This is inherent to the
  tool's job (you have to be able to say which image to use) and is
  the same trust boundary as any local tool that opens a file path
  it's told to open. Don't run manifests you didn't write or don't
  trust.
- **SVG rasterization** (optional, `cairosvg`) parses attacker-influenced
  SVG/XML content. `cairosvg` itself is a third-party dependency; keep
  it updated. This is called out as best-effort/optional in
  [ADR-003](docs/adr/ADR-003-svg-rasterization-library.md) partly for
  this reason — raster sources avoid this surface entirely.
- **The MCP server accepts `app_name`, `source_image`, and `output_dir`
  directly from whatever MCP client calls it** — the same input
  validation and containment above applies, but the server itself
  does no additional sandboxing beyond that. Don't register this MCP
  server for a client you don't trust to only send it legitimate
  branding requests.

## Verifying a release download

Each GitHub Release lists SHA256 checksums for its attached bundle
zip in the release notes. Compare before trusting a downloaded file:

```bash
sha256sum windows-application-branding-skill-*.zip
```

## No warranty

Per the [MIT License](LICENSE): this software is provided "as is",
without warranty of any kind. Being open source and covered by the
practices above is how we make that credible — not a promise beyond
what the code and tests actually demonstrate.
