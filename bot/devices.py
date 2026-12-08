"""Her Instagram hesabına ayrı bir gerçek Android telefon.

Bütün hesaplar aynı telefon modeliyle giriş yaparsa Instagram bunları tek kişi / bot olarak
görür ve girişleri reddeder. Bu yüzden her hesaba havuzdan farklı bir model verilir.
Sadece donanım alanları seçilir; uygulama sürümü kütüphanenin güncel değeri kalır.
"""
import hashlib
import json
from pathlib import Path

DEVICE_POOL = [
    {"android_version": 34, "android_release": "14", "dpi": "480dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "dm1q", "model": "SM-S911B", "cpu": "qcom"},          # Galaxy S23
    {"android_version": 34, "android_release": "14", "dpi": "450dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "a54x", "model": "SM-A546B", "cpu": "s5e8835"},       # Galaxy A54
    {"android_version": 33, "android_release": "13", "dpi": "600dpi", "resolution": "1440x3088",
     "manufacturer": "samsung", "device": "b0q", "model": "SM-S908B", "cpu": "qcom"},          # Galaxy S22 Ultra
    {"android_version": 34, "android_release": "14", "dpi": "450dpi", "resolution": "1080x2340",
     "manufacturer": "samsung", "device": "a34x", "model": "SM-A346B", "cpu": "mt6877"},       # Galaxy A34
    {"android_version": 33, "android_release": "13", "dpi": "300dpi", "resolution": "720x1600",
     "manufacturer": "samsung", "device": "a14", "model": "SM-A145F", "cpu": "mt6769"},        # Galaxy A14
    {"android_version": 33, "android_release": "13", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi/Redmi", "device": "tapas", "model": "23021RAA2Y", "cpu": "qcom"}, # Redmi Note 12
    {"android_version": 34, "android_release": "14", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi", "device": "fuxi", "model": "2211133G", "cpu": "qcom"},          # Xiaomi 13
    {"android_version": 33, "android_release": "13", "dpi": "440dpi", "resolution": "1080x2400",
     "manufacturer": "Xiaomi/POCO", "device": "redwood", "model": "22101320G", "cpu": "qcom"},  # Poco X5 Pro
    {"android_version": 34, "android_release": "14", "dpi": "560dpi", "resolution": "1440x3216",
     "manufacturer": "OnePlus", "device": "salami", "model": "CPH2449", "cpu": "qcom"},        # OnePlus 11
    {"android_version": 34, "android_release": "14", "dpi": "420dpi", "resolution": "1080x2400",
     "manufacturer": "Google/google", "device": "panther", "model": "Pixel 7", "cpu": "panther"},
    {"android_version": 33, "android_release": "13", "dpi": "480dpi", "resolution": "1080x2400",
     "manufacturer": "OPPO", "device": "OP4F2F", "model": "CPH2359", "cpu": "mt6893"},         # Oppo Reno8
    {"android_version": 33, "android_release": "13", "dpi": "480dpi", "resolution": "1080x2412",
     "manufacturer": "realme", "device": "RE5C3B", "model": "RMX3771", "cpu": "mt6877"},       # realme 11 Pro
]
DEVICE_NAMES = {"SM-S911B": "Galaxy S23", "SM-A546B": "Galaxy A54", "SM-S908B": "Galaxy S22 Ultra",
                "SM-A346B": "Galaxy A34", "SM-A145F": "Galaxy A14", "23021RAA2Y": "Redmi Note 12",
                "2211133G": "Xiaomi 13", "22101320G": "Poco X5 Pro", "CPH2449": "OnePlus 11",
                "CPH2359": "Oppo Reno8", "RMX3771": "realme 11 Pro"}
LIBRARY_DEFAULT_MODEL = "Pixel 8 Pro"   # instagrapi'nin herkese verdiği varsayılan telefon


def pick_device(username: str, avoid_models: set[str] | None = None, salt: str = "") -> dict:
    """Kullanıcı adına göre telefon seçer; diğer hesapların kullandığı modelleri atlar."""
    h = int(hashlib.sha256((username + salt).encode()).hexdigest(), 16)
    avoid = avoid_models or set()
    for i in range(len(DEVICE_POOL)):
        d = DEVICE_POOL[(h + i) % len(DEVICE_POOL)]
        if d["model"] not in avoid:
            return dict(d)
    return dict(DEVICE_POOL[h % len(DEVICE_POOL)])   # havuz doluysa tekrar kullan


def used_models(sessions_dir: Path, except_user: str = "") -> set[str]:
    """Kayıtlı oturum dosyalarındaki telefon modelleri."""
    out = set()
    if not sessions_dir.exists():
        return out
    for f in sessions_dir.glob("*.json"):
        if f.stem == except_user:
            continue
        try:
            out.add(json.loads(f.read_text()).get("device_settings", {}).get("model", ""))
        except (OSError, ValueError):
            pass
    return out


def device_name(device_settings: dict | None) -> str:
    model = (device_settings or {}).get("model", "")
    return DEVICE_NAMES.get(model, model) or "?"
