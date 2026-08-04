"""Smoke test for scripts/branding_gen.py.

Run with: python -m pytest tests/  (or plain: python tests/test_branding_gen.py)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import branding_gen  # noqa: E402
from PIL import Image  # noqa: E402


def _write_source_image(path: Path, size: int = 256) -> None:
    img = Image.new("RGBA", (size, size), (10, 20, 30, 255))
    img.save(path)


def test_full_manifest_produces_all_targets(tmp_path: Path = None) -> None:
    tmp_path = tmp_path or Path(tempfile.mkdtemp())
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    _write_source_image(input_dir / "logo.png")

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "schemaVersion": 1,
                "appName": "TestApp",
                "source": {"image": "input/logo.png"},
                "targets": ["ico", "store-tiles", "favicon"],
            }
        ),
        encoding="utf-8",
    )

    output_dir = tmp_path / "output"
    report = branding_gen.run(manifest_path, output_dir)

    assert (output_dir / "TestApp.ico").is_file()
    assert (output_dir / "TestApp-tile-310.png").is_file()
    assert (output_dir / "favicon.ico").is_file()
    assert report["produced"]["ico"] == ["TestApp.ico"]
    assert "warnings" in report

    with Image.open(output_dir / "TestApp.ico") as ico:
        assert (256, 256) in ico.info["sizes"]


def test_unknown_target_is_rejected() -> None:
    try:
        branding_gen.validate_manifest(
            {
                "schemaVersion": 1,
                "appName": "X",
                "source": {"image": "logo.png"},
                "targets": ["not-a-real-target"],
            }
        )
    except branding_gen.ManifestError:
        return
    raise AssertionError("expected ManifestError for unknown target")


def test_missing_schema_version_is_rejected() -> None:
    try:
        branding_gen.validate_manifest(
            {
                "appName": "X",
                "source": {"image": "logo.png"},
                "targets": ["ico"],
            }
        )
    except branding_gen.ManifestError:
        return
    raise AssertionError("expected ManifestError for missing schemaVersion")


if __name__ == "__main__":
    test_full_manifest_produces_all_targets()
    test_unknown_target_is_rejected()
    test_missing_schema_version_is_rejected()
    print("all smoke tests passed")
