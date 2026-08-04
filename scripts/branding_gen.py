#!/usr/bin/env python3
"""Reference engine for the Windows Application Branding Skill.

Usage:
    python branding_gen.py <manifest.json> <output_dir>

Reads a manifest validated against ../schema/manifest.schema.json,
loads the source image, and writes the requested Windows branding
targets (ico / store-tiles / favicon) into <output_dir>, along with a
report.json listing every file produced.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

SCHEMA_VERSION = 1
VALID_TARGETS = {"ico", "store-tiles", "favicon"}
RECOMMENDED_MIN_SIZE = 512

ICO_SIZES = [16, 32, 48, 256]
STORE_TILE_SIZES = [44, 71, 150, 310]
FAVICON_SIZES = [16, 32, 48]


class ManifestError(ValueError):
    pass


def fail(message: str) -> "NoReturn":
    print(json.dumps({"error": message}), file=sys.stderr)
    sys.exit(1)


def load_manifest(manifest_path: Path) -> dict:
    try:
        raw = manifest_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ManifestError(f"cannot read manifest '{manifest_path}': {exc}") from exc

    try:
        manifest = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ManifestError(f"manifest is not valid JSON: {exc}") from exc

    validate_manifest(manifest)
    return manifest


def validate_manifest(manifest: dict) -> None:
    if not isinstance(manifest, dict):
        raise ManifestError("manifest root must be a JSON object")

    if manifest.get("schemaVersion") != SCHEMA_VERSION:
        raise ManifestError(
            f"unsupported schemaVersion {manifest.get('schemaVersion')!r}; "
            f"expected {SCHEMA_VERSION}"
        )

    app_name = manifest.get("appName")
    if not isinstance(app_name, str) or not app_name.strip():
        raise ManifestError("appName is required and must be a non-empty string")

    source = manifest.get("source")
    if not isinstance(source, dict) or not isinstance(source.get("image"), str):
        raise ManifestError("source.image is required and must be a string path")

    targets = manifest.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ManifestError("targets is required and must be a non-empty array")

    unknown = sorted(set(targets) - VALID_TARGETS)
    if unknown:
        raise ManifestError(
            f"unknown target(s) {unknown}; valid targets are {sorted(VALID_TARGETS)}"
        )

    options = manifest.get("options", {})
    if not isinstance(options, dict):
        raise ManifestError("options must be an object if present")

    padding = options.get("padding", 0)
    if not isinstance(padding, (int, float)) or not (0 <= padding <= 0.4):
        raise ManifestError("options.padding must be a number between 0 and 0.4")


def load_source_image(manifest_path: Path, manifest: dict, warnings: list) -> Image.Image:
    image_path = (manifest_path.parent / manifest["source"]["image"]).resolve()
    if not image_path.is_file():
        raise ManifestError(f"source image not found: {image_path}")

    try:
        img = Image.open(image_path)
        img.load()
    except Exception as exc:  # Pillow raises various exceptions for bad images
        raise ManifestError(f"could not read source image '{image_path}': {exc}") from exc

    if img.mode != "RGBA":
        img = img.convert("RGBA")

    if min(img.size) < RECOMMENDED_MIN_SIZE:
        warnings.append(
            f"source image is {img.size[0]}x{img.size[1]}px; "
            f"{RECOMMENDED_MIN_SIZE}x{RECOMMENDED_MIN_SIZE}px or larger is recommended "
            "for crisp results at all output sizes"
        )

    return img


def apply_padding(img: Image.Image, options: dict) -> Image.Image:
    padding = options.get("padding", 0)
    if not padding:
        return img

    background = options.get("background", "transparent")
    w, h = img.size
    pad_px = int(round(max(w, h) * padding))
    canvas_size = max(w, h) + pad_px * 2

    fill = (0, 0, 0, 0) if background == "transparent" else background
    canvas = Image.new("RGBA", (canvas_size, canvas_size), fill)
    offset = ((canvas_size - w) // 2, (canvas_size - h) // 2)
    canvas.paste(img, offset, img)
    return canvas


def render_square(img: Image.Image, size: int) -> Image.Image:
    square = img
    if square.width != square.height:
        side = max(square.size)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(square, ((side - square.width) // 2, (side - square.height) // 2), square)
        square = canvas
    return square.resize((size, size), Image.LANCZOS)


def write_ico(img: Image.Image, out_path: Path, sizes: list[int]) -> None:
    largest = render_square(img, max(sizes))
    largest.save(out_path, format="ICO", sizes=[(s, s) for s in sizes])


def generate_ico(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    out_path = output_dir / f"{app_name}.ico"
    write_ico(img, out_path, ICO_SIZES)
    produced["ico"] = [str(out_path.relative_to(output_dir))]


def generate_store_tiles(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    files = []
    for size in STORE_TILE_SIZES:
        out_path = output_dir / f"{app_name}-tile-{size}.png"
        render_square(img, size).save(out_path, format="PNG")
        files.append(str(out_path.relative_to(output_dir)))
    produced["store-tiles"] = files


def generate_favicon(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    files = []
    for size in FAVICON_SIZES:
        out_path = output_dir / f"favicon-{size}.png"
        render_square(img, size).save(out_path, format="PNG")
        files.append(str(out_path.relative_to(output_dir)))

    ico_path = output_dir / "favicon.ico"
    write_ico(img, ico_path, FAVICON_SIZES)
    files.append(str(ico_path.relative_to(output_dir)))
    produced["favicon"] = files


TARGET_GENERATORS = {
    "ico": generate_ico,
    "store-tiles": generate_store_tiles,
    "favicon": generate_favicon,
}


def run(manifest_path: Path, output_dir: Path) -> dict:
    warnings: list[str] = []
    manifest = load_manifest(manifest_path)
    img = load_source_image(manifest_path, manifest, warnings)
    img = apply_padding(img, manifest.get("options", {}))

    output_dir.mkdir(parents=True, exist_ok=True)

    produced: dict = {}
    app_name = manifest["appName"]
    for target in manifest["targets"]:
        TARGET_GENERATORS[target](img, app_name, output_dir, produced)

    report = {
        "appName": app_name,
        "schemaVersion": manifest["schemaVersion"],
        "produced": produced,
        "warnings": warnings,
    }
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        fail("usage: branding_gen.py <manifest.json> <output_dir>")

    manifest_path = Path(argv[1])
    output_dir = Path(argv[2])

    try:
        report = run(manifest_path, output_dir)
    except ManifestError as exc:
        fail(str(exc))
        return 1  # unreachable, fail() exits

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
