#!/usr/bin/env python3
"""Prompt Builder for the Windows Application Branding Skill.

Turns a structured "brand brief" (see schema/brand_brief.schema.json)
into a deterministic English image-generation prompt. Pure function,
no network access, no external dependencies — see
docs/adr/ADR-008-image-provider-out-of-scope.md for why this
deliberately stops short of calling an image-generation API, and
docs/rfc/RFC-004-brand-architect-prompt-builder.md for the full design.

Usage:
    python prompt_builder.py <brief.json>
    (prints the prompt to stdout, or a JSON error to stderr with exit 1)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCHEMA_VERSION = 1

VALID_STYLES = {"flat", "gradient", "glassmorphism", "line-art", "minimal", "3d-render"}
VALID_BACKGROUNDS = {"transparent", "solid", "gradient"}
VALID_PLATFORMS = {"windows-desktop", "uwp", "web", "cross-platform"}
COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")

STYLE_PHRASES = {
    "flat": "a modern flat design illustration with bold solid colors and simple geometric shapes",
    "gradient": "a smooth gradient-based design with soft color transitions",
    "glassmorphism": "a glassmorphism style with frosted-glass transparency, soft shadows, and subtle highlights",
    "line-art": "a minimalist line-art illustration with thin, consistent stroke weights",
    "minimal": "an extremely minimal, single-color silhouette design",
    "3d-render": "a polished 3D rendered icon with realistic lighting and soft shadows",
}

BACKGROUND_PHRASES = {
    "transparent": "on a transparent background",
    "solid": "on a solid background",
    "gradient": "on a subtle gradient background",
}

PLATFORM_PHRASES = {
    "windows-desktop": "Optimized as a Windows desktop application icon.",
    "uwp": "Optimized as a Windows Store/UWP tile icon, with safe padding around the edges.",
    "web": "Optimized as a website favicon and PWA icon.",
    "cross-platform": "Optimized to work well as both a Windows and macOS application icon.",
}


class BriefError(ValueError):
    """A user-fixable brand brief problem. `field` names what to fix."""

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.field = field

    def to_dict(self) -> dict:
        d = {"error": str(self)}
        if self.field:
            d["field"] = self.field
        return d


def validate_brief(brief: dict) -> None:
    if not isinstance(brief, dict):
        raise BriefError("brand brief root must be a JSON object", field="$")

    if brief.get("schemaVersion") != SCHEMA_VERSION:
        raise BriefError(
            f"unsupported schemaVersion {brief.get('schemaVersion')!r}; "
            f"expected {SCHEMA_VERSION}",
            field="schemaVersion",
        )

    app_name = brief.get("appName")
    if not isinstance(app_name, str) or not app_name.strip():
        raise BriefError("appName is required and must be a non-empty string", field="appName")

    concept = brief.get("concept")
    if not isinstance(concept, str) or not concept.strip():
        raise BriefError("concept is required and must be a non-empty string", field="concept")

    style = brief.get("style", "flat")
    if style not in VALID_STYLES:
        raise BriefError(
            f"unknown style {style!r}; valid styles are {sorted(VALID_STYLES)}", field="style"
        )

    background = brief.get("background", "transparent")
    if background not in VALID_BACKGROUNDS:
        raise BriefError(
            f"unknown background {background!r}; valid values are {sorted(VALID_BACKGROUNDS)}",
            field="background",
        )

    platform = brief.get("platform", "windows-desktop")
    if platform not in VALID_PLATFORMS:
        raise BriefError(
            f"unknown platform {platform!r}; valid values are {sorted(VALID_PLATFORMS)}",
            field="platform",
        )

    primary_color = brief.get("primaryColor")
    if primary_color is not None and not COLOR_PATTERN.match(primary_color):
        raise BriefError(
            "primaryColor must be a hex color like '#0078D7'", field="primaryColor"
        )


def build_prompt(brief: dict) -> str:
    """Deterministically compose an English image-generation prompt from a brand brief."""
    validate_brief(brief)

    app_name = brief["appName"]
    concept = brief["concept"]
    style = brief.get("style", "flat")
    background = brief.get("background", "transparent")
    platform = brief.get("platform", "windows-desktop")
    primary_color = brief.get("primaryColor")

    style_phrase = STYLE_PHRASES[style]
    background_phrase = BACKGROUND_PHRASES[background]
    platform_phrase = PLATFORM_PHRASES[platform]

    color_clause = f", primary color {primary_color}" if primary_color else ""

    return (
        f'Create a premium, professional application icon for "{app_name}". '
        f"Concept: {concept}. "
        f"Render it as {style_phrase}, {background_phrase}{color_clause}. "
        f"{platform_phrase} "
        "Centered square composition, no text, no watermark, no signature, "
        "clean edges suitable for scaling from 16x16 up to 1024x1024 pixels."
    )


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(json.dumps({"error": "usage: prompt_builder.py <brief.json>"}), file=sys.stderr)
        return 1

    brief_path = Path(argv[1])
    try:
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
        prompt = build_prompt(brief)
    except BriefError as exc:
        print(json.dumps(exc.to_dict()), file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps({"prompt": prompt}, indent=2, ensure_ascii=False))
    return 0


def main_entry() -> None:
    """Entry point for the installed `branding-prompt` console script."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    main_entry()
