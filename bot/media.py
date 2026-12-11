"""Video/fotoğraf hazırlığı (ffmpeg): bilgi okuma, kapak karesi, gerekirse MP4'e çevirme."""
import json
import shutil
import subprocess
from pathlib import Path


class MediaError(Exception):
    pass


# iPhone fotoğrafları (HEIC) Pillow ile açılabilsin
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:  # paket yoksa panel yine JPG'ye çevirip gönderir
    pass

# Video işleme düşük öncelikte: panel ve yüklemeler yavaşlamasın
NICE = ["nice", "-n", "15"] if shutil.which("nice") else []

def probe(path: Path) -> dict:
    """Süre, en, boy döner."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,codec_name:format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout
    except FileNotFoundError:
        raise MediaError("Sunucuda ffmpeg kurulu değil (apt install ffmpeg)")
    except subprocess.CalledProcessError:
        raise MediaError("Video okunamadı, dosya bozuk olabilir")
    data = json.loads(out or "{}")
    st = (data.get("streams") or [{}])[0]
    if not st.get("width"):
        raise MediaError("Dosyada video bulunamadı")
    return {
        "duration": float(data.get("format", {}).get("duration") or 0),
        "width": int(st["width"]),
        "height": int(st["height"]),
        "codec": st.get("codec_name", ""),
    }


def ensure_mp4(path: Path) -> Path:
    """MP4/H.264 değilse Instagram'ın kabul edeceği biçime çevirir."""
    info = probe(path)
    if path.suffix.lower() == ".mp4" and info["codec"] == "h264":
        return path
    out = path.with_suffix(".conv.mp4")
    subprocess.run(
        [*NICE, "ffmpeg", "-y", "-v", "error", "-i", str(path), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(out)],
        check=True, timeout=900,
    )
    path.unlink(missing_ok=True)
    final = path.with_suffix(".mp4")
    out.rename(final)
    return final


def make_thumb(video: Path, at: float = 1.0) -> Path:
    thumb = video.with_suffix(".jpg")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", str(video),
         "-frames:v", "1", "-q:v", "3", str(thumb)],
        check=True, timeout=120,
    )
    if not thumb.exists():
        raise MediaError("Kapak karesi oluşturulamadı")
    return thumb


def check_reel(info: dict) -> list[str]:
    """Reels için uyarılar (paylaşımı engellemez)."""
    warns = []
    if info["duration"] < 3:
        warns.append("Video 3 saniyeden kısa")
    if info["duration"] > 180:
        warns.append("Video 3 dakikadan uzun, Instagram reddedebilir")
    ratio = info["width"] / max(info["height"], 1)
    if not 0.5 <= ratio <= 0.62:
        warns.append("Video dikey 9:16 değil, keşfette daha az gösterilir")
    return warns


def has_audio(path: Path) -> bool:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, timeout=60,
    ).stdout
    return bool(out.strip())


def mix_music(video: Path, music: Path, out: Path, start: float, duration: float, orig_volume: float):
    """Videoya müziği ekler. orig_volume: videonun kendi sesi (0 = sadece müzik).

    Görüntü yeniden kodlanmaz (kalite bozulmaz), sadece ses yeniden oluşturulur.
    Müzik sonunda 1 sn yumuşakça kısılır.
    """
    fade_at = max(duration - 1.0, 0)
    music_f = f"[1:a]atrim=start={start:.3f}:duration={duration:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={fade_at:.3f}:d=1[m]"
    if orig_volume > 0 and has_audio(video):
        filt = (f"{music_f};[0:a]volume={orig_volume:.2f}[o];"
                f"[o][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]")
    else:
        filt = music_f.replace("[m]", "[a]")
    subprocess.run(
        [*NICE, "ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(music), "-filter_complex", filt,
         "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
         "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out)],
        check=True, timeout=600,
    )
    if not out.exists():
        raise MediaError("Müzik eklenemedi")
    return out
