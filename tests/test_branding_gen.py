"""Smoke tests for scripts/branding_gen.py.

Run with: python tests/test_branding_gen.py
(or: python -m pytest tests/ if pytest is available)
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

PASSED = []
FAILED = []


def check(name: str, fn) -> None:
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 - test harness, want to report any failure
        FAILED.append((name, exc))
        print(f"FAIL {name}: {exc}")
    else:
        PASSED.append(name)
        print(f"ok   {name}")


def _write_source_image(path: Path, size: int = 256, mode: str = "RGBA") -> None:
    img = Image.new(mode, (size, size), (10, 20, 30, 255) if mode == "RGBA" else (10, 20, 30))
    img.save(path)


def _tmp() -> Path:
    return Path(tempfile.mkdtemp())


def _base_manifest(**overrides) -> dict:
    manifest = {
        "schemaVersion": 1,
        "appName": "TestApp",
        "source": {"image": "input/logo.png"},
        "targets": ["ico", "store-tiles", "favicon"],
    }
    manifest.update(overrides)
    return manifest


def _run(tmp_path: Path, manifest: dict, image_size: int = 256, mode: str = "RGBA") -> dict:
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    _write_source_image(input_dir / "logo.png", size=image_size, mode=mode)

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return branding_gen.run(manifest_path, tmp_path / "output")


# ---------------------------------------------------------------------------
# Happy paths: each target category individually and combined
# ---------------------------------------------------------------------------

def test_ico_target_produces_all_sizes() -> None:
    tmp_path = _tmp()
    report = _run(tmp_path, _base_manifest(targets=["ico"]))
    ico_path = tmp_path / "output" / "TestApp.ico"
    assert ico_path.is_file()
    with Image.open(ico_path) as ico:
        assert set(ico.info["sizes"]) == {(s, s) for s in branding_gen.ICO_SIZES}
    assert report["produced"] == {"ico": ["TestApp.ico"]}


def test_store_tiles_target_produces_all_sizes() -> None:
    tmp_path = _tmp()
    _run(tmp_path, _base_manifest(targets=["store-tiles"]))
    for size in branding_gen.STORE_TILE_SIZES:
        path = tmp_path / "output" / f"TestApp-tile-{size}.png"
        assert path.is_file(), f"missing tile {size}"
        with Image.open(path) as img:
            assert img.size == (size, size)


def test_favicon_target_produces_pngs_and_ico() -> None:
    tmp_path = _tmp()
    _run(tmp_path, _base_manifest(targets=["favicon"]))
    for size in branding_gen.FAVICON_SIZES:
        assert (tmp_path / "output" / f"favicon-{size}.png").is_file()
    with Image.open(tmp_path / "output" / "favicon.ico") as ico:
        assert set(ico.info["sizes"]) == {(s, s) for s in branding_gen.FAVICON_SIZES}


def test_all_targets_combined() -> None:
    tmp_path = _tmp()
    report = _run(tmp_path, _base_manifest(), image_size=branding_gen.RECOMMENDED_MIN_SIZE)
    assert set(report["produced"].keys()) == {"ico", "store-tiles", "favicon"}
    assert report["warnings"] == []


# ---------------------------------------------------------------------------
# Edge sizes / input shapes
# ---------------------------------------------------------------------------

def test_small_source_image_emits_warning() -> None:
    tmp_path = _tmp()
    report = _run(tmp_path, _base_manifest(targets=["favicon"]), image_size=64)
    assert any("recommended" in w for w in report["warnings"])


def test_exactly_minimum_recommended_size_has_no_warning() -> None:
    tmp_path = _tmp()
    report = _run(
        tmp_path, _base_manifest(targets=["favicon"]),
        image_size=branding_gen.RECOMMENDED_MIN_SIZE,
    )
    assert report["warnings"] == []


def test_non_square_source_is_padded_to_square() -> None:
    tmp_path = _tmp()
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (800, 400), (1, 2, 3, 255)).save(input_dir / "logo.png")
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(_base_manifest(targets=["ico"])), encoding="utf-8")
    branding_gen.run(manifest_path, tmp_path / "output")
    with Image.open(tmp_path / "output" / "TestApp.ico") as ico:
        assert (256, 256) in ico.info["sizes"]


def test_rgb_source_is_converted_to_rgba() -> None:
    tmp_path = _tmp()
    _run(tmp_path, _base_manifest(targets=["favicon"]), mode="RGB")
    with Image.open(tmp_path / "output" / "favicon-32.png") as img:
        assert img.mode == "RGBA"


def test_padding_option_grows_canvas() -> None:
    tmp_path = _tmp()
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    _write_source_image(input_dir / "logo.png", size=200)
    manifest = _base_manifest(targets=["favicon"], options={"padding": 0.2, "background": "#FFFFFF"})
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    branding_gen.run(manifest_path, tmp_path / "output")
    # Just verifying it runs and produces correctly-sized output despite padding.
    with Image.open(tmp_path / "output" / "favicon-48.png") as img:
        assert img.size == (48, 48)


def test_icns_target_produces_all_sizes() -> None:
    tmp_path = _tmp()
    _run(tmp_path, _base_manifest(targets=["icns"]))
    icns_path = tmp_path / "output" / "TestApp.icns"
    assert icns_path.is_file()
    with Image.open(icns_path) as icns:
        # Pillow reports ICNS sizes as (w, h, scale) triples, unlike ICO's (w, h) pairs.
        produced_wh = {(w, h) for (w, h, *_rest) in icns.info["sizes"]}
        assert produced_wh >= {(s, s) for s in branding_gen.ICNS_SIZES}


def test_appx_manifest_requires_store_tiles_in_targets() -> None:
    try:
        branding_gen.validate_manifest(_base_manifest(targets=["appx-manifest"]))
    except branding_gen.ManifestError as exc:
        assert exc.field == "targets"
        return
    raise AssertionError("expected ManifestError when appx-manifest is requested alone")


def test_appx_manifest_generates_fragment_referencing_tiles() -> None:
    tmp_path = _tmp()
    _run(tmp_path, _base_manifest(targets=["appx-manifest", "store-tiles"]))
    fragment_path = tmp_path / "output" / "TestApp.VisualElements.xml"
    assert fragment_path.is_file()
    fragment = fragment_path.read_text(encoding="utf-8")
    assert "TestApp-tile-150.png" in fragment
    assert "TestApp-tile-44.png" in fragment
    assert "uap:VisualElements" in fragment


def test_appx_manifest_runs_after_store_tiles_regardless_of_target_order() -> None:
    tmp_path = _tmp()
    # appx-manifest listed *before* store-tiles in the manifest — engine
    # must still generate store-tiles first so the fragment is valid.
    report = _run(tmp_path, _base_manifest(targets=["appx-manifest", "store-tiles"]))
    assert set(report["produced"].keys()) == {"appx-manifest", "store-tiles"}
    for size in branding_gen.STORE_TILE_SIZES:
        assert (tmp_path / "output" / f"TestApp-tile-{size}.png").is_file()


def test_svg_source_rasterizes_when_cairosvg_available() -> None:
    try:
        import cairosvg  # noqa: F401
    except ImportError:
        print("skip (cairosvg not installed)")
        return

    tmp_path = _tmp()
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    (input_dir / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        '<circle cx="50" cy="50" r="45" fill="#0078D7"/></svg>',
        encoding="utf-8",
    )
    manifest = _base_manifest(
        targets=["favicon"], source={"image": "input/logo.svg", "svgRenderSize": 256}
    )
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    report = branding_gen.run(manifest_path, tmp_path / "output")
    assert (tmp_path / "output" / "favicon-32.png").is_file()
    # SVG sources should never trigger the raster "too small" warning.
    assert report["warnings"] == []


# ---------------------------------------------------------------------------
# Validation errors — each should raise ManifestError with a field path
# ---------------------------------------------------------------------------

def _expect_manifest_error(manifest: dict, expected_field: str) -> None:
    try:
        branding_gen.validate_manifest(manifest)
    except branding_gen.ManifestError as exc:
        assert exc.field == expected_field, f"expected field={expected_field!r}, got {exc.field!r}"
        return
    raise AssertionError("expected ManifestError, none was raised")


def test_unknown_target_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(targets=["not-a-real-target"]), "targets")


def test_missing_schema_version_is_rejected() -> None:
    manifest = _base_manifest()
    del manifest["schemaVersion"]
    _expect_manifest_error(manifest, "schemaVersion")


def test_wrong_schema_version_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(schemaVersion=2), "schemaVersion")


def test_empty_app_name_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(appName="   "), "appName")


def test_path_traversal_app_name_is_rejected() -> None:
    # ADR-009: appName is used directly in output file names; without this
    # check "../../evil" would write outside output_dir entirely.
    _expect_manifest_error(_base_manifest(appName="../../evil-escaped"), "appName")
    _expect_manifest_error(_base_manifest(appName="..\\..\\evil-escaped"), "appName")


def test_windows_reserved_chars_in_app_name_are_rejected() -> None:
    for bad_char in '\\/:*?"<>|':
        _expect_manifest_error(_base_manifest(appName=f"evil{bad_char}name"), "appName")


def test_path_traversal_app_name_does_not_escape_output_dir() -> None:
    # End-to-end: confirm nothing is written outside output_dir even if
    # validate_manifest's check were somehow bypassed (defense in depth
    # via safe_output_path()).
    tmp_path = _tmp()
    manifest = _base_manifest(appName="../../evil-escaped", targets=["ico"])
    manifest_path = tmp_path / "manifest.json"
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    _write_source_image(input_dir / "logo.png")
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    output_dir = tmp_path / "output"
    try:
        branding_gen.run(manifest_path, output_dir)
    except branding_gen.ManifestError as exc:
        assert exc.field == "appName"
    else:
        raise AssertionError("expected ManifestError, traversal was not blocked")

    escaped_file = tmp_path / "evil-escaped.ico"
    assert not escaped_file.exists(), "path traversal wrote outside output_dir"


def test_appx_manifest_escapes_special_characters_in_app_name() -> None:
    # '<', '>', '"' are already rejected at the appName-validation layer
    # (they're Windows-reserved filename chars too, see ADR-009), so the
    # only XML-special character that can still reach the fragment is '&'
    # — this test confirms it's escaped rather than corrupting the XML.
    tmp_path = _tmp()
    manifest = _base_manifest(
        appName="O'Brien & Sons", targets=["store-tiles", "appx-manifest"]
    )
    manifest_path = tmp_path / "manifest.json"
    input_dir = tmp_path / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    _write_source_image(input_dir / "logo.png")
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    output_dir = tmp_path / "output"
    report = branding_gen.run(manifest_path, output_dir)
    fragment_path = output_dir / report["produced"]["appx-manifest"][0]
    fragment = fragment_path.read_text(encoding="utf-8")

    assert "&amp;" in fragment
    assert 'O\'Brien & Sons"' not in fragment  # raw '&' must not appear unescaped

    # Well-formed XML: parse it wrapped in a synthetic root declaring the
    # 'uap' namespace, since the fragment itself intentionally doesn't
    # (RFC-002: it's meant to be pasted into an existing manifest that
    # already declares that namespace, not parsed standalone).
    import xml.etree.ElementTree as ET

    wrapped = f'<root xmlns:uap="urn:test">{fragment}</root>'
    ET.fromstring(wrapped)


def test_missing_source_image_field_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(source={}), "source.image")


def test_empty_targets_array_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(targets=[]), "targets")


def test_padding_out_of_range_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(options={"padding": 0.9}), "options.padding")


def test_svg_render_size_out_of_range_is_rejected() -> None:
    _expect_manifest_error(
        _base_manifest(source={"image": "x.svg", "svgRenderSize": 10}),
        "source.svgRenderSize",
    )


def test_valid_language_tag_is_accepted() -> None:
    # Should not raise.
    branding_gen.validate_manifest(_base_manifest(language="tr-TR"))


def test_malformed_language_tag_is_rejected() -> None:
    _expect_manifest_error(_base_manifest(language="turkish"), "language")


def test_nonexistent_source_file_raises_clean_error() -> None:
    tmp_path = _tmp()
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(_base_manifest(source={"image": "does-not-exist.png"})), encoding="utf-8"
    )
    try:
        branding_gen.run(manifest_path, tmp_path / "output")
    except branding_gen.ManifestError as exc:
        assert exc.field == "source.image"
        return
    raise AssertionError("expected ManifestError for missing source file")


ALL_TESTS = [
    test_ico_target_produces_all_sizes,
    test_store_tiles_target_produces_all_sizes,
    test_favicon_target_produces_pngs_and_ico,
    test_all_targets_combined,
    test_small_source_image_emits_warning,
    test_exactly_minimum_recommended_size_has_no_warning,
    test_non_square_source_is_padded_to_square,
    test_rgb_source_is_converted_to_rgba,
    test_padding_option_grows_canvas,
    test_icns_target_produces_all_sizes,
    test_appx_manifest_requires_store_tiles_in_targets,
    test_appx_manifest_generates_fragment_referencing_tiles,
    test_appx_manifest_runs_after_store_tiles_regardless_of_target_order,
    test_svg_source_rasterizes_when_cairosvg_available,
    test_unknown_target_is_rejected,
    test_missing_schema_version_is_rejected,
    test_wrong_schema_version_is_rejected,
    test_empty_app_name_is_rejected,
    test_path_traversal_app_name_is_rejected,
    test_windows_reserved_chars_in_app_name_are_rejected,
    test_path_traversal_app_name_does_not_escape_output_dir,
    test_appx_manifest_escapes_special_characters_in_app_name,
    test_missing_source_image_field_is_rejected,
    test_empty_targets_array_is_rejected,
    test_padding_out_of_range_is_rejected,
    test_svg_render_size_out_of_range_is_rejected,
    test_valid_language_tag_is_accepted,
    test_malformed_language_tag_is_rejected,
    test_nonexistent_source_file_raises_clean_error,
]


if __name__ == "__main__":
    for t in ALL_TESTS:
        check(t.__name__, t)
    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        sys.exit(1)
