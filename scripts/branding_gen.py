#!/usr/bin/env python3
"""Reference engine for the Windows Application Branding Skill.

Usage:
    python branding_gen.py <manifest.json> <output_dir>

Reads a manifest validated against ../schema/manifest.schema.json,
loads the source image, and writes the requested branding targets
(ico / store-tiles / favicon / icns / appx-manifest) into
<output_dir>, along with a report.json listing every file produced.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import quoteattr

from PIL import Image

LANGUAGE_PATTERN = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
# Windows-reserved filename characters + control chars. appName is used
# directly in output file names — see ADR-009-output-path-containment.md.
INVALID_APP_NAME_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')

SCHEMA_VERSION = 1
VALID_TARGETS = {"ico", "store-tiles", "favicon", "appx-manifest", "icns"}
RECOMMENDED_MIN_SIZE = 512
DEFAULT_SVG_RENDER_SIZE = 1024

ICO_SIZES = [16, 32, 48, 256]
STORE_TILE_SIZES = [44, 71, 150, 310]
FAVICON_SIZES = [16, 32, 48]
ICNS_SIZES = [16, 32, 128, 256, 512]


class ManifestError(ValueError):
    """A user-fixable input problem: bad manifest, missing/unreadable source file.

    `field` is a JSON-pointer-ish path (e.g. "source.image", "targets[0]")
    identifying what to fix, so callers can surface actionable errors
    instead of a bare message.
    """

    def __init__(self, message: str, field: str | None = None) -> None:
        super().__init__(message)
        self.field = field

    def to_dict(self) -> dict:
        d = {"error": str(self)}
        if self.field:
            d["field"] = self.field
        return d


def fail(message: str, field: str | None = None) -> "NoReturn":
    print(json.dumps(ManifestError(message, field).to_dict()), file=sys.stderr)
    sys.exit(1)


def load_manifest(manifest_path: Path) -> dict:
    try:
        raw = manifest_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ManifestError(f"cannot read manifest '{manifest_path}': {exc}", field="$") from exc

    try:
        manifest = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ManifestError(f"manifest is not valid JSON: {exc}", field="$") from exc

    validate_manifest(manifest)
    return manifest


def validate_manifest(manifest: dict) -> None:
    if not isinstance(manifest, dict):
        raise ManifestError("manifest root must be a JSON object", field="$")

    if manifest.get("schemaVersion") != SCHEMA_VERSION:
        raise ManifestError(
            f"unsupported schemaVersion {manifest.get('schemaVersion')!r}; "
            f"expected {SCHEMA_VERSION}",
            field="schemaVersion",
        )

    app_name = manifest.get("appName")
    if not isinstance(app_name, str) or not app_name.strip():
        raise ManifestError(
            "appName is required and must be a non-empty string", field="appName"
        )
    # appName is used to build output file names (e.g. f"{appName}.ico").
    # '/' and '\' would let it escape output_dir (path traversal — see
    # ADR-009); the rest are characters Windows rejects in file names,
    # which would otherwise surface as an unhandled OSError deep inside
    # Pillow's save() instead of a clean, actionable error here.
    if INVALID_APP_NAME_CHARS.search(app_name):
        raise ManifestError(
            r'appName must not contain any of / \ : * ? " < > | or control characters '
            "(used directly in output file names)",
            field="appName",
        )

    source = manifest.get("source")
    if not isinstance(source, dict) or not isinstance(source.get("image"), str):
        raise ManifestError(
            "source.image is required and must be a string path", field="source.image"
        )

    svg_render_size = source.get("svgRenderSize", DEFAULT_SVG_RENDER_SIZE)
    if not isinstance(svg_render_size, int) or not (64 <= svg_render_size <= 4096):
        raise ManifestError(
            "source.svgRenderSize must be an integer between 64 and 4096",
            field="source.svgRenderSize",
        )

    targets = manifest.get("targets")
    if not isinstance(targets, list) or not targets:
        raise ManifestError(
            "targets is required and must be a non-empty array", field="targets"
        )

    unknown = sorted(set(targets) - VALID_TARGETS)
    if unknown:
        raise ManifestError(
            f"unknown target(s) {unknown}; valid targets are {sorted(VALID_TARGETS)}",
            field="targets",
        )

    if "appx-manifest" in targets and "store-tiles" not in targets:
        raise ManifestError(
            "'appx-manifest' requires 'store-tiles' to also be in targets, "
            "since the generated fragment references the Store tile files",
            field="targets",
        )

    if "language" in manifest:
        language = manifest["language"]
        if not isinstance(language, str) or not LANGUAGE_PATTERN.match(language):
            raise ManifestError(
                "language must be a BCP-47 tag like 'en-US' (xx-XX)", field="language"
            )

    options = manifest.get("options", {})
    if not isinstance(options, dict):
        raise ManifestError("options must be an object if present", field="options")

    padding = options.get("padding", 0)
    if not isinstance(padding, (int, float)) or not (0 <= padding <= 0.4):
        raise ManifestError(
            "options.padding must be a number between 0 and 0.4", field="options.padding"
        )


def rasterize_svg(image_path: Path, render_size: int) -> Image.Image:
    try:
        import cairosvg
    except ImportError as exc:
        raise ManifestError(
            "source image is an SVG but cairosvg is not installed; "
            "run: pip install -r scripts/requirements-svg.txt",
            field="source.image",
        ) from exc

    import io

    try:
        png_bytes = cairosvg.svg2png(
            url=str(image_path), output_width=render_size, output_height=render_size
        )
    except OSError as exc:
        # cairosvg imports fine but the native Cairo shared library isn't
        # found at runtime — see docs/adr/ADR-003-svg-rasterization-library.md
        raise ManifestError(
            "cairosvg is installed but the native Cairo library could not be "
            "loaded; install it via your OS package manager (e.g. libcairo2 "
            f"on Linux, 'brew install cairo' on macOS). Original error: {exc}",
            field="source.image",
        ) from exc
    except Exception as exc:
        raise ManifestError(
            f"could not rasterize SVG source '{image_path}': {exc}",
            field="source.image",
        ) from exc

    return Image.open(io.BytesIO(png_bytes))


def load_source_image(base_dir: Path, manifest: dict, warnings: list) -> Image.Image:
    image_path = (base_dir / manifest["source"]["image"]).resolve()
    if not image_path.is_file():
        raise ManifestError(f"source image not found: {image_path}", field="source.image")

    is_svg = image_path.suffix.lower() == ".svg"

    try:
        if is_svg:
            render_size = manifest["source"].get("svgRenderSize", DEFAULT_SVG_RENDER_SIZE)
            img = rasterize_svg(image_path, render_size)
        else:
            img = Image.open(image_path)
            img.load()
    except ManifestError:
        raise
    except Exception as exc:  # Pillow raises various exceptions for bad images
        raise ManifestError(
            f"could not read source image '{image_path}': {exc}", field="source.image"
        ) from exc

    if img.mode != "RGBA":
        img = img.convert("RGBA")

    if not is_svg and min(img.size) < RECOMMENDED_MIN_SIZE:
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


def safe_output_path(output_dir: Path, filename: str) -> Path:
    """Build output_dir/filename and verify it doesn't escape output_dir.

    Defense in depth alongside the appName path-separator check in
    validate_manifest(): even if some future field is used in a
    filename without that check, a resolved path outside output_dir
    is rejected here rather than silently written.
    """
    resolved_dir = output_dir.resolve()
    candidate = (output_dir / filename).resolve()
    if resolved_dir != candidate.parent:
        raise ManifestError(
            f"generated filename {filename!r} would escape the output directory",
            field="appName",
        )
    return output_dir / filename


def write_ico(img: Image.Image, out_path: Path, sizes: list[int]) -> None:
    largest = render_square(img, max(sizes))
    largest.save(out_path, format="ICO", sizes=[(s, s) for s in sizes])


def generate_ico(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    out_path = safe_output_path(output_dir, f"{app_name}.ico")
    write_ico(img, out_path, ICO_SIZES)
    produced["ico"] = [str(out_path.relative_to(output_dir))]


def generate_store_tiles(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    files = []
    for size in STORE_TILE_SIZES:
        out_path = safe_output_path(output_dir, f"{app_name}-tile-{size}.png")
        render_square(img, size).save(out_path, format="PNG")
        files.append(str(out_path.relative_to(output_dir)))
    produced["store-tiles"] = files


def generate_favicon(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    files = []
    for size in FAVICON_SIZES:
        out_path = safe_output_path(output_dir, f"favicon-{size}.png")
        render_square(img, size).save(out_path, format="PNG")
        files.append(str(out_path.relative_to(output_dir)))

    ico_path = safe_output_path(output_dir, "favicon.ico")
    write_ico(img, ico_path, FAVICON_SIZES)
    files.append(str(ico_path.relative_to(output_dir)))
    produced["favicon"] = files


def generate_icns(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    out_path = safe_output_path(output_dir, f"{app_name}.icns")
    largest = render_square(img, max(ICNS_SIZES))
    largest.save(out_path, format="ICNS", sizes=[(s, s) for s in ICNS_SIZES])
    produced["icns"] = [str(out_path.relative_to(output_dir))]


def generate_appx_manifest(img: Image.Image, app_name: str, output_dir: Path, produced: dict) -> None:
    # Requires store-tiles to have already run — enforced in validate_manifest
    # and in TARGET_ORDER below. See docs/rfc/RFC-002-appx-manifest-fragment.md.
    # quoteattr() both escapes XML special characters and wraps the value
    # in quotes, so appName can't break out of the attribute or inject markup.
    name_attr = quoteattr(app_name)
    tile = lambda size: quoteattr(f"Assets\\{app_name}-tile-{size}.png")  # noqa: E731
    fragment = f"""<uap:VisualElements
    DisplayName={name_attr}
    Square150x150Logo={tile(150)}
    Square44x44Logo={tile(44)}
    Description={name_attr}
    BackgroundColor="transparent">
  <uap:DefaultTile Wide310x150Logo={tile(310)} Square71x71Logo={tile(71)} />
</uap:VisualElements>
"""
    out_path = safe_output_path(output_dir, f"{app_name}.VisualElements.xml")
    out_path.write_text(fragment, encoding="utf-8")
    produced["appx-manifest"] = [str(out_path.relative_to(output_dir))]


TARGET_GENERATORS = {
    "ico": generate_ico,
    "store-tiles": generate_store_tiles,
    "favicon": generate_favicon,
    "icns": generate_icns,
    "appx-manifest": generate_appx_manifest,
}

# appx-manifest reads produced["store-tiles"] indirectly (via the file
# names it references), so store-tiles must run first regardless of the
# order targets were listed in the manifest.
TARGET_ORDER = ["store-tiles", "ico", "favicon", "icns", "appx-manifest"]


def run_manifest(manifest: dict, base_dir: Path, output_dir: Path) -> dict:
    """Generate branding assets for an already-loaded, already-validated-on-call manifest.

    `base_dir` is what `source.image` is resolved relative to. This is
    the programmatic entry point used by both `run()` (CLI/file-based)
    and the MCP server (in-memory manifest, no manifest.json on disk).
    """
    validate_manifest(manifest)

    warnings: list[str] = []
    img = load_source_image(base_dir, manifest, warnings)
    img = apply_padding(img, manifest.get("options", {}))

    output_dir.mkdir(parents=True, exist_ok=True)

    produced: dict = {}
    app_name = manifest["appName"]
    requested = set(manifest["targets"])
    for target in TARGET_ORDER:
        if target in requested:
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


def run(manifest_path: Path, output_dir: Path) -> dict:
    manifest = load_manifest(manifest_path)
    return run_manifest(manifest, manifest_path.parent, output_dir)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        fail("usage: branding_gen.py <manifest.json> <output_dir>")

    manifest_path = Path(argv[1])
    output_dir = Path(argv[2])

    try:
        report = run(manifest_path, output_dir)
    except ManifestError as exc:
        print(json.dumps(exc.to_dict()), file=sys.stderr)
        return 1

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cli() -> None:
    """Entry point for the installed `branding-gen` console script."""
    sys.exit(main(sys.argv))


if __name__ == "__main__":
    cli()
