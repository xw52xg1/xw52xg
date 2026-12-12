#!/usr/bin/env python3
"""Build the dual-size Vintage Paper Journal wallpaper delivery.

Requires: Pillow. The script never includes reference images or source code in
the result bundle. All crops preserve the exact 43:96 aspect ratio.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import shutil
import zipfile
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SERIES = ROOT / "workflow" / "series.json"
DEFAULT_RAW = ROOT / "work" / "raw"
DEFAULT_OUT = ROOT / "deliverables" / "20261212_复古纸艺手记_复刻10张"
DEFAULT_FONT = ROOT / "assets" / "fonts" / "NotoSerifSC-Variable.ttf"
LATIN_SERIF = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
LATIN_SANS = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def solve_linear(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Solve an 8x8 system with partial-pivot Gaussian elimination."""
    n = len(vector)
    aug = [row[:] + [value] for row, value in zip(matrix, vector)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(aug[row][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ValueError("Singular perspective transform")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        divisor = aug[col][col]
        aug[col] = [value / divisor for value in aug[col]]
        for row in range(n):
            if row == col:
                continue
            factor = aug[row][col]
            aug[row] = [a - factor * b for a, b in zip(aug[row], aug[col])]
    return [aug[row][-1] for row in range(n)]


def perspective_coefficients(
    destination: Sequence[Sequence[float]], source: Sequence[Sequence[float]]
) -> list[float]:
    """Return Pillow PERSPECTIVE coefficients mapping output to input."""
    matrix: list[list[float]] = []
    vector: list[float] = []
    for (x, y), (u, v) in zip(destination, source):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        vector.extend([u, v])
    return solve_linear(matrix, vector)


def supersampled_polygon_mask(
    size: tuple[int, int], polygon: Sequence[Sequence[float]], scale: int = 4, blur: float = 0.35
) -> Image.Image:
    width, height = size
    mask = Image.new("L", (width * scale, height * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(x * scale, y * scale) for x, y in polygon], fill=255)
    mask = mask.resize(size, Image.Resampling.LANCZOS)
    return mask.filter(ImageFilter.GaussianBlur(blur)) if blur else mask


def apply_botanical_photo_patch(image: Image.Image, rule: dict) -> Image.Image:
    """Replace an unwanted photo interior using flowers from the same artwork."""
    original = image.copy()
    result = image.copy().convert("RGB")
    quad = [tuple(point) for point in rule["photo_quad"]]
    min_x = max(0, int(min(point[0] for point in quad)) - 5)
    min_y = max(0, int(min(point[1] for point in quad)) - 5)
    max_x = min(image.width, int(max(point[0] for point in quad)) + 6)
    max_y = min(image.height, int(max(point[1] for point in quad)) + 6)
    box_size = (max_x - min_x, max_y - min_y)
    local_quad = [(x - min_x, y - min_y) for x, y in quad]

    floral = original.crop(tuple(rule["floral_source_box"]))
    floral = ImageOps.fit(floral, (300, 480), method=Image.Resampling.LANCZOS, centering=(0.52, 0.48))
    floral = ImageEnhance.Color(floral).enhance(0.60)
    floral = ImageEnhance.Contrast(floral).enhance(0.88)
    floral = ImageEnhance.Brightness(floral).enhance(0.95)
    sepia = Image.new("RGB", floral.size, (145, 112, 77))
    floral = Image.blend(floral, sepia, 0.10)

    # Subtle deterministic photographic grain, matched to the surrounding card.
    rng = random.Random(20261212)
    grain_bytes = rng.randbytes(floral.width * floral.height)
    grain = Image.frombytes("L", floral.size, grain_bytes).filter(ImageFilter.GaussianBlur(0.45))
    grain_rgb = Image.merge("RGB", (grain, grain, grain))
    floral = Image.blend(floral, grain_rgb, 0.025)

    source = [(0, 0), (floral.width, 0), (floral.width, floral.height), (0, floral.height)]
    coeffs = perspective_coefficients(local_quad, source)
    warped = floral.transform(
        box_size,
        Image.Transform.PERSPECTIVE,
        coeffs,
        resample=Image.Resampling.BICUBIC,
        fillcolor=(226, 214, 190),
    )
    photo_mask = supersampled_polygon_mask(box_size, local_quad)
    result.paste(warped, (min_x, min_y), photo_mask)

    # Restore the original metal pin above the replaced photo interior.
    pin_polygon = [tuple(point) for point in rule["pin_polygon"]]
    pin_mask = supersampled_polygon_mask(image.size, pin_polygon, blur=0.5)
    result.paste(original, (0, 0), pin_mask)
    return result


def prepare_base_image(raw_path: Path, item: dict, base_size: tuple[int, int]) -> Image.Image:
    with Image.open(raw_path) as probe:
        probe.verify()
    with Image.open(raw_path) as opened:
        raw = opened.convert("RGB")
    if raw.size != (688, 1552):
        raise ValueError(f"Unexpected raw dimensions for {raw_path.name}: {raw.size}")

    rule = item["postprocess"]
    if rule["type"] == "botanical_photo_patch":
        raw = apply_botanical_photo_patch(raw, rule)
    if rule["type"] == "reframe":
        region = raw.crop(tuple(rule["box"]))
        return ImageOps.fit(region, base_size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    crop = rule.get("crop", [0, 8, 688, 1544])
    base = raw.crop(tuple(crop))
    if base.size != base_size:
        base = ImageOps.fit(base, base_size, method=Image.Resampling.LANCZOS)
    return base


@lru_cache(maxsize=64)
def cjk_font(font_path: str, size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(font_path, size=size)
    try:
        font.set_variation_by_name(weight)
    except (AttributeError, OSError, ValueError):
        pass
    return font


@lru_cache(maxsize=32)
def latin_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def centered_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, font: ImageFont.ImageFont, fill: str) -> None:
    box = draw.textbbox((0, 0), text, font=font)
    width = box[2] - box[0]
    draw.text((xy[0] - width / 2, xy[1]), text, font=font, fill=fill)


def tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.ImageFont,
    fill: str,
    tracking: float = 3.0,
) -> None:
    x, y = xy
    for character in text:
        draw.text((x, y), character, font=font, fill=fill)
        advance = draw.textlength(character, font=font)
        x += advance + tracking


def make_contact_sheet(
    rendered: list[tuple[dict, Image.Image]], series: dict, destination: Path, font_path: Path
) -> None:
    width, height = 2500, 2400
    canvas = Image.new("RGB", (width, height), "#EDE2CE")
    # Deterministic rag-paper texture.
    rng = random.Random(431096)
    noise_small = Image.frombytes("L", (625, 600), rng.randbytes(625 * 600))
    noise = noise_small.resize((width, height), Image.Resampling.BILINEAR)
    noise_rgb = Image.merge("RGB", (noise, noise, noise))
    canvas = Image.blend(canvas, noise_rgb, 0.018)
    draw = ImageDraw.Draw(canvas)
    ink = "#493529"
    muted = "#7C6855"
    rule = "#B9A183"

    tracked_text(
        draw,
        (102, 54),
        "GENSHIN FAN ART  ·  VINTAGE SCRAPBOOK SERIES",
        latin_font(str(LATIN_SANS), 20),
        muted,
        2.8,
    )
    draw.text((96, 88), series["title_zh"], font=cjk_font(str(font_path), 78, "SemiBold"), fill=ink)
    draw.text(
        (102, 184),
        "旅行剪贴 · 水彩人物 · 旧纸与植物标本",
        font=cjk_font(str(font_path), 25, "Regular"),
        fill=muted,
    )
    draw.line((102, 226, 2398, 226), fill=rule, width=2)

    # Postal cancellation motif and issue metadata.
    motif = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    md = ImageDraw.Draw(motif)
    md.ellipse((2110, 42, 2290, 210), outline=(123, 96, 72, 52), width=3)
    md.ellipse((2126, 56, 2274, 196), outline=(123, 96, 72, 40), width=2)
    for offset in range(4):
        y = 92 + offset * 24
        md.arc((2260, y - 16, 2420, y + 20), 190, 350, fill=(123, 96, 72, 46), width=3)
    canvas = Image.alpha_composite(canvas.convert("RGBA"), motif).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    draw.text((1790, 72), "VOL. 01  /  2026.12.12", font=latin_font(str(LATIN_SERIF), 24), fill=ink)
    draw.text((1790, 116), "10 WALLPAPERS  ·  43:96", font=latin_font(str(LATIN_SANS), 20), fill=muted)
    palette = ["#E8D9BE", "#9A7657", "#91A8B8", "#C78E91", "#7B8A70", "#793342"]
    for index, color in enumerate(palette):
        x = 1792 + index * 39
        draw.ellipse((x, 164, x + 23, 187), fill=color, outline="#F6EFE2", width=2)

    card_w, card_h = 424, 990
    thumb_w, thumb_h = 408, 911
    margin_x, gap_x = 98, 46
    row_y = [254, 1288]
    for index, (item, image) in enumerate(rendered):
        row, col = divmod(index, 5)
        x = margin_x + col * (card_w + gap_x)
        y = row_y[row]
        shadow = Image.new("RGBA", (card_w + 36, card_h + 36), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle((12, 12, card_w + 12, card_h + 12), radius=3, fill=(71, 48, 31, 58))
        shadow = shadow.filter(ImageFilter.GaussianBlur(9))
        canvas.paste(shadow, (x - 8, y - 4), shadow)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((x, y, x + card_w, y + card_h), fill="#F8F2E7", outline="#D4C2A6", width=1)
        thumb = image.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        canvas.paste(thumb, (x + 8, y + 8))
        draw = ImageDraw.Draw(canvas)
        centered_text(
            draw,
            (x + card_w / 2, y + 928),
            f"{item['number']}  {item['character']}",
            cjk_font(str(font_path), 26, "SemiBold"),
            ink,
        )
        centered_text(
            draw,
            (x + card_w / 2, y + 961),
            item["title"],
            cjk_font(str(font_path), 19, "Regular"),
            muted,
        )

    draw.line((102, 2310, 2398, 2310), fill=rule, width=2)
    draw.text(
        (102, 2330),
        "688 × 1536 PNG   |   2064 × 4608 JPG   |   43:96",
        font=latin_font(str(LATIN_SANS), 19),
        fill=muted,
    )
    footer = "AI 同人插画 · 非官方作品 · 高清版为 3× Lanczos 重采样"
    footer_font = cjk_font(str(font_path), 19, "Regular")
    footer_width = draw.textlength(footer, font=footer_font)
    draw.text((2398 - footer_width, 2328), footer, font=footer_font, fill=muted)
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination, "JPEG", quality=95, subsampling=0, optimize=True, progressive=True)


def file_record(path: Path, relative: Path, role: str) -> dict:
    record = {
        "file": relative.as_posix(),
        "role": role,
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
        "width": "",
        "height": "",
        "format": "",
        "ratio_check": "",
    }
    if path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            record.update(
                width=image.width,
                height=image.height,
                format=image.format,
                ratio_check="PASS" if image.width * 96 == image.height * 43 or role == "preview" else "FAIL",
            )
    return record


def write_manifests(output: Path, series: dict) -> list[dict]:
    records: list[dict] = []
    for path in sorted(output.rglob("*")):
        if not path.is_file() or path.suffix.lower() == ".zip":
            continue
        relative = path.relative_to(output)
        if path.name in {"SHA256SUMS.txt", "文件清单与校验.csv"}:
            continue
        if relative.parts[0].startswith("01_"):
            role = "base_png"
        elif relative.parts[0].startswith("02_"):
            role = "hd_jpeg"
        elif relative.parts[0].startswith("03_"):
            role = "preview"
        else:
            role = "documentation"
        records.append(file_record(path, relative, role))

    manifest_path = output / "04_制作记录" / "文件清单与校验.csv"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    sums_path = output / "04_制作记录" / "SHA256SUMS.txt"
    sums_path.write_text(
        "".join(f"{record['sha256']}  {record['file']}\n" for record in records), encoding="utf-8"
    )
    if any(record["ratio_check"] == "FAIL" for record in records):
        raise RuntimeError("Aspect-ratio validation failed")
    return records


def make_zip(output: Path, series: dict) -> Path:
    zip_path = output / f"{series['id']}_10张双尺寸_仅结果.zip"
    files = [path for path in sorted(output.rglob("*")) if path.is_file() and path != zip_path]
    forbidden = ("references/", "work/raw", "scripts/", ".b64")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            relative = path.relative_to(output).as_posix()
            if any(token in relative for token in forbidden):
                raise RuntimeError(f"Forbidden source/reference file in delivery: {relative}")
            archive.write(path, arcname=f"{output.name}/{relative}")
    with zipfile.ZipFile(zip_path) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"ZIP CRC validation failed: {bad}")
    if zip_path.stat().st_size >= 100 * 1024 * 1024:
        raise RuntimeError(f"ZIP exceeds the 100 MB Drive upload limit: {zip_path.stat().st_size}")
    return zip_path


def build(series_path: Path, raw_dir: Path, output: Path, font_path: Path) -> None:
    data = json.loads(series_path.read_text(encoding="utf-8"))
    series = data["series"]
    items = data["items"]
    if len(items) != 10:
        raise ValueError("The delivery must contain exactly 10 designs")
    base_size = tuple(series["base_size"])
    hd_size = tuple(series["hd_size"])
    base_dir = output / "01_原尺寸_688x1536"
    hd_dir = output / "02_高清_2064x4608"
    preview_dir = output / "03_预览"
    docs_dir = output / "04_制作记录"
    # Rebuild generated artwork deterministically while preserving an already
    # written process DOCX for the final manifest/ZIP pass.
    for directory in (base_dir, hd_dir, preview_dir):
        if directory.exists():
            shutil.rmtree(directory)
        directory.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    rendered: list[tuple[dict, Image.Image]] = []
    for item in items:
        raw_path = raw_dir / item["raw_file"]
        if not raw_path.exists():
            raise FileNotFoundError(raw_path)
        base = prepare_base_image(raw_path, item, base_size)
        stem = f"{series['id']}_{item['number']}-{item['character']}-{item['title']}"
        base_path = base_dir / f"{stem}_688x1536.png"
        hd_path = hd_dir / f"{stem}_2064x4608.jpg"
        base.save(base_path, "PNG", optimize=True, compress_level=9)
        hd = base.resize(hd_size, Image.Resampling.LANCZOS)
        hd.save(hd_path, "JPEG", quality=97, subsampling=0, optimize=True, progressive=True)
        rendered.append((item, base))
        print(f"Exported {item['number']} {item['character']} · {item['title']}")

    preview_path = preview_dir / f"{series['id']}_总预览10张.jpg"
    make_contact_sheet(rendered, series, preview_path, font_path)
    shutil.copy2(series_path, docs_dir / f"{series['id']}_制作参数.json")
    records = write_manifests(output, series)
    print(f"Validated {len(records)} files; preview: {preview_path}")
    doc_path = docs_dir / f"{series['id']}_全流程制作记录.docx"
    if doc_path.exists():
        zip_path = make_zip(output, series)
        print(f"ZIP: {zip_path} ({zip_path.stat().st_size / 1024 / 1024:.2f} MiB)")
    else:
        print("Process DOCX not present yet; ZIP deferred.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--series", type=Path, default=DEFAULT_SERIES)
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--font", type=Path, default=DEFAULT_FONT)
    args = parser.parse_args()
    build(args.series.resolve(), args.raw_dir.resolve(), args.output.resolve(), args.font.resolve())


if __name__ == "__main__":
    main()
