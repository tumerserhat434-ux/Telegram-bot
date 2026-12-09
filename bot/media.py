"""Paylaşılacak fotoğrafları Instagram'a uygun hale getirir.

Aynı fotoğraf birden çok hesaba gidince her hesap için çok küçük farklar eklenir
(hafif kırpma, parlaklık, kalite); böylece dosyalar birebir aynı olmaz.
"""
import random
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

STORY_W, STORY_H = 1080, 1920
FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def _font(size: int):
    for p in FONT_PATHS:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:          # eski Pillow
        return ImageFont.load_default()


def _vary(img: Image.Image, rnd: random.Random) -> Image.Image:
    w, h = img.size
    dx, dy = int(w * rnd.uniform(0, 0.015)), int(h * rnd.uniform(0, 0.015))
    if dx or dy:
        img = img.crop((dx, dy, w - int(w * rnd.uniform(0, 0.015)), h - int(h * rnd.uniform(0, 0.015))))
    img = ImageEnhance.Brightness(img).enhance(rnd.uniform(0.98, 1.02))
    return ImageEnhance.Contrast(img).enhance(rnd.uniform(0.98, 1.02))


def prepare_post(src: str, dst: str, seed: str = "") -> str:
    rnd = random.Random(seed)
    img = _vary(Image.open(src).convert("RGB"), rnd)
    w, h = img.size
    ratio = w / h
    if ratio < 0.8:          # çok uzun: 4:5'e kırp
        nh = int(w / 0.8)
        top = (h - nh) // 2
        img = img.crop((0, top, w, top + nh))
    elif ratio > 1.91:       # çok geniş
        nw = int(h * 1.91)
        left = (w - nw) // 2
        img = img.crop((left, 0, left + nw, h))
    if img.width > 1080:
        img = img.resize((1080, round(img.height * 1080 / img.width)), Image.LANCZOS)
    img.save(dst, "JPEG", quality=rnd.randint(88, 94))
    return dst


def prepare_story(src: str, dst: str, text: str = "", seed: str = "", link_space: bool = False) -> str:
    """1080x1920 hikaye: arkada bulanık fotoğraf, ortada fotoğrafın tamamı, üstte yazı."""
    rnd = random.Random(seed)
    img = _vary(Image.open(src).convert("RGB"), rnd)

    # arka plan: ekranı dolduracak şekilde büyüt, bulanıklaştır, karart
    scale = max(STORY_W / img.width, STORY_H / img.height)
    bg = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1), Image.LANCZOS)
    left, top = (bg.width - STORY_W) // 2, (bg.height - STORY_H) // 2
    bg = bg.crop((left, top, left + STORY_W, top + STORY_H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.6)

    # ön plan: fotoğrafın tamamı, yazı ve bağlantı için yer bırakarak
    top_space = 330 if text else 120
    bottom_space = 420 if link_space else 120
    box_w, box_h = STORY_W - 60, STORY_H - top_space - bottom_space
    fs = min(box_w / img.width, box_h / img.height)
    fg = img.resize((max(1, int(img.width * fs)), max(1, int(img.height * fs))), Image.LANCZOS)
    y = top_space + (box_h - fg.height) // 2
    bg.paste(fg, ((STORY_W - fg.width) // 2, y))

    # sunucu yazı tipinde emoji yok; kutucuk görünmesin diye emojileri çıkar
    text = "".join(ch for ch in (text or "") if ord(ch) < 0x2000 or 0x2000 <= ord(ch) <= 0x206F)
    text = " ".join(text.split(" ")).strip()
    if text:
        draw = ImageDraw.Draw(bg, "RGBA")
        lines: list[str] = []
        for para in text.strip().splitlines():
            lines += textwrap.wrap(para, width=22) or [""]
        lines = lines[:5]
        size = 64 if len(lines) <= 3 else 52
        font = _font(size)
        lh = int(size * 1.25)
        total = lh * len(lines)
        ty = max(60, (top_space - total) // 2 + 10) if top_space > total else 60
        widths = [draw.textlength(ln, font=font) for ln in lines]
        pad = 28
        bw = max(widths, default=0) + pad * 2
        draw.rounded_rectangle(((STORY_W - bw) / 2, ty - pad / 1.5, (STORY_W + bw) / 2, ty + total + pad / 1.5),
                               radius=28, fill=(0, 0, 0, 150))
        for i, ln in enumerate(lines):
            draw.text(((STORY_W - widths[i]) / 2, ty + i * lh), ln, font=font, fill=(255, 255, 255))

    bg.save(dst, "JPEG", quality=rnd.randint(88, 94))
    return dst
