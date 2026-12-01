"""Render the Lumora marketing video from approved stills + motion typography.

No video footage was supplied, so this is a motion edit of real client photos (labelled as
such on screen). It never presents stills as training footage. Frames are drawn with Pillow
using the website's own fonts/colours and piped to ffmpeg.

Usage:
  python -I scripts/media/render_video.py <ffmpeg.exe> <images_dir> <music.wav> <out_dir> <frontend/node_modules>

Writes (out_dir): lumora-main-1080p.mp4, lumora-vertical-1080x1920.mp4,
lumora-ad-15s-vertical.mp4, lumora-ad-15s-landscape.mp4, lumora-web-720p.mp4,
lumora-web-720p.webm, lumora-poster-1280x720.jpg, lumora-captions.en.vtt
"""

import math
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 25
BG = (13, 13, 13)
SURFACE = (18, 18, 18)
LIME = (205, 255, 0)
WHITE = (255, 255, 255)
MUTED = (182, 182, 182)

PAIRS = ["t1", "t3", "t4", "t8", "t2"]  # strongest, highest-resolution pairs first
TAGLINE = "PERSONAL TRAINING, AT YOUR PLACE."
WHATSAPP = "WhatsApp +971 55 161 2360"


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 4  # ease-out-quart


def fade(t: float, start: float, dur: float) -> float:
    return ease((t - start) / dur)


class Fonts:
    def __init__(self, node_modules: Path) -> None:
        # The website's own self-hosted fonts, so video and site typography match exactly.
        self.display_path = str(node_modules / "@fontsource/anton/files/anton-latin-400-normal.woff2")
        self.ui_path = str(node_modules / "@fontsource-variable/inter/files/inter-latin-wght-normal.woff2")
        self._cache: dict[tuple[str, int, int], ImageFont.FreeTypeFont] = {}

    def display(self, size: int) -> ImageFont.FreeTypeFont:
        return self._get(self.display_path, size, 400)

    def ui(self, size: int, weight: int = 600) -> ImageFont.FreeTypeFont:
        return self._get(self.ui_path, size, weight)

    def _get(self, path: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
        key = (path, size, weight)
        if key not in self._cache:
            f = ImageFont.truetype(path, size)
            if path == self.ui_path:
                f.set_variation_by_axes([weight])
            self._cache[key] = f
        return self._cache[key]


@dataclass
class Ctx:
    w: int
    h: int
    fonts: Fonts
    pairs: dict[str, tuple[Image.Image, Image.Image]]

    @property
    def portrait(self) -> bool:
        return self.h > self.w

    def s(self, v: float) -> int:  # scale relative to the short edge (1080)
        return round(v * min(self.w, self.h) / 1080)


def text_center(d: ImageDraw.ImageDraw, ctx: Ctx, y: int, text: str, font: ImageFont.FreeTypeFont,
                fill: tuple[int, ...], alpha: float = 1.0, dy: float = 0) -> None:
    w = d.textlength(text, font=font)
    col = tuple(round(BG[i] + (fill[i] - BG[i]) * alpha) for i in range(3))
    d.text(((ctx.w - w) / 2, y + dy), text, font=font, fill=col)


def wordmark(d: ImageDraw.ImageDraw, ctx: Ctx, y: int, size: int, alpha: float = 1.0) -> None:
    f = ctx.fonts.display(size)
    w1, w2 = d.textlength("LUMOR", font=f), d.textlength("A", font=f)
    x = (ctx.w - w1 - w2) / 2

    def mix(c: tuple[int, int, int]) -> tuple[int, int, int]:
        return (round(BG[0] + (c[0] - BG[0]) * alpha), round(BG[1] + (c[1] - BG[1]) * alpha),
                round(BG[2] + (c[2] - BG[2]) * alpha))

    d.text((x, y), "LUMOR", font=f, fill=mix(WHITE))
    d.text((x + w1, y), "A", font=f, fill=mix(LIME))


def chip(d: ImageDraw.ImageDraw, ctx: Ctx, xy: tuple[int, int], text: str, accent: bool) -> None:
    f = ctx.fonts.display(ctx.s(34))
    px, py = ctx.s(16), ctx.s(6)
    w = d.textlength(text, font=f)
    x, y = xy
    d.rounded_rectangle((x, y, x + w + 2 * px, y + f.size + 2 * py), radius=ctx.s(8),
                        fill=LIME if accent else BG, outline=None if accent else (70, 70, 70), width=2)
    d.text((x + px, y + py - ctx.s(3)), text, font=f, fill=BG if accent else WHITE)


# ---------------------------------------------------------------------------------- scenes
def scene_intro(ctx: Ctx, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (ctx.w, ctx.h), BG)
    d = ImageDraw.Draw(img)
    cy = ctx.h // 2
    line = ease(t / 0.9) * ctx.s(520)
    d.rectangle((ctx.w / 2 - line / 2, cy + ctx.s(70), ctx.w / 2 + line / 2, cy + ctx.s(74)), fill=LIME)
    a = fade(t, 0.3, 0.8)
    wordmark(d, ctx, cy - ctx.s(120) + round((1 - a) * ctx.s(30)), ctx.s(150), a)
    b = fade(t, 1.0, 0.8)
    text_center(d, ctx, cy + ctx.s(100), "ELITE FITNESS & LIFESTYLE", ctx.fonts.ui(ctx.s(30), 600), MUTED, b)
    out = fade(t, dur - 0.4, 0.4)
    return Image.blend(img, Image.new("RGB", img.size, BG), out) if out > 0 else img


def scene_tagline(ctx: Ctx, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (ctx.w, ctx.h), BG)
    d = ImageDraw.Draw(img)
    size = ctx.s(118 if ctx.portrait else 150)
    f = ctx.fonts.display(size)
    lines = [("PERSONAL TRAINING,", WHITE, 0.0), ("AT YOUR PLACE.", LIME, 0.45)]
    total_h = len(lines) * size * 1.05
    y0 = (ctx.h - total_h) / 2
    for i, (txt, col, delay) in enumerate(lines):
        a = fade(t, delay, 0.6)
        text_center(d, ctx, round(y0 + i * size * 1.05), txt, f, col, a, dy=(1 - a) * ctx.s(40))
    sub = fade(t, 1.2, 0.6)
    text_center(d, ctx, round(y0 + total_h + ctx.s(60)), "Mobile • Doorstep • Wellness", ctx.fonts.ui(ctx.s(32), 500), MUTED, sub)
    return img


def scene_pair(pid: str, caption: str) -> Callable[[Ctx, float, float], Image.Image]:
    def draw(ctx: Ctx, t: float, dur: float) -> Image.Image:
        before, after = ctx.pairs[pid]
        # Background: darkened, blurred copy of the same photo (no new content introduced).
        bg_src = (after if t > dur / 2 else before).copy()
        bg_src.thumbnail((ctx.w // 6, ctx.h // 6))
        bg = bg_src.resize((ctx.w, ctx.h)).filter(ImageFilter.GaussianBlur(ctx.s(12)))
        img = Image.blend(bg, Image.new("RGB", bg.size, BG), 0.72)

        frame_h = round(ctx.h * (0.70 if ctx.portrait else 0.82))
        frame_w = round(frame_h * 0.62)
        fx, fy = (ctx.w - frame_w) // 2, round((ctx.h - frame_h) * (0.42 if ctx.portrait else 0.5))
        zoom = 1.0 + 0.05 * (t / dur)  # slow push-in

        def panel(src: Image.Image) -> Image.Image:
            canvas = Image.new("RGB", (frame_w, frame_h), SURFACE)
            sc = min(frame_w / src.width, frame_h / src.height) * zoom
            r = src.resize((round(src.width * sc), round(src.height * sc)), Image.Resampling.LANCZOS)
            canvas.paste(r, ((frame_w - r.width) // 2, (frame_h - r.height) // 2))
            return canvas

        reveal = ease((t - dur * 0.42) / (dur * 0.18))  # wipe from before to after
        pb, pa = panel(before), panel(after)
        cut = round(frame_w * reveal)
        if cut > 0:
            pb.paste(pa.crop((0, 0, cut, frame_h)), (0, 0))
        img.paste(pb, (fx, fy))
        d = ImageDraw.Draw(img)
        if 0 < cut < frame_w:
            d.rectangle((fx + cut - ctx.s(3), fy, fx + cut + ctx.s(3), fy + frame_h), fill=LIME)
        chip(d, ctx, (fx + ctx.s(20), fy + frame_h - ctx.s(76)), "AFTER" if reveal > 0.5 else "BEFORE", accent=reveal > 0.5)

        cap_a = fade(t, 0.2, 0.5)
        cap_y = fy + frame_h + ctx.s(36) if ctx.portrait else fy - ctx.s(10)
        if ctx.portrait:
            text_center(d, ctx, cap_y, caption, ctx.fonts.display(ctx.s(64)), WHITE, cap_a)
            text_center(d, ctx, cap_y + ctx.s(86), "Real client photos, shared with permission",
                        ctx.fonts.ui(ctx.s(28), 500), MUTED, cap_a)
        else:
            f = ctx.fonts.display(ctx.s(70))
            x = fx + frame_w + ctx.s(60)
            d.text((x, ctx.h // 2 - ctx.s(80)), caption, font=f, fill=WHITE)
            d.text((x, ctx.h // 2 + ctx.s(10)), "Real client photos,\nshared with permission",
                   font=ctx.fonts.ui(ctx.s(28), 500), fill=MUTED, spacing=ctx.s(8))
        return img

    return draw


def scene_values(ctx: Ctx, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (ctx.w, ctx.h), BG)
    d = ImageDraw.Draw(img)
    items = ["ONE-ON-ONE COACHING", "AT HOME • RESIDENTIAL GYM • OUTDOORS", "ACROSS THE UAE"]
    size = ctx.s(70 if ctx.portrait else 76)
    if ctx.portrait:
        items = ["ONE-ON-ONE", "COACHING", "AT HOME, YOUR", "RESIDENTIAL GYM", "OR OUTDOORS", "ACROSS THE UAE"]
    f = ctx.fonts.display(size)
    y0 = (ctx.h - len(items) * size * 1.25) / 2
    for i, txt in enumerate(items):
        a = fade(t, 0.15 + i * 0.35, 0.5)
        col = LIME if (i % 2 == 0 and not ctx.portrait) or (ctx.portrait and i in (0, 2, 5)) else WHITE
        text_center(d, ctx, round(y0 + i * size * 1.25), txt, f, col, a, dy=(1 - a) * ctx.s(24))
    return img


def scene_cta(ctx: Ctx, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (ctx.w, ctx.h), BG)
    d = ImageDraw.Draw(img)
    cy = ctx.h // 2
    a = fade(t, 0.0, 0.6)
    wordmark(d, ctx, cy - ctx.s(330), ctx.s(120), a)
    text_center(d, ctx, cy - ctx.s(170), TAGLINE if not ctx.portrait else "PERSONAL TRAINING,",
                ctx.fonts.display(ctx.s(64)), WHITE, a)
    if ctx.portrait:
        text_center(d, ctx, cy - ctx.s(95), "AT YOUR PLACE.", ctx.fonts.display(ctx.s(64)), WHITE, a)
    b = fade(t, 0.5, 0.6)
    bw, bh = ctx.s(560), ctx.s(120)
    bx, by = (ctx.w - bw) // 2, cy + ctx.s(10) + round((1 - b) * ctx.s(20))
    pulse = 1 + 0.03 * math.sin(t * 6) if t > 1.2 else 1
    pw, ph = bw * pulse, bh * pulse
    d.rounded_rectangle((ctx.w / 2 - pw / 2, by + bh / 2 - ph / 2, ctx.w / 2 + pw / 2, by + bh / 2 + ph / 2),
                        radius=ctx.s(16), fill=tuple(round(BG[i] + (LIME[i] - BG[i]) * b) for i in range(3)))
    f = ctx.fonts.display(ctx.s(56))
    tw = d.textlength("BOOK YOUR SESSION", font=f)
    d.text(((ctx.w - tw) / 2, by + (bh - f.size) / 2 - ctx.s(6)), "BOOK YOUR SESSION", font=f,
           fill=BG if b > 0.6 else BG)
    c = fade(t, 1.0, 0.6)
    text_center(d, ctx, by + bh + ctx.s(50), WHATSAPP, ctx.fonts.ui(ctx.s(38), 700), WHITE, c)
    text_center(d, ctx, by + bh + ctx.s(110), "Dubai • Abu Dhabi • Sharjah • across the UAE",
                ctx.fonts.ui(ctx.s(28), 500), MUTED, c)
    return img


Scene = tuple[float, Callable[[Ctx, float, float], Image.Image], str]

MAIN: list[Scene] = [
    (3.0, scene_intro, "LUMORA, Elite Fitness & Lifestyle"),
    (3.0, scene_tagline, "Personal training, at your place."),
    (3.0, scene_pair("t1", "REAL JOURNEYS"), "Real client transformation (photos shared with permission)."),
    (3.0, scene_pair("t3", "REAL RESULTS"), "Real client transformation (photos shared with permission)."),
    (3.0, scene_pair("t4", "REAL CLIENTS"), "Real client transformation (photos shared with permission)."),
    (3.0, scene_pair("t8", "PERSONAL COACHING"), "Real client transformation (photos shared with permission)."),
    (3.0, scene_pair("t2", "CONSISTENT WORK"), "Real client transformation (photos shared with permission)."),
    (4.0, scene_values, "One-on-one coaching at home, in your residential gym or outdoors, across the UAE."),
    (5.0, scene_cta, "Book your session. WhatsApp +971 55 161 2360."),
]
AD_15: list[Scene] = [
    (2.5, scene_pair("t1", "REAL JOURNEYS"), "Real client transformation (photos shared with permission)."),
    (2.5, scene_tagline, "Personal training, at your place."),
    (2.5, scene_pair("t3", "PERSONAL COACHING"), "Real client transformation (photos shared with permission)."),
    (2.5, scene_pair("t4", "AT YOUR PLACE"), "Real client transformation (photos shared with permission)."),
    (5.0, scene_cta, "Book your session. WhatsApp +971 55 161 2360."),
]


def render(ffmpeg: str, ctx: Ctx, scenes: list[Scene], music: Path, out: Path, *, crf: int,
           extra: list[str] | None = None) -> None:
    total = sum(s[0] for s in scenes)
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ctx.w}x{ctx.h}", "-r", str(FPS), "-i", "-",
           "-i", str(music), "-t", f"{total}",
           "-af", f"afade=t=out:st={total - 1.5}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", "-shortest",
           *(extra or []), str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for dur, fn, _ in scenes:
        for i in range(round(dur * FPS)):
            proc.stdin.write(fn(ctx, i / FPS, dur).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"ffmpeg failed for {out.name}")
    print(f"rendered {out.name} ({total:.1f}s, {ctx.w}x{ctx.h})")


def vtt(scenes: list[Scene], out: Path) -> None:
    lines, t = ["WEBVTT", ""], 0.0

    def ts(x: float) -> str:
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}"

    for i, (dur, _, text) in enumerate(scenes, start=1):
        lines += [str(i), f"{ts(t)} --> {ts(t + dur)}", text, ""]
        t += dur
    out.write_text("\n".join(lines), encoding="utf-8")


def largest(images: Path, stem: str) -> Image.Image:
    """Highest-resolution WebP variant produced by process_transformations.py."""
    candidates = sorted(images.glob(f"{stem}-*.webp"), key=lambda p: int(p.stem.rsplit("-", 1)[1]))
    if not candidates:
        raise SystemExit(f"missing processed image for {stem}")
    return Image.open(candidates[-1]).convert("RGB")


def main(ffmpeg: str, images: Path, music: Path, out_dir: Path, fonts_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fonts = Fonts(fonts_dir)
    pairs = {p: (largest(images, f"{p}-before"), largest(images, f"{p}-after")) for p in PAIRS}
    land = Ctx(1920, 1080, fonts, pairs)
    vert = Ctx(1080, 1920, fonts, pairs)

    render(ffmpeg, land, MAIN, music, out_dir / "lumora-main-1080p.mp4", crf=18)
    render(ffmpeg, vert, MAIN, music, out_dir / "lumora-vertical-1080x1920.mp4", crf=19)
    render(ffmpeg, vert, AD_15, music, out_dir / "lumora-ad-15s-vertical.mp4", crf=19)
    render(ffmpeg, land, AD_15, music, out_dir / "lumora-ad-15s-landscape.mp4", crf=19)
    vtt(MAIN, out_dir / "lumora-captions.en.vtt")

    main_file = out_dir / "lumora-main-1080p.mp4"
    # Web hero versions: muted autoplay friendly (no audio track), small and fast-start.
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_file),
                    "-vf", "scale=1280:720", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "28",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_dir / "lumora-web-720p.mp4")], check=True)
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(main_file),
                    "-vf", "scale=1280:720", "-an", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36",
                    "-row-mt", "1", str(out_dir / "lumora-web-720p.webm")], check=True)
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-ss", "4.5", "-i", str(main_file),
                    "-frames:v", "1", "-vf", "scale=1280:720", "-q:v", "3",
                    str(out_dir / "lumora-poster-1280x720.jpg")], check=True)
    print("web versions + poster + captions written")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5]))
