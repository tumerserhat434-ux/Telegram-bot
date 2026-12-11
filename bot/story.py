"""Hikaye ve kapak görselleri: 9:16 çerçeve, yazı ekleme, kapak kırpma."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from .effects import _font
from .media import NICE

W, H = 1080, 1920
# Yazının dikey merkezi (ekran yüksekliğine oran)
TEXT_Y = {"top": 0.15, "middle": 0.5, "bottom": 0.83}
# Bağlantı çıkartmasının merkezi
LINK_Y = {"top": 0.22, "middle": 0.5, "bottom": 0.78}
STYLES = ("dark", "light", "plain")


def link_y(link_pos: str, text_pos: str, has_text: bool) -> float:
    """Bağlantı çıkartmasının y'si; yazıyla aynı yerdeyse çakışmasın diye kaydırılır."""
    y = LINK_Y.get(link_pos, LINK_Y["bottom"])
    if has_text and link_pos == text_pos:
        y = {"top": 0.29, "middle": 0.63, "bottom": 0.69}[link_pos]
    return y


def _wrap(draw, text: str, font, max_w: int) -> list[str]:
    lines = []
    for para in text.splitlines() or [""]:
        words, cur = para.split(), ""
        for w in words:
            t = f"{cur} {w}".strip()
            if draw.textlength(t, font=font) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def strip_emoji(text: str) -> str:
    """Yazı tipinde emoji yok (kutu çıkar); emojileri ve birleştiricilerini atar."""
    out = "".join(ch for ch in text if ord(ch) < 0x1F000 and ch not in "\ufe0f\u200d\u20e3")
    return "\n".join(" ".join(ln.split()) for ln in out.splitlines()).strip()


def text_layer(text: str, pos: str = "bottom", style: str = "dark") -> Image.Image:
    """1080x1920 şeffaf katman üzerine yazı (panel önizlemesiyle aynı ölçüler)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    text = strip_emoji(text or "")
    if not text:
        return layer
    d = ImageDraw.Draw(layer)
    size = 62 if len(text) <= 60 else 52 if len(text) <= 120 else 44
    font = ImageFont.truetype(_font(), size)
    lines = _wrap(d, text, font, int(W * 0.78))[:8]
    lh = int(size * 1.28)
    block_h = lh * len(lines)
    cy = int(H * TEXT_Y.get(pos, TEXT_Y["bottom"]))
    y = cy - block_h // 2
    fg = {"dark": (255, 255, 255, 255), "light": (17, 17, 17, 255), "plain": (255, 255, 255, 255)}[style if style in STYLES else "dark"]
    box = {"dark": (0, 0, 0, 165), "light": (255, 255, 255, 235)}.get(style)
    for ln in lines:
        tw = d.textlength(ln, font=font)
        x = (W - tw) / 2
        if box and ln:
            px, py = size * 0.42, size * 0.16
            d.rounded_rectangle((x - px, y - py, x + tw + px, y + lh - py * 0.6), radius=int(size * 0.32), fill=box)
        if style == "plain":
            for dx, dy in ((3, 3), (2, 2)):
                d.text((x + dx, y + dy), ln, font=font, fill=(0, 0, 0, 150))
        d.text((x, y), ln, font=font, fill=fg)
        y += lh
    return layer


def _frame(img: Image.Image) -> Image.Image:
    """Görseli 9:16'ya oturtur: arkada bulanık hâli, önde tamamı."""
    img = ImageOps.exif_transpose(img).convert("RGB")
    bg = ImageOps.fit(img, (W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H)), 0.35)
    fg = ImageOps.contain(img, (W, H))
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def link_label(url: str, custom: str = "") -> str:
    """Çıkartmada yazacak metin: istenen yazı ya da https:// ve www. olmadan bağlantı (büyük harf)."""
    import re
    t = strip_emoji(custom or "") or re.sub(r"^(https?://)?(www\.)?", "", url or "").rstrip("/")
    t = t.upper() if not custom else t
    return t if len(t) <= 26 else t[:25] + "…"


def _link_icon(size: int, color) -> Image.Image:
    """Zincir bağlantı simgesi (iki yuvarlak halka, 45°)."""
    big = size * 4
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = int(big * 0.13)
    d.rounded_rectangle((big * 0.04, big * 0.33, big * 0.58, big * 0.67), radius=int(big * 0.17), outline=color, width=w)
    d.rounded_rectangle((big * 0.42, big * 0.33, big * 0.96, big * 0.67), radius=int(big * 0.17), outline=color, width=w)
    return im.rotate(45, resample=Image.BICUBIC).resize((size, size), Image.LANCZOS)


def link_sticker(label: str) -> Image.Image:
    """Instagram'ın bağlantı çıkartmasına benzeyen beyaz kutu (uygulama da çıkartmayı görsele basar)."""
    blue = (56, 120, 238, 255)
    font = ImageFont.truetype(_font(), 40)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = int(tmp.textlength(label, font=font))
    icon = 46
    pad, gap, h = 34, 16, 104
    w = min(int(W * 0.86), pad + icon + gap + tw + pad)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((8, 12, w + 8, h + 12), radius=26, fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, w + 8, h + 8), radius=26, fill=(255, 255, 255, 255))
    im.alpha_composite(_link_icon(icon, blue), (8 + pad, 8 + (h - icon) // 2))
    tx = 8 + pad + icon + gap
    while tw > w - (tx - 8) - pad and len(label) > 4:
        label = label[:-2] + "…"
        tw = int(d.textlength(label, font=font))
    bbox = d.textbbox((0, 0), label, font=font)
    d.text((tx, 8 + (h - (bbox[3] + bbox[1])) // 2), label, font=font, fill=blue)
    return im


def overlay_layer(text="", pos="bottom", style="dark", label="", ly=0.78):
    """Yazı + bağlantı çıkartması katmanı. Dönüş: (katman, çıkartmanın genişlik/yükseklik oranı)."""
    layer = text_layer(text, pos, style)
    box = (0.5, 0.06)
    if label:
        st = link_sticker(label)
        cx, cy = W // 2, int(H * ly)
        layer.alpha_composite(st, (cx - st.width // 2, cy - st.height // 2))
        box = ((st.width - 16) / W, (st.height - 16) / H)
    return layer, box


def compose_photo(src: Path, out: Path, text: str = "", pos: str = "bottom", style: str = "dark",
                  label: str = "", ly: float = 0.78):
    with Image.open(src) as im:
        canvas = _frame(im).convert("RGBA")
    layer, box = overlay_layer(text, pos, style, label, ly)
    canvas.alpha_composite(layer)
    canvas.convert("RGB").save(out, "JPEG", quality=93)
    return box


def compose_video(src: Path, out: Path, text: str, pos: str = "bottom", style: str = "dark",
                  label: str = "", ly: float = 0.78):
    """Videoyu 9:16 çerçeveye koyar, yazıyı ve bağlantı çıkartmasını basar (en fazla 60 sn)."""
    overlay = out.with_suffix(".txt.png")
    layer, box = overlay_layer(text, pos, style, label, ly)
    layer.save(overlay)
    vf = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,"
          f"eq=brightness=-0.12[bg];[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2[v];[v][1:v]overlay=0:0,format=yuv420p[out]")
    try:
        subprocess.run(
            [*NICE, "ffmpeg", "-y", "-v", "error", "-i", str(src), "-i", str(overlay), "-filter_complex", vf,
             "-map", "[out]", "-map", "0:a?", "-t", "60", "-c:v", "libx264", "-preset", "fast", "-crf", "20",
             "-c:a", "aac", "-b:a", "128k", "-r", "30", "-movflags", "+faststart", str(out)],
            check=True, timeout=900, capture_output=True,
        )
    finally:
        overlay.unlink(missing_ok=True)
    return box


def make_cover(src: Path, out: Path, ratio: float = 9 / 16) -> Path:
    """Kapak fotoğrafını videonun oranına kırpar (ortadan), en fazla 1080 genişlik."""
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w = min(1080, im.width)
        h = round(w / ratio)
        ImageOps.fit(im, (w, h)).save(out, "JPEG", quality=92)
    return out
