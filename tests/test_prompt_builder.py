"""Smoke tests for scripts/prompt_builder.py.

Run with: python tests/test_prompt_builder.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import prompt_builder  # noqa: E402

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


def _base_brief(**overrides) -> dict:
    brief = {
        "schemaVersion": 1,
        "appName": "TaskFlow",
        "concept": "a checklist with a bold checkmark",
    }
    brief.update(overrides)
    return brief


def test_minimal_brief_produces_a_prompt() -> None:
    prompt = prompt_builder.build_prompt(_base_brief())
    assert "TaskFlow" in prompt
    assert "a checklist with a bold checkmark" in prompt
    assert "flat design" in prompt  # default style
    assert "transparent background" in prompt  # default background
    assert "Windows desktop application icon" in prompt  # default platform
    assert "no text, no watermark" in prompt


def test_prompt_is_deterministic() -> None:
    brief = _base_brief(style="glassmorphism", primaryColor="#0078D7")
    assert prompt_builder.build_prompt(brief) == prompt_builder.build_prompt(brief)


def test_every_style_produces_distinct_output() -> None:
    prompts = {
        style: prompt_builder.build_prompt(_base_brief(style=style))
        for style in prompt_builder.VALID_STYLES
    }
    assert len(set(prompts.values())) == len(prompt_builder.VALID_STYLES)


def test_every_platform_produces_distinct_output() -> None:
    prompts = {
        platform: prompt_builder.build_prompt(_base_brief(platform=platform))
        for platform in prompt_builder.VALID_PLATFORMS
    }
    assert len(set(prompts.values())) == len(prompt_builder.VALID_PLATFORMS)


def test_primary_color_appears_in_prompt_when_given() -> None:
    prompt = prompt_builder.build_prompt(_base_brief(primaryColor="#0078D7"))
    assert "#0078D7" in prompt


def test_primary_color_omitted_when_not_given() -> None:
    prompt = prompt_builder.build_prompt(_base_brief())
    assert "primary color" not in prompt


def test_uwp_platform_mentions_safe_padding() -> None:
    prompt = prompt_builder.build_prompt(_base_brief(platform="uwp"))
    assert "safe padding" in prompt


def _expect_brief_error(brief: dict, expected_field: str) -> None:
    try:
        prompt_builder.validate_brief(brief)
    except prompt_builder.BriefError as exc:
        assert exc.field == expected_field, f"expected field={expected_field!r}, got {exc.field!r}"
        return
    raise AssertionError("expected BriefError, none was raised")


def test_missing_app_name_is_rejected() -> None:
    brief = _base_brief()
    del brief["appName"]
    _expect_brief_error(brief, "appName")


def test_empty_concept_is_rejected() -> None:
    _expect_brief_error(_base_brief(concept=""), "concept")


def test_unknown_style_is_rejected() -> None:
    _expect_brief_error(_base_brief(style="cubist"), "style")


def test_unknown_background_is_rejected() -> None:
    _expect_brief_error(_base_brief(background="rainbow"), "background")


def test_unknown_platform_is_rejected() -> None:
    _expect_brief_error(_base_brief(platform="fridge"), "platform")


def test_malformed_primary_color_is_rejected() -> None:
    _expect_brief_error(_base_brief(primaryColor="blue"), "primaryColor")


def test_wrong_schema_version_is_rejected() -> None:
    _expect_brief_error(_base_brief(schemaVersion=2), "schemaVersion")


ALL_TESTS = [
    test_minimal_brief_produces_a_prompt,
    test_prompt_is_deterministic,
    test_every_style_produces_distinct_output,
    test_every_platform_produces_distinct_output,
    test_primary_color_appears_in_prompt_when_given,
    test_primary_color_omitted_when_not_given,
    test_uwp_platform_mentions_safe_padding,
    test_missing_app_name_is_rejected,
    test_empty_concept_is_rejected,
    test_unknown_style_is_rejected,
    test_unknown_background_is_rejected,
    test_unknown_platform_is_rejected,
    test_malformed_primary_color_is_rejected,
    test_wrong_schema_version_is_rejected,
]


if __name__ == "__main__":
    for t in ALL_TESTS:
        check(t.__name__, t)
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        sys.exit(1)
