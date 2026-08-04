# Changelog

All notable changes to this project are documented here. Format loosely
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this
project does not yet follow strict SemVer pre-1.0.

## [Unreleased]

## [0.7.1] - Security fixes: path traversal, XML injection

### Fixed

- **Path traversal via `appName` (confirmed exploitable, now fixed).**
  A manifest with `"appName": "../../evil-escaped"` wrote a file two
  directories above the requested `output_dir` — reproduced,
  confirmed, then fixed. `appName` may no longer contain `\ / : * ? "
  < > |` or control characters (path separators, plus the rest of
  Windows' reserved filename characters — the latter also fixes an
  unhandled `OSError` crash that a `"` in `appName` triggered deep
  inside Pillow's `save()`). A new `safe_output_path()` helper adds a
  second, independent containment check so every output file write
  is verified to stay inside `output_dir`, not just relying on input
  validation. See
  [ADR-009](docs/adr/ADR-009-output-path-containment.md).
- **XML injection into the `appx-manifest` fragment.** `appName` was
  interpolated unescaped into XML attribute values; a `"` could break
  out of the attribute. Now uses `xml.sax.saxutils.quoteattr()` for
  every attribute built from `appName`.
- 6 new tests covering both fixes, including an end-to-end test that
  confirms the traversal payload no longer writes outside
  `output_dir` and an XML-parses-successfully check on the escaped
  fragment. 33 tests in `test_branding_gen.py`, 58 total across the repo.
- `schema/manifest.schema.json`'s `appName` field now has a `pattern`
  documenting the same restriction (informational; the Python
  validator is the actual enforcement).

### Added

- `SECURITY.md` rewritten with an explicit, checkable trust model:
  what the codebase does and doesn't do (no network calls, no
  `eval`/`exec`/`subprocess`, no unsafe deserialization — each with
  the exact `grep` command to verify it yourself), known accepted
  trust boundaries (`source.image` is read as given; SVG parsing is a
  third-party dependency's attack surface), and a release-verification
  section.
- `scripts/make_bundle.py` now writes a `.sha256` checksum file
  alongside the bundle zip.

## [0.7.0] - Per-agent integration templates

### Added

- `integrations/`: ready-made, verified MCP config for Claude Code,
  VS Code/GitHub Copilot Chat, Codex CLI, and ZCode (z.ai) — each
  checked against that client's own official documentation, not
  guessed. Claude Code's is additionally verified by actually
  registering and connecting the server during development.
- `integrations/README.md` documents confidence level per client and
  explicitly notes Antigravity is not covered: its MCP config format
  couldn't be verified against current official docs, and a wrong
  config is worse than none.
- `scripts/make_bundle.py` now includes `mcp_server/` and
  `integrations/` in the standalone zip, so agents using the bundle
  can also register the MCP server, not just the file-based
  `SKILL.md` path. Verified end-to-end: extracted the rebuilt bundle
  in isolation and ran the MCP server's actual tool-call path
  (`build_branding_prompt`) from inside it, invoked the same way a
  real MCP client would (`python .../mcp_server/server.py`).
- `README.md`: per-agent setup table linking to `integrations/`.

## [0.6.2] - Standalone bundle for git-less agents

### Added

- `scripts/make_bundle.py`: builds a self-contained zip
  (`skill/`, `schema/`, `scripts/`, `docs/adr/`, `docs/rfc/`,
  `ARCHITECTURE.md`, `LICENSE`, plus a `BUNDLE_README.md`) for agents
  that can't clone the repo directly — e.g. a ChatGPT Custom GPT's
  Knowledge files, or any sandbox without internet access. Verified
  by extracting it in isolation and running both
  `scripts/branding_gen.py` and `scripts/prompt_builder.py` from
  inside, with nothing else from the repo present.
- Documented in `README.md` and `WORKFLOW.md`: regenerate and attach
  to the GitHub Release after each tag.

## [0.6.1] - Fix broken MCP install, add CI

### Fixed

- **`mcp_server/requirements.txt` and the `mcp` optional-dependency
  group had no upper bound on `mcp`.** A fresh install pulled `mcp`
  2.0.0, which removed `mcp.server.fastmcp` (the module
  `mcp_server/server.py` imports) — the MCP server was completely
  broken on any install done after `mcp` 2.0.0's release. Verified by
  actually installing into a clean virtualenv (not relying on the
  already-installed version on the dev machine, which predated 2.0.0
  and masked this). Pinned to `mcp>=1.2.0,<2.0.0`; re-verified working
  in a clean venv.

### Added

- `.github/workflows/test.yml`: runs all four test files across
  Ubuntu/Windows/macOS and Python 3.10/3.13 on every push/PR to
  `main`, plus a build job that builds the package, runs `twine
  check`, and verifies the installed CLI entry points actually work
  from a clean venv — the same class of bug this release fixes would
  now be caught automatically instead of only by manual testing.
- `examples/brief.json`: a `brand_brief` fixture, used by CI's
  install-check step and available as a documented example.

## [0.6.0] - Brand Architect / Prompt Builder pipeline

### Added

- `docs/rfc/RFC-004-brand-architect-prompt-builder.md` — design for
  turning a structured "brand brief" into an English image-generation
  prompt.
- `docs/adr/ADR-008-image-provider-out-of-scope.md` — this repo
  composes the prompt but never calls an image-generation API itself;
  that stays the calling agent's responsibility (no provider
  lock-in, no credentials held by this project).
- `schema/brand_brief.schema.json` + `scripts/prompt_builder.py`:
  pure, dependency-free, deterministic `build_prompt(brief) -> str`.
  14 new tests (`tests/test_prompt_builder.py`).
- MCP tool `build_branding_prompt`, alongside the existing
  `generate_windows_branding` / `list_branding_targets`. 2 new MCP
  tests. 50 tests total across the repo.
- `skill/SKILL.md`: new "If the user has no source image yet" section
  documenting the full pipeline, including that the calling agent
  must translate the user's own-language concept into English itself
  before calling the Prompt Builder.
- `ARCHITECTURE.md`: documents `prompt_builder.py` as a component and
  clarifies the "Generating the source artwork itself" non-goal now
  that prompt composition (but not image generation) is in scope.

## [0.5.0] - Localization layer

### Added

- `docs/adr/ADR-005-repository-language.md` — English, always, for
  the repository itself (codifies existing practice).
- `docs/adr/ADR-006-localization-layer.md` +
  `docs/rfc/RFC-003-localization-file-format.md` —
  `skill/localization/*.json`, per-locale UI strings an agent uses
  when talking to a human user. Ships with `en-US`, `tr-TR`, `de-DE`,
  `fr-FR`.
- `docs/adr/ADR-007-prompt-language.md` — AI image-generation prompts
  are always English, regardless of the user's language. Recorded
  ahead of the (not-yet-built) pipeline that will need it, so the
  decision doesn't get made by accident later.
- `language` field on the manifest schema (optional, BCP-47, default
  `en-US`). Validated for format; ignored by the engine — asset
  generation stays language-independent.
- `tests/test_localization.py`: 5 tests verifying every locale file
  matches `en-US.json`'s key set and placeholder usage exactly.
- `ARCHITECTURE.md` and `skill/SKILL.md` updated to document the
  localization layer and how it differs from repository language and
  prompt language.
- `ROADMAP.md`: added v0.6 (Brand Architect / Prompt Builder
  pipeline) as explicitly not-started future scope, requiring its own
  RFC before implementation.

## [0.4.0] - Discoverability

### Added

- `mcp_server/server.py`: MCP server exposing `generate_windows_branding`
  and `list_branding_targets` as native tools to any MCP-aware agent.
  See `docs/adr/ADR-004-mcp-server-for-discovery.md`.
- `branding_gen.run_manifest(manifest, base_dir, output_dir)`: new
  programmatic entry point taking an in-memory manifest dict (no
  manifest.json file needed). `run()` is now a thin wrapper over it.
- 4 new MCP server smoke tests (27 total across both test files),
  exercising the actual `call_tool` path, not just the underlying
  Python function.
- GitHub repo description and discoverability topics
  (`claude-skill`, `mcp`, `ai-agent-skill`, `windows`, etc.).

### Changed

- `README.md`: documents MCP registration as the primary path for
  MCP-aware agents, `skill/SKILL.md` as the fallback for agents
  without MCP support.

## [0.3.0] - Toolkit-adjacent features

### Added

- `appx-manifest` target: generates `<appName>.VisualElements.xml`, a
  `<uap:VisualElements>` fragment wired to the `store-tiles` output.
  Requires `store-tiles` also in `targets` (validated, clear error if
  missing). See `docs/rfc/RFC-002-appx-manifest-fragment.md`.
- `icns` target: `<appName>.icns`, a multi-resolution macOS icon
  (16/32/128/256/512px) via Pillow's native ICNS writer.
- Target execution now runs in a fixed dependency-safe order
  (`store-tiles` before `appx-manifest`) regardless of the order
  they're listed in the manifest's `targets` array.
- `pyproject.toml`: `pip install .` now provides a `branding-gen`
  console command. Direct invocation
  (`python scripts/branding_gen.py ...`) is unchanged and still needs
  no install — this is additive, for human/non-agent use.
- 4 new tests (icns output, appx-manifest dependency validation,
  fragment content, and out-of-order target execution) — 23 total.

## [0.2.0] - Hardening

### Added

- SVG source support via `cairosvg` (optional, best-effort — see
  `docs/adr/ADR-003-svg-rasterization-library.md`), plus
  `source.svgRenderSize` manifest field.
- `scripts/requirements-svg.txt` for the optional SVG dependency.
- Structured `ManifestError` with a `field` path on every validation
  error, surfaced in both the Python API and the CLI's JSON stderr
  output.
- 19 smoke tests covering every target category, edge sizes (tiny
  source, exact minimum-recommended size, non-square input, RGB→RGBA
  conversion, padding), SVG rasterization, and every validation error
  path.
- `examples/manifests/{desktop-app,uwp-app,pwa-app}.json` — worked
  examples for the three most common Windows app types, with a
  README explaining the target/option choices for each.

## [0.1.0] - Foundation Release

### Added

- Governance docs (README, VISION, ARCHITECTURE, ROADMAP, WORKFLOW,
  CONTRIBUTING, CODE_OF_CONDUCT, LICENSE, SECURITY).
- `docs/adr/ADR-001` — agent-agnostic skill format decision.
- `docs/adr/ADR-002` — Python + Pillow as the core engine.
- `docs/rfc/RFC-001` — manifest schema proposal.
- `schema/manifest.schema.json` v1.
- `skill/SKILL.md` — agent-facing instruction surface.
- `scripts/branding_gen.py` — reference engine: generates a
  multi-resolution `.ico`, Windows Store tile PNGs, and a favicon set
  from a source image.
- `examples/` and `tests/` smoke-test fixtures.
