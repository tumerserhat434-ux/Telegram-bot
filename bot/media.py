"""Yükleme öncesi fotoğraf/video hazırlama (Pillow + ffmpeg).

- Profil fotoğrafı: kare kırpılır, JPEG yapılır.
- Hikaye: 1080x1920 tuval; arka plan aynı görselin bulanık hali, üstüne yazı eklenebilir.
- Video: Instagram'ın sorunsuz kabul ettiği H.264/AAC MP4'e çevrilir, kapak karesi çıkarılır.
"""
import logging
import re
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

log = logging.getLogger(__name__)

try:  # iPhone HEIC fotoğrafları için (opsiyonel)
    from pillow_heif import register_heif_opener
    register_heif_opener()
except Exception:  # noqa: BLE001
    pass

FONT = Path(__file__).parent / "fonts" / "DejaVuSans-Bold.ttf"
W, H = 1080, 1920
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp"}
STORY_MAX_SEC = 60
REEL_MAX_SEC = 180


def is_video(path: Path) -> bool:
    return path.suffix.lower() in VIDEO_EXT


def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def _open_image(src: Path) -> Image.Image:
    try:
        img = Image.open(src)
        img = ImageOps.exif_transpose(img)
    except Exception as e:  # noqa: BLE001
        raise ValueError("Fotoğraf açılamadı (JPG/PNG/HEIC gönder)") from e
    return img.convert("RGB")


# ---------- fotoğraf ----------
def profile_picture(src: Path, dst: Path) -> Path:
    img = ImageOps.fit(_open_image(src), (1080, 1080), Image.LANCZOS)
    img.save(dst, "JPEG", quality=92)
    return dst


def photo_post(src: Path, dst: Path) -> Path:
    """Gönderi fotoğrafı: Instagram oranlarına (4:5 ... 1.91:1) sığdır."""
    img = _open_image(src)
    w, h = img.size
    ratio = w / h
    if ratio < 0.8:
        img = ImageOps.fit(img, (w, int(w / 0.8)), Image.LANCZOS)
    elif ratio > 1.91:
        img = ImageOps.fit(img, (int(h * 1.91), h), Image.LANCZOS)
    img.thumbnail((1440, 1800), Image.LANCZOS)
    img.save(dst, "JPEG", quality=92)
    return dst


def _story_canvas(img: Image.Image) -> Image.Image:
    bg = ImageOps.fit(img, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = Image.eval(bg, lambda p: int(p * 0.75))
    fg = img.copy()
    fg.thumbnail((W, H), Image.LANCZOS)
    if fg.width < W and fg.height < H:  # küçük görseli büyüt
        s = min(W / fg.width, H / fg.height)
        fg = fg.resize((int(fg.width * s), int(fg.height * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg


def link_y_for(text: str, pos: str) -> float:
    """Bağlantı çıkartması yazıyla çakışmasın: yazı alttaysa çıkartma üstte."""
    return 0.2 if (text or "").strip() and pos == "bottom" else 0.8


def _draw_link(layer: Image.Image, link: str, cy: float) -> dict:
    """Instagram'daki gibi beyaz bağlantı çıkartmasını çizer.

    Instagram uygulaması çıkartmanın görüntüsünü fotoğrafa kendisi basar; API ile sadece
    tıklanabilir alan gönderilir. Bu yüzden çıkartmayı biz çizmezsek görünmez.
    Dönen değer tıklanabilir alanın (0-1 arası) koordinatlarıdır.
    """
    label = re.sub(r"^https?://(www\.)?", "", link).rstrip("/")
    label = label if len(label) <= 26 else label[:25] + "…"
    label = label.upper()
    d = ImageDraw.Draw(layer)
    font = ImageFont.truetype(str(FONT), 40)
    tw = d.textlength(label, font=font)
    icon_w, pad_x, h = 46, 34, 92
    w = int(min(W - 120, pad_x * 2 + icon_w + 14 + tw))
    x0, y0 = (W - w) // 2, int(cy * H - h / 2)
    d.rounded_rectangle((x0 + 4, y0 + 6, x0 + w + 4, y0 + h + 6), radius=24, fill=(0, 0, 0, 60))  # gölge
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=24, fill=(255, 255, 255, 255))
    blue = (56, 116, 236, 255)
    # zincir ikonu
    ix, iy = x0 + pad_x, y0 + h // 2
    for dx in (-9, 9):
        d.rounded_rectangle((ix + dx - 2, iy - 12 - dx // 3, ix + dx + 24 - 2, iy + 2 - dx // 3), radius=8,
                            outline=blue, width=6)
    d.text((x0 + pad_x + icon_w + 14, iy), label, font=font, fill=blue, anchor="lm")
    return {"x": 0.5, "y": round((y0 + h / 2) / H, 4), "width": round(w / W, 4), "height": round(h / H, 4)}


def overlay_layer(text: str = "", pos: str = "bottom", style: str = "dark", link: str = "") -> tuple[Image.Image, dict | None]:
    layer = text_layer(text, pos, style)
    box = _draw_link(layer, link, link_y_for(text, pos)) if link else None
    return layer, box


def text_layer(text: str, pos: str = "bottom", style: str = "dark") -> Image.Image:
    """1080x1920 şeffaf katman üzerine yazı kutusu çizer."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # yazı tipinde emoji yok: kutucuk görünmesin diye emojileri çıkar
    text = re.sub(r"[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F\u200D]", "", text or "")
    text = re.sub(r"[ \t]+", " ", text).strip()
    if not text:
        return layer
    size = 76 if len(text) <= 40 else 62 if len(text) <= 100 else 50
    font = ImageFont.truetype(str(FONT), size)
    # satırlara böl (en fazla ~900px genişlik)
    chars = max(8, int(900 / (size * 0.6)))
    lines = []
    for para in text.splitlines() or [text]:
        lines += textwrap.wrap(para, chars) or [""]
    lines = lines[:12]
    d = ImageDraw.Draw(layer)
    lh = int(size * 1.25)
    widths = [d.textlength(ln, font=font) for ln in lines]
    bw, bh = int(max(widths)) + 70, lh * len(lines) + 50
    x0 = (W - bw) // 2
    y0 = {"top": 260, "center": (H - bh) // 2}.get(pos, H - bh - 330)
    fill, box = {
        "dark": ((255, 255, 255, 255), (0, 0, 0, 150)),
        "light": ((17, 17, 17, 255), (255, 255, 255, 235)),
        "plain": ((255, 255, 255, 255), None),
    }.get(style, ((255, 255, 255, 255), (0, 0, 0, 150)))
    if box:
        d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=28, fill=box)
    for i, ln in enumerate(lines):
        tx = (W - widths[i]) / 2
        ty = y0 + 25 + i * lh
        if box:
            d.text((tx, ty), ln, font=font, fill=fill)
        else:
            d.text((tx, ty), ln, font=font, fill=fill, stroke_width=4, stroke_fill=(0, 0, 0, 200))
    return layer


def story_photo(src: Path, dst: Path, text: str = "", pos: str = "bottom", style: str = "dark",
                link: str = "") -> dict | None:
    """Hikaye görselini hazırlar; bağlantı varsa tıklanabilir alanını döner."""
    canvas = _story_canvas(_open_image(src)).convert("RGBA")
    layer, box = overlay_layer(text, pos, style, link)
    canvas.alpha_composite(layer)
    canvas.convert("RGB").save(dst, "JPEG", quality=92)
    return box


# ---------- video ----------
def _run(args: list[str], timeout: int = 900) -> subprocess.CompletedProcess:
    return subprocess.run([ffmpeg_exe(), "-hide_banner", "-y", *args],
                          capture_output=True, text=True, timeout=timeout)


def probe(src: Path) -> dict:
    """Süre ve ses var mı (ffmpeg -i çıktısından)."""
    out = _run(["-i", str(src)], timeout=60).stderr
    m = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", out)
    if not m or "Video:" not in out:
        raise ValueError("Video okunamadı (MP4/MOV gönder)")
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    return {"duration": dur, "audio": "Audio:" in out}


def convert_video(src: Path, dst: Path, *, story: bool, text: str = "", pos: str = "bottom",
                  style: str = "dark", link: str = "") -> dict | None:
    """Videoyu dönüştürür; hikayede bağlantı varsa tıklanabilir alanını döner."""
    info = probe(src)
    max_sec = STORY_MAX_SEC if story else REEL_MAX_SEC
    args = ["-i", str(src)]
    n = 1
    overlay_idx = None
    box = None
    if story and ((text or "").strip() or link):
        png = dst.with_suffix(".text.png")
        layer, box = overlay_layer(text, pos, style, link)
        layer.save(png)
        args += ["-i", str(png)]
        overlay_idx = n
        n += 1
    if not info["audio"]:
        args += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        audio_map = f"{n}:a"
    else:
        audio_map = "0:a:0"

    if story:
        vf = (f"[0:v]split=2[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5,"
              f"eq=brightness=-0.12[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2[v0]")
        if overlay_idx is not None:
            vf += f";[v0][{overlay_idx}:v]overlay=0:0[v1]"
            last = "v1"
        else:
            last = "v0"
        vf += f";[{last}]fps=30,format=yuv420p[v]"
    else:
        vf = "[0:v]scale='min(1080,iw)':-2,fps=30,format=yuv420p[v]"

    args += ["-filter_complex", vf, "-map", "[v]", "-map", audio_map,
             "-t", str(min(info["duration"], max_sec)),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-profile:v", "high",
             "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
             "-shortest", "-movflags", "+faststart", str(dst)]
    res = _run(args)
    if res.returncode != 0 or not dst.exists():
        log.error("ffmpeg hatası: %s", res.stderr[-1500:])
        raise ValueError("Video dönüştürülemedi: " + (res.stderr.strip().splitlines() or ["?"])[-1][:200])
    return box


def video_thumbnail(src: Path, dst: Path, at: float = 0.5) -> Path:
    res = _run(["-ss", str(at), "-i", str(src), "-frames:v", "1", "-q:v", "3", str(dst)], timeout=120)
    if res.returncode != 0 or not dst.exists():
        res = _run(["-i", str(src), "-frames:v", "1", "-q:v", "3", str(dst)], timeout=120)
    if not dst.exists():
        raise ValueError("Videodan kapak resmi çıkarılamadı")
    return dst


def cover_image(src: Path, dst: Path) -> Path:
    """Kullanıcının seçtiği reels kapağını 9:16 JPEG yap."""
    img = ImageOps.fit(_open_image(src), (W, H), Image.LANCZOS)
    img.save(dst, "JPEG", quality=92)
    return dst
