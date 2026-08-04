#!/usr/bin/env python3
"""MCP server for the Windows Application Branding Skill.

Exposes branding_gen.py's generation engine as an MCP tool so any
MCP-aware AI agent (Claude Code, Claude Desktop, and other MCP clients)
can discover and call it directly, without reading skill/SKILL.md or
shelling out to a script. See docs/adr/ADR-004-mcp-server-for-discovery.md.

Run standalone:
    python mcp_server/server.py

Or register with an MCP client (e.g. Claude Code's `claude mcp add`)
pointing at this file.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import branding_gen  # noqa: E402
from mcp.server.fastmcp import FastMCP  # noqa: E402

mcp = FastMCP(
    name="windows-application-branding",
    instructions=(
        "Turn a source image into a complete Windows application branding "
        "asset set. Call generate_windows_branding with a source image path, "
        "app name, and target list. See list_branding_targets for what each "
        "target produces."
    ),
)


@mcp.tool()
def list_branding_targets() -> dict[str, Any]:
    """List available branding targets and what each one produces."""
    return {
        "targets": {
            "ico": "A single multi-resolution .ico (16/32/48/256px) for a desktop app icon.",
            "store-tiles": "Windows Store tile PNGs at 44/71/150/310px.",
            "favicon": "favicon-{16,32,48}.png plus a favicon.ico, for web apps/PWAs.",
            "icns": "A multi-resolution macOS .icns (16/32/128/256/512px).",
            "appx-manifest": (
                "A <uap:VisualElements> XML fragment referencing the store-tiles "
                "output, for a UWP/MSIX Package.appxmanifest. Requires "
                "'store-tiles' to also be requested."
            ),
        },
        "notes": [
            "Set 'sourceImage' to a PNG/JPEG, or an SVG (best-effort; requires "
            "the optional cairosvg dependency and the native Cairo library).",
            "appName is used for output file naming.",
        ],
    }


@mcp.tool()
def generate_windows_branding(
    source_image: str,
    app_name: str,
    output_dir: str,
    targets: list[str],
    background: str = "transparent",
    padding: float = 0.0,
    svg_render_size: int = 1024,
    language: str = "en-US",
) -> dict[str, Any]:
    """Generate Windows/macOS/web branding assets from a source image.

    Args:
        source_image: Path to the source PNG/JPEG/SVG image.
        app_name: Application name, used for output file naming.
        output_dir: Directory to write generated assets into (created if missing).
        targets: One or more of "ico", "store-tiles", "favicon", "icns",
            "appx-manifest". "appx-manifest" requires "store-tiles" also present.
        background: "transparent" or a hex color, used when padding requires a fill.
        padding: Fractional padding (0-0.4) added around the source image.
        svg_render_size: Rasterization size (px) if source_image is an SVG.
        language: BCP-47 tag (e.g. "tr-TR") recording what language you're
            talking to the user in — see skill/localization/. Does not affect
            generated files; the engine is language-independent.

    Returns:
        A report dict: {appName, schemaVersion, produced: {target: [files]}, warnings: [...]}.
        On invalid input, returns {"error": ..., "field": ...} instead of raising,
        so the calling agent can react to the message rather than a traceback.
    """
    manifest = {
        "schemaVersion": 1,
        "appName": app_name,
        "source": {"image": source_image, "svgRenderSize": svg_render_size},
        "targets": targets,
        "options": {"background": background, "padding": padding},
        "language": language,
    }

    try:
        return branding_gen.run_manifest(
            manifest, base_dir=Path.cwd(), output_dir=Path(output_dir)
        )
    except branding_gen.ManifestError as exc:
        return exc.to_dict()


if __name__ == "__main__":
    mcp.run()
