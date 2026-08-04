"""Consistency checks for skill/localization/*.json.

en-US.json is the canonical key set (RFC-003) — every other locale
file must have exactly the same keys, and every value must be a
non-empty string. Run with: python tests/test_localization.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALIZATION_DIR = ROOT / "skill" / "localization"
LOCALE_FILENAME_PATTERN = re.compile(r"^[a-z]{2}-[A-Z]{2}\.json$")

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


def _locale_files() -> dict[str, dict]:
    files = sorted(LOCALIZATION_DIR.glob("*.json"))
    assert files, f"no locale files found in {LOCALIZATION_DIR}"
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in files}


def test_canonical_locale_exists() -> None:
    assert (LOCALIZATION_DIR / "en-US.json").is_file()


def test_locale_filenames_are_bcp47() -> None:
    for f in LOCALIZATION_DIR.glob("*.json"):
        assert LOCALE_FILENAME_PATTERN.match(f.name), f"bad locale filename: {f.name}"


def test_all_locales_have_the_canonical_key_set() -> None:
    locales = _locale_files()
    canonical_keys = set(locales["en-US"].keys())
    assert canonical_keys, "en-US.json has no keys"

    for name, data in locales.items():
        assert set(data.keys()) == canonical_keys, (
            f"{name}.json key set differs from en-US.json: "
            f"missing={canonical_keys - set(data.keys())}, "
            f"extra={set(data.keys()) - canonical_keys}"
        )


def test_all_values_are_non_empty_strings() -> None:
    for name, data in _locale_files().items():
        for key, value in data.items():
            assert isinstance(value, str) and value.strip(), (
                f"{name}.json[{key!r}] must be a non-empty string"
            )


def test_placeholder_keys_use_matching_placeholders_across_locales() -> None:
    # Any key using {placeholder} syntax must use the *same* placeholder
    # name in every locale (RFC-003) — an agent substitutes it verbatim.
    placeholder_re = re.compile(r"\{(\w+)\}")
    locales = _locale_files()
    en_placeholders = {
        key: set(placeholder_re.findall(value)) for key, value in locales["en-US"].items()
    }

    for name, data in locales.items():
        for key, expected in en_placeholders.items():
            if not expected:
                continue
            actual = set(placeholder_re.findall(data[key]))
            assert actual == expected, (
                f"{name}.json[{key!r}] placeholders {actual} != en-US {expected}"
            )


ALL_TESTS = [
    test_canonical_locale_exists,
    test_locale_filenames_are_bcp47,
    test_all_locales_have_the_canonical_key_set,
    test_all_values_are_non_empty_strings,
    test_placeholder_keys_use_matching_placeholders_across_locales,
]


if __name__ == "__main__":
    for t in ALL_TESTS:
        check(t.__name__, t)
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        sys.exit(1)
