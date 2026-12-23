"""Video efektleri (renk / ışık / doku) ve @kullanıcıadı filigranı (ffmpeg).

60 efekt = 20 temel görünüm × 3 doku (sade, film greni, vinyet).
Filigran çalınmaya karşı asıl korumadır: "hareketli" seçenekte yazı 4 saniyede bir
yer değiştirir, tek bir köşeyi kırparak silinemez.
"""
import subprocess
import tempfile
from pathlib import Path

from .media import MediaError

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]

# (anahtar, ad, ffmpeg filtresi)
LOOKS = [
    ("dogal", "Doğal", "eq=contrast=1.04:saturation=1.08"),
    ("canli", "Canlı", "vibrance=intensity=0.35,eq=contrast=1.06"),
    ("sicak", "Sıcak", "colortemperature=temperature=5200,eq=saturation=1.08"),
    ("soguk", "Soğuk", "colortemperature=temperature=8000"),
    ("altin", "Altın saat", "colorbalance=rs=.08:gs=.03:bs=-.08:rm=.06:bm=-.05,eq=saturation=1.12:gamma=1.03"),
    ("sinema", "Sinematik", "colorbalance=rs=-.06:bs=.08:rh=.08:bh=-.08,eq=contrast=1.1:saturation=1.05"),
    ("film", "Film", "curves=preset=medium_contrast,eq=saturation=0.9,colorbalance=rm=.04:bm=-.03"),
    ("vintage", "Vintage", "curves=preset=vintage"),
    ("retro", "Retro", "curves=preset=cross_process,eq=saturation=0.85"),
    ("pastel", "Pastel", "eq=contrast=0.9:brightness=0.04:saturation=0.75"),
    ("soluk", "Soluk", "curves=all='0/0.08 1/0.95',eq=saturation=0.85"),
    ("dramatik", "Dramatik", "curves=preset=strong_contrast,eq=saturation=1.1"),
    ("moody", "Karanlık", "eq=brightness=-0.04:contrast=1.12:saturation=0.8,colorbalance=bs=.05"),
    ("parlak", "Parlak", "curves=preset=lighter,eq=saturation=1.05"),
    ("sb", "Siyah beyaz", "hue=s=0,eq=contrast=1.1"),
    ("sepya", "Sepya", "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131"),
    ("neon", "Neon", "vibrance=intensity=0.6,eq=contrast=1.15:saturation=1.3"),
    ("yaz", "Yaz", "colortemperature=temperature=5600,vibrance=intensity=0.3,eq=brightness=0.03"),
    ("kis", "Kış", "colortemperature=temperature=8500,eq=saturation=0.85:brightness=0.02"),
    ("hd", "Keskin HD", "unsharp=5:5:0.8:5:5:0.0,eq=contrast=1.05"),
]
TEXTURES = [
    ("", "", ""),
    ("gren", " + gren", "noise=alls=7:allf=t"),
    ("vinyet", " + vinyet", "vignette=PI/5"),
]

EFFECTS: dict[str, dict] = {}
for lk, ln, lf in LOOKS:
    for tk, tn, tf in TEXTURES:
        key = f"{lk}_{tk}" if tk else lk
        EFFECTS[key] = {"id": key, "name": ln + tn, "group": ln, "filter": ",".join(x for x in (lf, tf) if x)}

WM_POSITIONS = {
    "move": "Hareketli (önerilen)",
    "right": "Sağ orta",
    "left": "Sol orta",
    "top": "Üst orta",
}


def _font() -> str:
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            return f
    raise MediaError("Filigran için yazı tipi yok (apt install fonts-dejavu-core)")


def _watermark(textfile: Path, pos: str) -> str:
    # Reels'te alt kısım (açıklama) ve sağ alt (butonlar) kapalı; filigran güvenli alanlarda durur
    m = "w*0.06"
    if pos == "move":
        xs = [m, f"w-tw-{m}", m, f"w-tw-{m}"]
        ys = ["h*0.16", "h*0.34", "h*0.52", "h*0.24"]
        i = "mod(floor(t/4)\\,4)"
        x = f"if(eq({i}\\,0)\\,{xs[0]}\\,if(eq({i}\\,1)\\,{xs[1]}\\,if(eq({i}\\,2)\\,{xs[2]}\\,{xs[3]})))"
        y = f"if(eq({i}\\,0)\\,{ys[0]}\\,if(eq({i}\\,1)\\,{ys[1]}\\,if(eq({i}\\,2)\\,{ys[2]}\\,{ys[3]})))"
    elif pos == "left":
        x, y = m, "h*0.45"
    elif pos == "top":
        x, y = "(w-tw)/2", "h*0.12"
    else:
        x, y = f"w-tw-{m}", "h*0.45"
    return (f"drawtext=fontfile={_font()}:textfile={textfile}:fontsize=h*0.03:fontcolor=white@0.6:"
            f"shadowcolor=black@0.45:shadowx=2:shadowy=2:x={x}:y={y}")


def build_filter(effect: str, wm_text: str, wm_pos: str, textfile: Path | None) -> str:
    parts = []
    if effect:
        if effect not in EFFECTS:
            raise MediaError("Bilinmeyen efekt")
        parts.append(EFFECTS[effect]["filter"])
    if wm_text and textfile:
        parts.append(_watermark(textfile, wm_pos or "move"))
    parts.append("format=yuv420p")
    return ",".join(parts)


def _run(args: list[str], effect: str, wm_text: str, wm_pos: str, timeout: int):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(wm_text or "")
        tf = Path(f.name)
    try:
        vf = build_filter(effect, wm_text, wm_pos, tf)
        args = [a.replace("__VF__", vf) for a in args]
        from .media import NICE
        args = [*NICE, *args]
        subprocess.run(args, check=True, timeout=timeout, capture_output=True)
    except subprocess.CalledProcessError as e:
        raise MediaError("Efekt uygulanamadı: " + (e.stderr or b"").decode(errors="ignore")[-200:])
    finally:
        tf.unlink(missing_ok=True)


def apply(video: Path, out: Path, effect: str, wm_text: str, wm_pos: str, crf: int = 18) -> Path:
    """Efekti ve filigranı uygular. Yüksek kalitede yeniden kodlar, ses olduğu gibi kalır."""
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "__VF__",
          "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-c:a", "copy",
          "-movflags", "+faststart", str(out)], effect, wm_text, wm_pos, timeout=1800)
    return out


def preview(image: Path, out: Path, effect: str, wm_text: str = "", wm_pos: str = "move", width: int = 240) -> Path:
    """Panel için efektli küçük önizleme resmi."""
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(image), "-vf", f"scale={width}:-2,__VF__",
          "-frames:v", "1", "-q:v", "4", str(out)], effect, wm_text, wm_pos, timeout=60)
    return out


def catalog() -> list[dict]:
    return [{"id": e["id"], "name": e["name"], "group": e["group"]} for e in EFFECTS.values()]
