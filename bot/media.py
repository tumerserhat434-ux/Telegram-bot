"""Paylaşılacak fotoğrafları Instagram'a uygun hale getirir.

Aynı fotoğraf birden çok hesaba gidince her hesap için çok küçük farklar eklenir
(hafif kırpma, parlaklık, kalite); böylece dosyalar birebir aynı olmaz.
"""
import random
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


TEXT_SIZES = {"s": 46, "m": 60, "l": 78}
POS_Y = {"top": 0.14, "middle": 0.5, "bottom": 0.84}


def _clean(text: str) -> str:
    """Sunucu yazı tipinde emoji yok; kutucuk görünmesin diye emojileri çıkar."""
    text = "".join(ch for ch in (text or "") if ord(ch) < 0x2000 or 0x2000 <= ord(ch) <= 0x206F)
    return "\n".join(" ".join(ln.split()) for ln in text.strip().splitlines()).strip()


def _wrap(draw, text: str, font, max_w: int) -> list[str]:
    lines: list[str] = []
    for para in text.splitlines():
        cur = ""
        for word in para.split():
            test = f"{cur} {word}".strip()
            if draw.textlength(test, font=font) <= max_w or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines[:6]


def _link_label(link: str) -> str:
    t = link.split("://", 1)[-1].rstrip("/")
    if t.startswith("www."):
        t = t[4:]
    return (t[:26] + "…") if len(t) > 27 else t


def _chain_icon(size: int, color) -> Image.Image:
    """Basit zincir (bağlantı) simgesi."""
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h, r, lw = int(s * 0.62), int(s * 0.34), int(s * 0.17), max(2, int(s * 0.09))
    d.rounded_rectangle((int(s * 0.04), int(s * 0.33), int(s * 0.04) + w, int(s * 0.33) + h), r, outline=color, width=lw)
    d.rounded_rectangle((s - int(s * 0.04) - w, int(s * 0.33), s - int(s * 0.04), int(s * 0.33) + h), r,
                        outline=color, width=lw)
    return im.rotate(45, resample=Image.BICUBIC).resize((size, size), Image.LANCZOS)


def prepare_story(src: str, dst: str, text: str = "", seed: str = "", link: str = "",
                  size: str = "m", text_pos: str = "top", link_pos: str = "bottom") -> dict | None:
    """1080x1920 hikaye: arkada bulanık fotoğraf, ortada fotoğrafın tamamı; üstüne yazı ve
    bağlantı çıkartması çizilir. Dönüş: bağlantı çıkartmasının yeri (Instagram'a tıklanabilir alan
    olarak aynı yer gönderilir) veya None."""
    rnd = random.Random(seed)
    img = _vary(Image.open(src).convert("RGB"), rnd)

    # arka plan: ekranı dolduracak şekilde büyüt, bulanıklaştır, karart
    scale = max(STORY_W / img.width, STORY_H / img.height)
    bg = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1), Image.LANCZOS)
    left, top = (bg.width - STORY_W) // 2, (bg.height - STORY_H) // 2
    bg = bg.crop((left, top, left + STORY_W, top + STORY_H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.6)

    # ön plan: fotoğrafın tamamı
    box_w, box_h = STORY_W, STORY_H - 240
    fs = min(box_w / img.width, box_h / img.height)
    fg = img.resize((max(1, int(img.width * fs)), max(1, int(img.height * fs))), Image.LANCZOS)
    bg.paste(fg, ((STORY_W - fg.width) // 2, (STORY_H - fg.height) // 2))

    draw = ImageDraw.Draw(bg, "RGBA")

    # bağlantı çıkartması (Instagram'daki gibi beyaz hap şeklinde)
    link_box = None
    if link:
        f = _font(40)
        label = _link_label(link)
        icon = 46
        tw = draw.textlength(label, font=f)
        pw, ph = int(tw + icon + 16 + 2 * 38), 104
        cy = int(STORY_H * POS_Y.get(link_pos, 0.84))
        x0, y0 = (STORY_W - pw) // 2, cy - ph // 2
        draw.rounded_rectangle((x0 + 4, y0 + 6, x0 + pw + 4, y0 + ph + 6), radius=ph // 2, fill=(0, 0, 0, 60))
        draw.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=ph // 2, fill=(255, 255, 255, 255))
        blue = (0, 122, 255)
        bg.paste(_chain_icon(icon, blue + (255,)), (x0 + 38, cy - icon // 2), _chain_icon(icon, blue + (255,)))
        bb = draw.textbbox((0, 0), label, font=f)
        draw.text((x0 + 38 + icon + 16, cy - (bb[1] + bb[3]) / 2), label, font=f, fill=blue)
        link_box = {"x": (x0 + pw / 2) / STORY_W, "y": cy / STORY_H, "width": pw / STORY_W, "height": ph / STORY_H}

    # yazı
    text = _clean(text)
    if text:
        fsz = TEXT_SIZES.get(size, 60)
        f = _font(fsz)
        lines = _wrap(draw, text, f, 880)
        lh = int(fsz * 1.28)
        total = lh * len(lines)
        pad = int(fsz * 0.5)
        cy = int(STORY_H * POS_Y.get(text_pos, 0.14))
        if link_box and text_pos == link_pos:     # aynı yerdeyse yazıyı bağlantının üstüne al
            cy = int(link_box["y"] * STORY_H - link_box["height"] * STORY_H / 2 - 40 - total / 2 - pad)
        ty = max(60 + pad, min(STORY_H - 60 - pad - total, cy - total // 2))
        widths = [draw.textlength(ln, font=f) for ln in lines]
        bw = max(widths, default=0) + pad * 2
        draw.rounded_rectangle(((STORY_W - bw) / 2, ty - pad * 0.8, (STORY_W + bw) / 2, ty + total + pad * 0.6),
                               radius=int(fsz * 0.45), fill=(0, 0, 0, 160))
        for i, ln in enumerate(lines):
            draw.text(((STORY_W - widths[i]) / 2, ty + i * lh), ln, font=f, fill=(255, 255, 255))

    bg.save(dst, "JPEG", quality=rnd.randint(88, 94))
    return link_box
