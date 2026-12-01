"""Process approved client transformation photos into web, social and ad assets.

Reads originals from the private archive (never modifies it) using the crop manifest
`transformations.json`, applies a natural, identical treatment to each before/after pair,
and writes:

  <web_out>/<id>-{before,after}-{w}.{avif,webp,jpg}   responsive web images (commit-safe)
  <web_out>/<id>-pair-1600.{avif,webp,jpg}            side-by-side composite for cards
  <export_out>/<id>/feed-1080x1350.jpg                Instagram/Facebook feed (4:5)
  <export_out>/<id>/story-1080x1920.jpg               Stories/Reels cover (9:16)
  <export_out>/<id>/ad-1200x628.jpg                   link-ad landscape with CTA
  <export_out>/contact-sheet.jpg                      QA overview of every crop

Authenticity rules (docs/MEDIA_INVENTORY.md): crops/padding only (no stretching), global
tone/colour corrections only (no local retouching, no reshaping, no generative fill).

Usage:
  python -I scripts/media/process_transformations.py <zip> <web_out> <export_out>
"""

import io
import json
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "transformations.json").read_text(encoding="utf-8"))

BG = (13, 13, 13)  # --lumora-bg
SURFACE = (18, 18, 18)
LIME = (205, 255, 0)  # --lumora-accent
WHITE = (255, 255, 255)
MUTED = (182, 182, 182)
FONT_DISPLAY = "C:/Windows/Fonts/impact.ttf"  # condensed display face for labels
FONT_UI = "C:/Windows/Fonts/arialbd.ttf"
WEB_WIDTHS = (480, 800, 1200)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def read_archive(zip_path: Path) -> dict[str, Image.Image]:
    images: dict[str, Image.Image] = {}
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            name = info.filename
            if not info.flag_bits & 0x800:
                try:
                    name = name.encode("cp437").decode("utf-8")
                except UnicodeError:
                    pass
            images[name] = Image.open(io.BytesIO(archive.read(info))).convert("RGB")
    return images


def treat(img: Image.Image) -> Image.Image:
    """Natural, global corrections only. The same function is applied to every panel."""
    # 1. Gentle grey-world white balance (50% strength) to neutralise colour casts.
    means = ImageStat.Stat(img).mean
    grey = sum(means) / 3
    gains = [1 + 0.5 * (grey / m - 1) if m else 1 for m in means]
    channels = [ch.point(lambda v, g=g: min(255, round(v * g))) for ch, g in zip(img.split(), gains, strict=True)]
    img = Image.merge("RGB", channels)
    # 2. Exposure/contrast: clip only the extreme 0.5% of tones.
    img = ImageOps.autocontrast(img, cutoff=0.5)
    # 3. Unified premium grade: slightly reduced saturation for a consistent gallery look.
    img = Image.blend(ImageOps.grayscale(img).convert("RGB"), img, 0.9)
    # 4. Mild sharpening (no smoothing, so skin and texture stay authentic).
    return img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=3))


def fit(img: Image.Image, size: tuple[int, int], fill: tuple[int, int, int] = SURFACE) -> Image.Image:
    """Scale to fit inside `size` without cropping or distortion; pad with brand surface."""
    copy = img.copy()
    copy.thumbnail(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, fill)
    canvas.paste(copy, ((size[0] - copy.width) // 2, (size[1] - copy.height) // 2))
    return canvas


def label(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, *, accent: bool, scale: float = 1) -> None:
    f = font(FONT_DISPLAY, round(30 * scale))
    pad_x, pad_y = round(14 * scale), round(6 * scale)
    w = draw.textlength(text, font=f)
    x, y = xy
    box = (x, y, x + w + 2 * pad_x, y + f.size + 2 * pad_y)
    draw.rounded_rectangle(box, radius=round(6 * scale), fill=LIME if accent else BG,
                           outline=None if accent else (60, 60, 60))
    draw.text((x + pad_x, y + pad_y - round(2 * scale)), text, font=f, fill=BG if accent else WHITE)


def wordmark(draw: ImageDraw.ImageDraw, xy: tuple[int, int], size: int) -> None:
    f = font(FONT_DISPLAY, size)
    x, y = xy
    draw.text((x, y), "LUMOR", font=f, fill=WHITE)
    draw.text((x + draw.textlength("LUMOR", font=f), y), "A", font=f, fill=LIME)


def pair_canvas(before: Image.Image, after: Image.Image, size: tuple[int, int], *, gap: int, scale: float) -> Image.Image:
    w, h = size
    panel = ((w - gap) // 2, h)
    canvas = Image.new("RGB", size, BG)
    canvas.paste(fit(before, panel), (0, 0))
    canvas.paste(fit(after, panel), (panel[0] + gap, 0))
    draw = ImageDraw.Draw(canvas)
    m = round(18 * scale)
    label(draw, (m, h - round(64 * scale)), "BEFORE", accent=False, scale=scale)
    label(draw, (panel[0] + gap + m, h - round(64 * scale)), "AFTER", accent=True, scale=scale)
    return canvas


def save_web(img: Image.Image, base: Path, widths: tuple[int, ...]) -> list[Path]:
    out = []
    for w in widths:
        if w > img.width * 1.05:  # never upscale beyond the source
            continue
        h = round(img.height * w / img.width)
        resized = img.resize((w, h), Image.Resampling.LANCZOS)
        formats = [("avif", {"quality": 60}), ("webp", {"quality": 80, "method": 6})]
        if w == 800:  # one JPEG fallback size is enough for legacy browsers
            formats.append(("jpg", {"quality": 82, "optimize": True, "progressive": True}))
        for ext, kwargs in formats:
            path = base.with_name(f"{base.name}-{w}.{ext}")
            resized.save(path, **kwargs)  # metadata is not carried over
            out.append(path)
    return out


def main(zip_path: Path, web_out: Path, export_out: Path) -> None:
    web_out.mkdir(parents=True, exist_ok=True)
    export_out.mkdir(parents=True, exist_ok=True)
    originals = read_archive(zip_path)
    sheet_tiles: list[Image.Image] = []
    report = []

    for pair in MANIFEST["pairs"]:
        src = originals[pair["source"]]
        before = treat(src.crop(tuple(pair["before"])))
        after = treat(src.crop(tuple(pair["after"])))
        pid = pair["id"]

        files = save_web(before, web_out / f"{pid}-before", WEB_WIDTHS)
        files += save_web(after, web_out / f"{pid}-after", WEB_WIDTHS)
        composite = pair_canvas(before, after, (1600, 1000), gap=8, scale=1.0)
        for ext, kw in (("avif", {"quality": 60}), ("webp", {"quality": 80, "method": 6}),
                        ("jpg", {"quality": 82, "optimize": True, "progressive": True})):
            p = web_out / f"{pid}-pair-1600.{ext}"
            composite.save(p, **kw)
            files.append(p)

        out = export_out / pid
        out.mkdir(exist_ok=True)
        # Feed 4:5: pair on top, brand strip at the bottom.
        feed = Image.new("RGB", (1080, 1350), BG)
        feed.paste(pair_canvas(before, after, (1080, 1180), gap=6, scale=0.9), (0, 0))
        d = ImageDraw.Draw(feed)
        wordmark(d, (40, 1210), 56)
        d.text((40, 1285), "PERSONAL TRAINING, AT YOUR PLACE.", font=font(FONT_UI, 26), fill=MUTED)
        feed.save(out / "feed-1080x1350.jpg", quality=88, optimize=True, progressive=True)
        # Story 9:16: stacked before/after.
        story = Image.new("RGB", (1080, 1920), BG)
        story.paste(fit(before, (1080, 820)), (0, 120))
        story.paste(fit(after, (1080, 820)), (0, 950))
        d = ImageDraw.Draw(story)
        label(d, (40, 860), "BEFORE", accent=False, scale=1.2)
        label(d, (40, 1690), "AFTER", accent=True, scale=1.2)
        wordmark(d, (40, 30), 64)
        d.text((40, 1800), "PERSONAL TRAINING, AT YOUR PLACE.", font=font(FONT_UI, 30), fill=WHITE)
        story.save(out / "story-1080x1920.jpg", quality=88, optimize=True, progressive=True)
        # Link ad 1.91:1 with CTA (no performance claims).
        ad = Image.new("RGB", (1200, 628), BG)
        ad.paste(pair_canvas(before, after, (620, 628), gap=4, scale=0.6), (0, 0))
        d = ImageDraw.Draw(ad)
        wordmark(d, (660, 60), 72)
        d.text((660, 160), "PERSONAL TRAINING,\nAT YOUR PLACE.", font=font(FONT_DISPLAY, 54), fill=WHITE, spacing=6)
        d.text((660, 330), "One-on-one sessions at home, in your\nresidential gym or outdoors. UAE-wide.",
               font=font(FONT_UI, 24), fill=MUTED, spacing=8)
        d.rounded_rectangle((660, 470, 960, 540), radius=10, fill=LIME)
        d.text((688, 487), "BOOK A SESSION", font=font(FONT_DISPLAY, 34), fill=BG)
        ad.save(out / "ad-1200x628.jpg", quality=88, optimize=True, progressive=True)

        sheet_tiles.append(pair_canvas(before, after, (800, 500), gap=4, scale=0.5))
        report.append((pid, before.size, after.size, len(files)))

    cols = 2
    rows = (len(sheet_tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 800, rows * 500), BG)
    for i, tile in enumerate(sheet_tiles):
        sheet.paste(tile, ((i % cols) * 800, (i // cols) * 500))
    sheet.save(export_out / "contact-sheet.jpg", quality=85)

    for pid, b, a, n in report:
        print(f"{pid}: before {b[0]}x{b[1]}, after {a[0]}x{a[1]}, {n} web files")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
