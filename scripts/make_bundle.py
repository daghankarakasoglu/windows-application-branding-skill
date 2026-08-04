#!/usr/bin/env python3
"""Build a self-contained zip bundle of this skill for agents that can't
clone the GitHub repo directly (e.g. a ChatGPT Custom GPT's Knowledge
files, or any sandbox with no internet access).

Includes exactly what skill/SKILL.md's relative links point to, so the
bundle is internally consistent when extracted preserving structure.

Usage:
    python scripts/make_bundle.py [output_dir]
    (writes windows-application-branding-skill-<version>-bundle.zip)
"""
from __future__ import annotations

import hashlib
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INCLUDE = [
    "skill/SKILL.md",
    "skill/localization",
    "schema/manifest.schema.json",
    "schema/brand_brief.schema.json",
    "scripts/branding_gen.py",
    "scripts/prompt_builder.py",
    "scripts/requirements.txt",
    "scripts/requirements-svg.txt",
    "mcp_server/server.py",
    "mcp_server/requirements.txt",
    "integrations",
    "docs/adr",
    "docs/rfc",
    "ARCHITECTURE.md",
    "LICENSE",
]

BUNDLE_README = """\
# Windows Application Branding Skill — standalone bundle

A self-contained copy of the skill for agents that can't clone the
GitHub repo directly (e.g. a ChatGPT Custom GPT's Knowledge files, or
any sandbox without internet access).

## Setup (ChatGPT Custom GPT / Advanced Data Analysis)

1. Upload every file in this bundle as Knowledge, **keeping the folder
   structure** (skill/, schema/, scripts/, docs/) — the instructions
   reference each other by relative path.
2. Enable Python code execution (Code Interpreter).
3. Set custom instructions to: "Read skill/SKILL.md and follow it for
   any Windows/macOS/web application branding or icon request."

## Setup (any agent with a shell, no MCP)

Extract this zip anywhere and point the agent at `skill/SKILL.md` —
same as using the full repo, just without git history/tests/examples.

## Setup (MCP-capable agents — VS Code/Copilot, Codex CLI, ZCode,
## Claude Code, and other MCP clients)

This bundle includes `mcp_server/server.py` and ready-made config
snippets under `integrations/<agent>/` for the most common clients.
Each `integrations/<agent>/README.md` has the exact steps for that
client. See `integrations/README.md` for the full list and which ones
are confirmed against that client's own documentation vs. best-effort.

## Full project

Source, tests, and examples (not included in this minimal bundle) are
at:
https://github.com/daghankarakasoglu/windows-application-branding-skill
"""


def read_version() -> str:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'version\s*=\s*"([^"]+)"', pyproject)
    if not match:
        raise RuntimeError("could not find version in pyproject.toml")
    return match.group(1)


def main(argv: list[str]) -> int:
    output_dir = Path(argv[1]) if len(argv) > 1 else ROOT
    version = read_version()
    bundle_name = f"windows-application-branding-skill-{version}-bundle"

    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp) / bundle_name
        staging.mkdir()

        for rel_path in INCLUDE:
            src = ROOT / rel_path
            dst = staging / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)

        (staging / "BUNDLE_README.md").write_text(BUNDLE_README, encoding="utf-8")

        zip_path = output_dir / f"{bundle_name}.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for file in sorted(staging.rglob("*")):
                if file.is_file():
                    zf.write(file, file.relative_to(staging.parent))

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    checksum_path = zip_path.with_suffix(".zip.sha256")
    checksum_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")

    print(f"Wrote {zip_path} ({zip_path.stat().st_size} bytes)")
    print(f"SHA256: {digest}")
    print(f"Wrote {checksum_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
