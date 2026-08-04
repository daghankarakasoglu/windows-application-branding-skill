"""Smoke test for mcp_server/server.py — verifies tool registration and
that generate_windows_branding round-trips through the actual MCP
call_tool path (not just as a plain Python function).

Run with: python tests/test_mcp_server.py
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp_server"))
sys.path.insert(0, str(ROOT / "scripts"))

import server  # noqa: E402
from PIL import Image  # noqa: E402

PASSED = []
FAILED = []


def check(name: str, fn) -> None:
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        FAILED.append((name, exc))
        print(f"FAIL {name}: {exc}")
    else:
        PASSED.append(name)
        print(f"ok   {name}")


def test_tools_are_registered() -> None:
    async def _check():
        tools = await server.mcp.list_tools()
        names = {t.name for t in tools}
        assert names == {
            "generate_windows_branding",
            "list_branding_targets",
            "build_branding_prompt",
        }

    asyncio.run(_check())


def test_generate_via_call_tool_round_trip() -> None:
    tmp_path = Path(tempfile.mkdtemp())
    logo_path = tmp_path / "logo.png"
    Image.new("RGBA", (256, 256), (10, 20, 30, 255)).save(logo_path)

    async def _check():
        _, structured = await server.mcp.call_tool(
            "generate_windows_branding",
            {
                "source_image": str(logo_path),
                "app_name": "McpSmokeTest",
                "output_dir": str(tmp_path / "output"),
                "targets": ["ico", "favicon"],
            },
        )
        assert structured["produced"]["ico"] == ["McpSmokeTest.ico"]
        assert (tmp_path / "output" / "McpSmokeTest.ico").is_file()

    asyncio.run(_check())


def test_invalid_target_returns_error_dict_not_exception() -> None:
    async def _check():
        _, structured = await server.mcp.call_tool(
            "generate_windows_branding",
            {
                "source_image": "does-not-matter.png",
                "app_name": "X",
                "output_dir": tempfile.mkdtemp(),
                "targets": ["bogus-target"],
            },
        )
        assert "error" in structured
        assert structured["field"] == "targets"

    asyncio.run(_check())


def test_list_branding_targets_covers_all_valid_targets() -> None:
    import branding_gen

    async def _check():
        _, structured = await server.mcp.call_tool("list_branding_targets", {})
        assert set(structured["targets"].keys()) == branding_gen.VALID_TARGETS

    asyncio.run(_check())


def test_build_branding_prompt_round_trip() -> None:
    async def _check():
        _, structured = await server.mcp.call_tool(
            "build_branding_prompt",
            {
                "app_name": "TaskFlow",
                "concept": "a checklist with a bold checkmark",
                "primary_color": "#0078D7",
            },
        )
        assert "TaskFlow" in structured["prompt"]
        assert "#0078D7" in structured["prompt"]

    asyncio.run(_check())


def test_build_branding_prompt_invalid_style_returns_error_dict() -> None:
    async def _check():
        _, structured = await server.mcp.call_tool(
            "build_branding_prompt",
            {"app_name": "X", "concept": "y", "style": "cubist"},
        )
        assert "error" in structured
        assert structured["field"] == "style"

    asyncio.run(_check())


ALL_TESTS = [
    test_tools_are_registered,
    test_generate_via_call_tool_round_trip,
    test_invalid_target_returns_error_dict_not_exception,
    test_list_branding_targets_covers_all_valid_targets,
    test_build_branding_prompt_round_trip,
    test_build_branding_prompt_invalid_style_returns_error_dict,
]


if __name__ == "__main__":
    for t in ALL_TESTS:
        check(t.__name__, t)
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        sys.exit(1)
