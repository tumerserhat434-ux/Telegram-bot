"""📱 Telefon modu.

Her hesaba sunucuda ayrı bir Android telefon (redroid, Docker içinde) açılır; içinde sadece
Instagram uygulaması vardır. Bot yorumları gerçek uygulamadan, ekrana dokunarak atar.

Ağ: telefon kendi Docker ağında durur. Sunucudaki iptables kuralları telefonun bütün TCP
trafiğini hesabın proxy'sine giden bir köprüye (gost) yönlendirir, DNS de proxy üzerinden TCP ile
çözülür, geri kalan her şey (UDP vb.) engellenir. Proxy çökerse telefon internetsiz kalır,
sunucunun kendi IP'si asla Instagram'a görünmez.

Instagram'a ilk giriş panelden canlı ekranla, elle yapılır; bot giriş yapmaz.
"""
from __future__ import annotations

import hashlib
import io
import logging
import os
import random
import re
import shutil
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Callable, Optional
from urllib.parse import urlsplit, urlunsplit

log = logging.getLogger(__name__)

IMAGE = os.getenv("PHONE_IMAGE", "redroid/redroid:12.0.0_64only-latest")
GOST_IMAGE = os.getenv("PHONE_GOST_IMAGE", "gogost/gost:3")
PHONE_MEM = os.getenv("PHONE_MEM", "4g")
PHONE_FPS = os.getenv("PHONE_FPS", "30")
PKG = "com.instagram.android"
RID = PKG + ":id/"
MAX_SLOTS = 200
GOST_REV = "sni2"
DOH_HOSTS = ("cloudflare-dns.com", "dns.google", "dns.quad9.net")       # köprü ayarlarının sürümü
SCREEN_W = int(os.getenv("PHONE_WIDTH", "540"))   # redroid ekran genişliği (küçük = daha az çizim, daha akıcı)

# Instagram'ın "işlem engellendi" türü cevapları: hesap dinlendirilir
BLOCK_KEYS = ("try again later", "daha sonra tekrar dene", "we restrict certain activity",
              "belirli etkinlikleri kısıtlıyoruz", "action blocked", "işlem engellendi",
              "we limit how often", "ne sıklıkla yapabileceğini sınırlıyoruz")
# Postun sahibi yorumları kapatmış
CLOSED_KEYS = ("comments on this post have been limited", "commenting has been turned off",
               "comments are turned off", "yorum yapma özelliği kapatıldı", "yorumlar kapatıldı",
               "yorumlar sınırlandırıldı", "bu gönderiye yorum yapma")
GONE_KEYS = ("sorry, this page isn't available", "bu sayfaya ulaşılamıyor", "bu sayfa kullanılamıyor",
             "post isn't available", "gönderi kullanılamıyor", "this post is unavailable")


EDIT_CLASSES = r"android\.widget\.(EditText|AutoCompleteTextView|MultiAutoCompleteTextView)"


class PhoneError(Exception):
    pass


class PhoneUnsupported(PhoneError, AttributeError):
    """Telefon modunda olmayan bir işlem istendi (getattr(..., default) da çalışsın diye AttributeError)."""


# ---------------- yardımcılar ----------------
def run(cmd: list[str], timeout: float = 60, check: bool = True, input: bytes | None = None) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, input=input)
    except FileNotFoundError:
        raise PhoneError(f"'{cmd[0]}' kurulu değil. Sunucuda önce: bash deploy/setup_phones.sh") from None
    except subprocess.TimeoutExpired:
        raise PhoneError(f"Komut zaman aşımına uğradı: {' '.join(cmd[:3])}") from None
    out = (r.stdout or b"").decode("utf-8", "replace")
    if check and r.returncode != 0:
        err = (r.stderr or b"").decode("utf-8", "replace").strip() or out.strip()
        raise PhoneError(f"{' '.join(cmd[:3])}: {err[:300]}")
    return out


def run_bytes(cmd: list[str], timeout: float = 30) -> bytes:
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        raise PhoneError(str(e)) from None
    if r.returncode != 0:
        raise PhoneError((r.stderr or b"").decode("utf-8", "replace")[:300])
    return r.stdout


_ready_cache: dict = {}


def host_problem(backend: str = "") -> str:
    """Sunucu telefon moduna hazır mı? Boş metin = hazır, değilse sebebi (60 sn önbellek)."""
    from . import emulator
    b = backend if backend in ("emu", "redroid") else emulator.backend()
    cached = _ready_cache.get(b)
    if cached and time.time() - cached[0] < 60:
        return cached[1]
    if b == "emu":
        msg = emulator.host_problem()
        _ready_cache[b] = (time.time(), msg)
        return msg
    msg = ""
    if not shutil.which("docker"):
        msg = "Docker kurulu değil"
    elif not shutil.which("adb"):
        msg = "adb kurulu değil"
    elif "binder" not in Path("/proc/filesystems").read_text(errors="ignore"):
        msg = "binder modülü yüklü değil"
    else:
        try:
            import uiautomator2  # noqa: F401
        except ImportError:
            msg = "uiautomator2 kurulu değil"
    if msg:
        msg += ". Sunucuda çalıştır: bash deploy/setup_phones.sh"
    _ready_cache[b] = (time.time(), msg)
    return msg


def gost_forwarder(proxy: str) -> str:
    """Hesabın proxy'sini gost'un anlayacağı biçime çevirir (http / socks5)."""
    from .utils import normalize_proxy
    p = normalize_proxy(proxy)
    if not p:
        raise PhoneError("Telefon modu için hesabın proxy'si olmalı (sunucu IP'si asla kullanılmaz)")
    u = urlsplit(p)
    scheme = {"http": "http", "https": "http", "socks5": "socks5", "socks5h": "socks5",
              "socks": "socks5"}.get(u.scheme.lower())
    if not scheme:
        raise PhoneError(f"Desteklenmeyen proxy türü: {u.scheme}")
    return urlunsplit((scheme, u.netloc, "", "", ""))


def phone_props(device: dict, screen_w: int = 0) -> dict:
    """pick_device çıktısından Android özellikleri ve ekran boyutu."""
    manu = device.get("manufacturer", "samsung")
    manufacturer, _, brand = manu.partition("/")
    brand = brand or manufacturer.lower()
    w, _, h = device.get("resolution", "1080x2400").partition("x")
    w, h = int(w or 1080), int(h or 2400)
    dpi = int(str(device.get("dpi", "420dpi")).rstrip("dpi") or 420)
    sw = screen_w or SCREEN_W
    scale = sw / w
    return {
        "model": device.get("model", "SM-A546B"), "device": device.get("device", "a54x"),
        "manufacturer": manufacturer, "brand": brand,
        "width": sw, "height": int(h * scale) // 2 * 2, "dpi": max(160, int(dpi * scale)),
    }


# ---------------- telefon (konteyner) ----------------
class Phone:
    can_root = True       # redroid zaten root

    def __init__(self, slot: int, username: str, proxy: str, base_dir: Path, device: dict, key: str = ""):
        if not 1 <= slot <= MAX_SLOTS:
            raise PhoneError("Geçersiz telefon numarası")
        self.slot, self.username, self.proxy = slot, username, proxy
        self.base_dir = base_dir
        self.data_dir = base_dir / "data" / (key or username)
        self.device = dict(device)
        self.props = phone_props(device)
        self.net = f"pb-ph{slot}"
        self.gost = f"pb-gost{slot}"
        self.gdns = f"pb-gdns{slot}"     # proxy DNS'e izin vermezse: DNS sunucudan çözülür
        self.dns_mode = ""
        self.name = f"pb-phone{slot}"
        self.subnet = f"172.30.{slot}.0/24"
        self.gw = f"172.30.{slot}.1"
        self.ip = f"172.30.{slot}.2"
        self.adb_port = 5700 + slot
        self.red_port = 12700 + slot
        self.serial = f"127.0.0.1:{self.adb_port}"
        self._size: Optional[tuple[int, int]] = None

    # --- docker ---
    def _exists(self, name: str) -> bool:
        return bool(run(["docker", "ps", "-aq", "-f", f"name=^{name}$"], check=False).strip())

    def running(self) -> bool:
        out = run(["docker", "inspect", "-f", "{{.State.Running}}", self.name], check=False, timeout=15)
        return out.strip() == "true"

    def _ensure_network(self):
        if not run(["docker", "network", "ls", "-q", "-f", f"name=^{self.net}$"], check=False).strip():
            run(["docker", "network", "create", "--subnet", self.subnet, "--gateway", self.gw,
                 "--label", "postbot=1", self.net])

    def _pick_dns(self) -> str:
        """Proxy'nin izin verdiği DNS-over-HTTPS adresini bulur. Hiçbiri olmazsa "" (DNS sunucudan çözülür).
        Siteye bağlantılar yine proxy'den gider ve proxy'ye site adı gönderilir; DNS'i Instagram görmez."""
        import requests
        from .utils import normalize_proxy
        px = normalize_proxy(self.proxy)
        for host in DOH_HOSTS:
            try:
                r = requests.get(f"https://{host}/dns-query", params={"name": "i.instagram.com", "type": "A"},
                                 headers={"accept": "application/dns-json"},
                                 proxies={"http": px, "https": px}, timeout=12)
                if r.status_code < 500:
                    return f"https://{host}/dns-query"
            except Exception as e:  # noqa: BLE001
                log.info("@%s proxy %s adresine izin vermiyor: %s", self.username, host, str(e)[:100])
        return ""

    def _run_bridge(self, name: str, tag: str, args: list[str]):
        if self._exists(name):
            cur = run(["docker", "inspect", "-f", "{{index .Config.Labels \"proxytag\"}}|{{.State.Running}}",
                       name], check=False).strip()
            if cur == f"{tag}|true":
                return
            run(["docker", "rm", "-f", name], check=False)
        run(["docker", "run", "-d", "--name", name, "--network", "host", "--restart", "unless-stopped",
             "--label", "postbot=1", "--label", f"proxytag={tag}", GOST_IMAGE, *args])

    def _start_gost(self):
        fwd = gost_forwarder(self.proxy)
        doh = self._pick_dns()
        self.dns_mode = (f"proxy üzerinden ({doh.split('/')[2]})" if doh else
                         "sunucudan (proxy DNS sitelerine izin vermiyor; bağlantılar yine proxy'den)")
        tag = hashlib.sha256((fwd + GOST_REV + doh).encode()).hexdigest()[:12]   # ayar değişince köprü yenilenir
        args = ["-L", f"red://{self.gw}:{self.red_port}?sniffing=true"]
        if doh:   # DNS proxy üzerinden HTTPS (443) ile: çoğu proxy UDP'yi ve 53 portunu taşımaz
            args += ["-L", f"dns://{self.gw}:53/{doh}"]
        self._run_bridge(self.gost, tag, args + ["-F", fwd])
        if doh:
            run(["docker", "rm", "-f", self.gdns], check=False, timeout=60)
        else:
            self._run_bridge(self.gdns, hashlib.sha256((GOST_REV + "direct").encode()).hexdigest()[:12],
                             ["-L", f"dns://{self.gw}:53/udp://1.1.1.1:53"])

    def _rules(self) -> list[tuple[str, list[str]]]:
        s, g = self.subnet, self.gw
        return [
            # (tablo/zincir, kural): sırayla en üste eklenir
            ("nat PREROUTING", ["-s", s, "!", "-d", s, "-p", "tcp", "-j", "REDIRECT", "--to-ports", str(self.red_port)]),
            ("nat PREROUTING", ["-s", s, "-p", "udp", "--dport", "53", "-j", "DNAT", "--to-destination", f"{g}:53"]),
            ("filter DOCKER-USER", ["-s", s, "!", "-d", s, "-j", "DROP"]),
            ("filter DOCKER-USER", ["-s", s, "-m", "conntrack", "--ctstate", "ESTABLISHED,RELATED", "-j", "RETURN"]),
            ("filter INPUT", ["-s", s, "-d", g, "-p", "tcp", "--dport", str(self.red_port), "-j", "ACCEPT"]),
            ("filter INPUT", ["-s", s, "-d", g, "-p", "udp", "--dport", "53", "-j", "ACCEPT"]),
        ]

    def _rule_list(self) -> list[tuple[str, str, str, list[str]]]:
        """(araç, tablo, zincir, kural) listesi."""
        return [("iptables", *where.split(), rule) for where, rule in self._rules()]

    def _missing_rules(self) -> list:
        return [r for r in self._rule_list()
                if subprocess.run([r[0], "-t", r[1], "-C", r[2], *r[3]], capture_output=True).returncode != 0]

    def _apply_rules(self):
        for tool, table, chain, rule in self._rule_list():
            if subprocess.run([tool, "-t", table, "-C", chain, *rule], capture_output=True).returncode == 0:
                continue
            run([tool, "-t", table, "-I", chain, "1", *rule], timeout=15)

    def _delete_rules(self):
        for tool, table, chain, rule in self._rule_list():
            for _ in range(5):
                if subprocess.run([tool, "-t", table, "-D", chain, *rule], capture_output=True).returncode:
                    break

    def start(self, wait_boot: bool = True):
        problem = host_problem("redroid")
        if problem:
            raise PhoneError(problem)
        self._ensure_network()
        self._start_gost()
        self._apply_rules()      # telefon açılmadan önce: ilk paketten itibaren proxy'den çıksın
        if self._exists(self.name):
            cur = run(["docker", "inspect", "-f", "{{join .Args \" \"}}", self.name], check=False)
            if f"ro.product.model={self.props['model']} " not in cur + " ":   # telefon modeli değişti: konteyneri yeniden kur (veri /data'da kalır, giriş silinmez)
                log.info("@%s telefon modeli değişti, telefon yeniden kuruluyor", self.username)
                run(["docker", "rm", "-f", self.name], check=False, timeout=60)
                self._size = None
        if not self._exists(self.name):
            self.data_dir.mkdir(parents=True, exist_ok=True)
            p = self.props
            run(["docker", "run", "-d", "--name", self.name, "--privileged", "--network", self.net,
                 "--ip", self.ip, "--dns", self.gw, "-p", f"127.0.0.1:{self.adb_port}:5555",
                 # kendiliğinden açılmasın: sunucu yeniden başlayınca önce bot ağ kurallarını koyar, sonra açar
                 "--memory", PHONE_MEM, "--restart", "no", "--label", "postbot=1",
                 "-v", f"{self.data_dir.resolve()}:/data", IMAGE,
                 f"androidboot.redroid_width={p['width']}", f"androidboot.redroid_height={p['height']}",
                 f"androidboot.redroid_dpi={p['dpi']}", f"androidboot.redroid_fps={PHONE_FPS}",
                 "androidboot.redroid_gpu_mode=guest", "androidboot.use_memfd=1",
                 "androidboot.redroid_net_ndns=1", f"androidboot.redroid_net_dns1={self.gw}",
                 f"ro.product.model={p['model']}", f"ro.product.brand={p['brand']}",
                 f"ro.product.manufacturer={p['manufacturer']}", f"ro.product.device={p['device']}",
                 f"ro.product.name={p['device']}"], timeout=120)
        elif not self.running():
            run(["docker", "start", self.name], timeout=60)
        if wait_boot:
            self.wait_boot()

    def stop(self):
        for n in (self.name, self.gost, self.gdns):
            run(["docker", "stop", "-t", "15", n], check=False, timeout=60)

    def remove(self):
        """Konteynerleri ve ağ kurallarını siler; telefonun verisi (giriş, uygulama) diskte kalır."""
        for n in (self.name, self.gost, self.gdns):
            run(["docker", "rm", "-f", n], check=False, timeout=60)
        self._delete_rules()
        run(["docker", "network", "rm", self.net], check=False)

    # --- adb ---
    def adb(self, *args: str, timeout: float = 60, check: bool = True) -> str:
        return run(["adb", "-s", self.serial, *args], timeout=timeout, check=check)

    def shell(self, cmd: str, timeout: float = 60, check: bool = True) -> str:
        return self.adb("shell", cmd, timeout=timeout, check=check)

    def connect(self):
        # Telefon yeniden başlayınca adb eski bağlantıyı "offline" tutar: önce koparıp yeniden bağlan.
        devs = run(["adb", "devices"], timeout=15, check=False)
        line = next((l for l in devs.splitlines() if l.startswith(self.serial)), "")
        if line and not line.rstrip().endswith("device"):
            run(["adb", "disconnect", self.serial], timeout=15, check=False)
        run(["adb", "connect", self.serial], timeout=15, check=False)

    def wait_boot(self, timeout: float = 240):
        end = time.time() + timeout
        while time.time() < end:
            self.connect()
            if self.shell("getprop sys.boot_completed", timeout=10, check=False).strip() == "1":
                return
            time.sleep(4)
        raise PhoneError("Telefon açılmadı (4 dk). Sunucuda: docker logs " + self.name)

    def size(self) -> tuple[int, int]:
        if not self._size:
            m = re.search(r"(\d+)x(\d+)", self.shell("wm size", timeout=10))
            self._size = (int(m.group(1)), int(m.group(2))) if m else (self.props["width"], self.props["height"])
        return self._size

    def screenshot_jpeg(self, max_w: int = 480) -> bytes:
        from PIL import Image
        im = None
        try:
            # sıkıştırmasız (ham) görüntü: telefon PNG'ye çevirmekle uğraşmaz, küçültmeyi bot yapar (yavaş telefonda çok daha hızlı)
            raw = run_bytes(["adb", "-s", self.serial, "exec-out", "screencap"], timeout=20)
            im = self._raw_image(raw)
        except PhoneError as e:
            if "offline" in str(e) or "not found" in str(e) or not self.running():
                pass   # aşağıdaki PNG denemesi anlaşılır hatayı verir
            elif "timed out" in str(e):
                raise PhoneError("Telefon şu an çok meşgul, ekran gelmedi (birkaç saniye sonra tekrar denenir)") from e
            else:
                log.info("ham ekran görüntüsü alınamadı: %s", str(e)[:120])
        if im is not None:
            return self._jpeg(im, max_w)
        try:
            png = run_bytes(["adb", "-s", self.serial, "exec-out", "screencap", "-p"], timeout=20)
        except PhoneError as e:
            if not self.running():
                raise PhoneError("Telefon kapalı / açılıyor, biraz bekle…") from e
            if "offline" in str(e) or "not found" in str(e):
                self.connect()
                raise PhoneError("Telefon açılıyor, bağlanıyor… biraz bekle") from e
            raise
        im = Image.open(io.BytesIO(png)).convert("RGB")
        return self._jpeg(im, max_w)

    @staticmethod
    def _raw_image(raw: bytes):
        """screencap'in ham çıktısı: genişlik, yükseklik, biçim (+ renk uzayı) başlığı ve RGBA pikseller."""
        import struct
        from PIL import Image
        if len(raw) < 16:
            return None
        w, h, fmt = struct.unpack("<III", raw[:12])
        if not (0 < w < 5000 and 0 < h < 5000) or fmt != 1:     # 1 = RGBA_8888
            return None
        head = len(raw) - w * h * 4
        if head not in (12, 16):
            return None
        return Image.frombuffer("RGBA", (w, h), raw[head:], "raw", "RGBA", 0, 1).convert("RGB")

    @staticmethod
    def _jpeg(im, max_w: int) -> bytes:
        if im.width > max_w:
            im = im.resize((max_w, int(im.height * max_w / im.width)))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=70)
        return buf.getvalue()

    def tap(self, xn: float, yn: float):
        w, h = self.size()
        self.shell(f"input tap {int(xn * w)} {int(yn * h)}", timeout=10)

    def swipe(self, x1: float, y1: float, x2: float, y2: float, ms: int = 300):
        w, h = self.size()
        self.shell(f"input swipe {int(x1 * w)} {int(y1 * h)} {int(x2 * w)} {int(y2 * h)} {int(ms)}", timeout=15)

    def key(self, name: str):
        code = {"back": 4, "home": 3, "enter": 66, "del": 67, "apps": 187, "power": 26}.get(name)
        if code is None:
            raise PhoneError("Bilinmeyen tuş")
        self.shell(f"input keyevent {code}", timeout=10)

    def _bridge_addrs(self) -> tuple[str, str]:
        return f"{self.gw}:{self.red_port}", f"{self.gw}:53"

    def root_shell(self, cmd: str, timeout: float = 60, check: bool = True) -> str:
        """Uygulama verisine erişen komutlar. adb kabuğu root olmayabiliyor (uygulama klasörünü boş görüyordu):
        konteynerin içinde doğrudan root olarak çalıştır."""
        return run(["docker", "exec", self.name, "sh", "-c", cmd], timeout=timeout, check=check)

    def bridge_logs(self, tail: int = 400) -> str:
        """gost kayıtları (stderr'e yazar)."""
        try:
            out = b""
            for n in (self.gost, self.gdns):
                r = subprocess.run(["docker", "logs", "--tail", str(tail), n], capture_output=True, timeout=15)
                out += r.stdout + r.stderr
        except (OSError, subprocess.TimeoutExpired):
            return ""
        return out.decode("utf-8", "replace")

    def dns_desc(self) -> str:
        if self.dns_mode:
            return self.dns_mode
        return "sunucudan (proxy DNS sitelerine izin vermiyor)" if self._exists(self.gdns) else "proxy üzerinden"

    def bridge_errors(self, n: int = 3) -> list[str]:
        """Proxy köprüsünün son hataları (proxy reddetti, şifre yanlış vb.)."""
        import json
        out = self.bridge_logs(200)
        errs = []
        for line in out.splitlines():
            try:
                j = json.loads(line)
            except ValueError:
                continue
            if j.get("level") == "error":
                msg = str(j.get("msg", ""))[:160]
                if msg not in errs:
                    errs.append(msg)
        return errs[-n:]

    def diagnose(self) -> list[str]:
        """Ağ testi: hangi adımda koptuğunu gösterir."""
        out = []
        missing = self._missing_rules()
        out.append("1) Yönlendirme kuralları: " + ("tamam ✓" if not missing else f"EKSİK ✗ ({len(missing)})"))
        def port_open(flags: str, addr: str) -> str:
            try:
                return "tamam ✓" if addr in run(["ss", flags], check=False, timeout=10) else "HAYIR ✗"
            except PhoneError:
                return "bilinmiyor"
        red_addr, dns_addr = self._bridge_addrs()
        out.append(f"2) Köprü dinliyor: {port_open('-ltn', red_addr)} · "
                   f"DNS köprüsü: {port_open('-lun', dns_addr)}")
        ping = self.shell("ping -c 1 -W 3 i.instagram.com 2>&1 | head -1", timeout=20, check=False).strip()
        m = re.search(r"\((\d+\.\d+\.\d+\.\d+)\)", ping)
        out.append("3) DNS (adres çözme): " + (f"çalışıyor ✓ ({m.group(1)})" if m else f"ÇALIŞMIYOR ✗ {ping[:80]}"))
        raw = self.shell("printf 'GET / HTTP/1.0\\r\\nHost: api.ipify.org\\r\\n\\r\\n' | nc -w 10 104.26.12.205 443 2>&1 | head -c 300",
                         timeout=25, check=False)
        ok443 = "HTTP/" in raw
        out.append("4) Güvenli (443) bağlantı — Instagram bunu kullanır: " +
                   ("çalışıyor ✓" if ok443 else f"ÇALIŞMIYOR ✗ {' '.join(raw.split())[:60] or 'cevap yok'}"))
        raw80 = self.shell("printf 'GET / HTTP/1.0\\r\\nHost: api.ipify.org\\r\\n\\r\\n' | nc -w 8 104.26.12.205 80 2>&1 | tail -3",
                           timeout=20, check=False)
        ips = re.findall(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", raw80)
        out.append("   80 portu (önemsiz): " + (f"açık ✓ (çıkış IP'si {ips[-1]})" if ips else
                                               "proxy izin vermiyor (sorun değil, Instagram 443 kullanır)"))
        logs = self.bridge_logs(400)
        n_red = sum(1 for l in logs.splitlines() if '"listener":"red' in l and '"msg"' in l and " <> " in l)
        n_dns = sum(1 for l in logs.splitlines() if '"handler":"dns"' in l and " <> " in l)
        out.append(f"5) Köprüye gelen: {n_red} bağlantı, {n_dns} DNS sorgusu (son kayıtlarda)")
        return out

    def crash_log(self) -> str:
        """Son çökmenin sebebi: son "FATAL EXCEPTION" bloğu (süreç, hata, Caused by ve ilk satırlar)."""
        raw = self.shell("logcat -d -b all | grep -A40 'FATAL EXCEPTION' | tail -42", timeout=30, check=False)
        block = raw.split("FATAL EXCEPTION")[-1] if "FATAL EXCEPTION" in raw else ""
        lines, frames = [], 0
        for l in block.splitlines()[1:]:
            t = l.split(": ", 1)[-1].strip() if ": " in l else l.strip()
            if not t:
                continue
            if t.startswith("at "):
                if frames < 3:
                    lines.append(t)
                    frames += 1
            elif "Exception" in t or "Error" in t or t.startswith("Process:") or "Caused by" in t:
                lines.append(t)
                frames = 0
        if not lines:
            raw = self.shell("logcat -d -b main -t 4000 *:E | grep -E 'AndroidRuntime|Caused by|Exception' | tail -40",
                             timeout=30, check=False)
            lines = [l.split(": ", 1)[-1].strip() for l in raw.splitlines()]
        keep = []
        for t in lines:
            if t and t not in keep and "MISSING_INSTANCEID_SERVICE" not in t:
                keep.append(t)
        return " | ".join(keep[:12])[:900]

    def wipe(self):
        """Telefonu sıfırdan kurmak için: konteyneri ve telefonun tüm verisini siler (Instagram girişi de gider)."""
        run(["docker", "rm", "-f", self.name], check=False, timeout=60)
        if self.data_dir.exists():
            import shutil
            shutil.rmtree(self.data_dir, ignore_errors=True)
        marker = self.data_dir.parent / f".{self.username}.setup"
        marker.unlink(missing_ok=True)
        self._size = None

    def repair_app(self, apk: Optional[Path]):
        """Instagram'ı onar, giriş kalır: kapat, önbellek ve derlenmiş kodu sil, aynı APK'yı üstüne yeniden kur."""
        self.shell(f"am force-stop {PKG}", timeout=20, check=False)
        self.shell(f"rm -rf /data/data/{PKG}/cache /data/data/{PKG}/code_cache", timeout=30, check=False)
        self.shell(f"cmd package compile --reset {PKG}", timeout=180, check=False)
        if apk:
            self.install_apk(apk)

    def reset_app(self):
        """Instagram'ın tüm verisini siler (giriş de gider, yeniden giriş gerekir)."""
        self.shell(f"pm clear {PKG}", timeout=60, check=False)
        for perm in ("READ_EXTERNAL_STORAGE", "WRITE_EXTERNAL_STORAGE", "CAMERA", "RECORD_AUDIO"):
            self.shell(f"pm grant {PKG} android.permission.{perm}", timeout=15, check=False)

    GALLERY_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif", ".mp4", ".mov", ".3gp", ".webm"}

    def add_to_gallery(self, path: Path, idx: int = 0) -> str:
        """Panelden gönderilen foto/videoyu telefonun galerisine (Kamera klasörü) koyar.
        Botun paylaşım için koyduğu geçici "pb_" dosyalarından ayrı: otomatik silinmez."""
        ext = path.suffix.lower()
        if ext not in self.GALLERY_EXT:
            raise PhoneError(f"Desteklenmeyen dosya türü: {ext or '?'}")
        if not self.running():
            raise PhoneError("Telefon kapalı: önce telefonu aç")
        video = ext in (".mp4", ".mov", ".3gp", ".webm")
        name = time.strftime(("VID_%Y%m%d_%H%M%S" if video else "IMG_%Y%m%d_%H%M%S")) + f"_{idx}{ext}"
        remote = f"/sdcard/DCIM/Camera/{name}"
        self.shell("mkdir -p /sdcard/DCIM/Camera", timeout=20, check=False)
        self.adb("push", str(path), remote, timeout=300)
        self.shell(f"am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file://{remote}",
                   timeout=20, check=False)
        return name

    def clean_media(self):
        """Botun galeriye koyduğu eski resimleri galeri kaydından da sil (silinmiş dosya kaydı uygulamayı bozmasın)."""
        self.shell("content delete --uri content://media/external/images/media "
                   "--where \"_display_name LIKE 'pb_%'\"; rm -f /sdcard/Pictures/pb_*", timeout=30, check=False)

    def last_exit(self, pkg: str = PKG) -> str:
        """Instagram en son neden kapandı (Android'in kaydı): çökme, bellek yetmedi, kullanıcı/bot kapattı..."""
        out = self.shell(f"dumpsys activity exit-info {pkg}", timeout=20, check=False)
        reasons = {"CRASH": "çöktü", "CRASH_NATIVE": "çöktü (native)", "ANR": "dondu (yanıt vermedi)",
                   "LOW_MEMORY": "BELLEK YETMEDİ", "SIGNALED": "sistem kapattı", "EXIT_SELF": "kendisi kapandı",
                   "USER_REQUESTED": "kapatıldı", "OTHER": "diğer", "PERMISSION_CHANGE": "izin değişti",
                   "DEPENDENCY_DIED": "bağlı servis öldü", "EXCESSIVE_RESOURCE_USAGE": "çok kaynak kullandı",
                   "INITIALIZATION_FAILURE": "açılamadı", "USER_STOPPED": "durduruldu"}
        items = []
        for block in out.split("ApplicationExitInfo")[1:4]:
            m = re.search(r"reason=\d+ \((\w+)\)", block)
            if not m:
                continue
            t = re.search(r"timestamp=(\S+ \S+)", block)
            desc = re.search(r"description=([^\n]+)", block)
            items.append(f"{reasons.get(m.group(1), m.group(1))}"
                         + (f" [{t.group(1)[11:19]}]" if t else "")
                         + (f" ({desc.group(1).strip()[:60]})" if desc and desc.group(1).strip() != "null" else ""))
        return " · ".join(items)

    def open_app(self, pkg: str = PKG):
        self.shell(f"monkey -p {pkg} -c android.intent.category.LAUNCHER 1", timeout=20, check=False)

    def installed(self, pkg: str = PKG) -> bool:
        return f"package:{pkg}" in self.shell(f"pm list packages {pkg}", timeout=20, check=False)

    def install_apk(self, path: Path):
        """Tek APK ya da bölünmüş paket (.apks/.apkm/.xapk/.zip içindeki APK'lar)."""
        if zipfile.is_zipfile(path) and path.suffix.lower() != ".apk":
            with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(path) as z:
                apks = []
                for n in z.namelist():
                    if n.lower().endswith(".apk") and "/" not in n.strip("/"):
                        z.extract(n, td)
                        apks.append(str(Path(td) / n))
                if not apks:
                    raise PhoneError("Paketin içinde APK bulunamadı")
                out = self.adb("install-multiple", "-r", "-g", *apks, timeout=600, check=False)
        else:
            out = self.adb("install", "-r", "-g", str(path), timeout=600, check=False)
        if "Success" not in out:
            hint = (" (Sunucu x86_64: Instagram'ın x86_64 sürümünü indir)"
                    if "NO_MATCHING_ABIS" in out or "abi" in out.lower() else "")
            raise PhoneError(f"Instagram kurulamadı: {out.strip()[-200:]}{hint}")

    def first_setup(self):
        """Animasyonları kapat, ekran hep açık, saat dilimi: otomasyon daha sağlam çalışır."""
        marker = self.data_dir.parent / f".{self.username}.setup"
        if marker.exists():
            return
        for c in ("settings put global window_animation_scale 0",
                  "settings put global transition_animation_scale 0",
                  "settings put global animator_duration_scale 0",
                  "settings put global stay_on_while_plugged_in 7",
                  "settings put system screen_off_timeout 2147483647",
                  "settings put secure show_ime_with_hard_keyboard 1",
                  "setprop persist.sys.timezone Europe/Istanbul",
                  "locksettings set-disabled true"):
            self.shell(c, timeout=15, check=False)
        marker.touch()

    def public_ip(self) -> str:
        """Telefonun internete çıktığı IP (proxy IP'si olmalı)."""
        out = self.shell("printf 'GET / HTTP/1.0\\r\\nHost: api.ipify.org\\r\\n\\r\\n' | nc -w 8 api.ipify.org 80",
                         timeout=20, check=False)
        m = re.findall(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", out)
        if m:
            return m[-1]
        # Çoğu proxy 80 portuna izin vermez: aynı proxy'den güvenli (https) sorup çıkış IP'sini bul.
        # Telefonun tüm trafiği bu proxy'den geçtiği için IP aynıdır.
        try:
            import requests
            from .utils import normalize_proxy
            px = normalize_proxy(self.proxy)
            r = requests.get("https://api.ipify.org", proxies={"http": px, "https": px}, timeout=20)
            ip = r.text.strip()
            if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", ip):
                return ip + " (proxy üzerinden)"
        except Exception as e:  # noqa: BLE001
            log.info("proxy IP sorgusu olmadı: %s", e)
        return ""


def pick_phone_device(key: str) -> dict:
    """Telefon modu için cihaz: Samsung olmayanlardan seçer. Samsung gibi görünen telefonda Instagram
    Samsung'a özel sistem parçalarını arıyor, bu sade Android'de olmadığı için çöküyordu."""
    import hashlib
    from .insta import DEVICE_POOL, pick_device
    d = pick_device(key)
    if not d["manufacturer"].lower().startswith("samsung"):
        return d                      # eskiden seçilen model aynı kalsın (çalışan telefonlar değişmesin)
    pool = [x for x in DEVICE_POOL if not x["manufacturer"].lower().startswith("samsung")]
    h = int(hashlib.sha256(key.encode()).hexdigest(), 16)
    return dict(pool[h % len(pool)])


def phone_key(row) -> str:
    """Telefonun verisi/modeli hangi ada bağlı: kullanıcı adı değişince telefon aynı kalsın diye saklanır."""
    keys = row.keys() if hasattr(row, "keys") else ()
    return (row["phone_key"] if "phone_key" in keys else "") or row["username"]


def make_phone(slot: int, username: str, proxy: str, base_dir: Path, device: dict, key: str = "",
               backend: str = "") -> Phone:
    """Hesapta seçilen telefon türü ("emu"/"redroid"); seçilmemişse sunucuda emülatör kuruluysa emülatör."""
    from . import emulator
    b = backend if backend in ("emu", "redroid") else emulator.backend()
    if b == "emu":
        return emulator.EmuPhone(slot, username, proxy, base_dir, device, key)
    return Phone(slot, username, proxy, base_dir, device, key)


def apk_path(base_dir: Path) -> Optional[Path]:
    d = base_dir / "apk"
    files = sorted(d.glob("instagram.*"), key=lambda p: p.stat().st_mtime, reverse=True) if d.exists() else []
    return files[0] if files else None


# ---------------- Instagram'ı telefondan kullanan "Insta" ----------------
from .phone_actions import PhoneActions  # noqa: E402
class PhoneInsta(PhoneActions):
    """Engine'in hesaptan beklediği arayüzün telefon modu karşılığı: giriş kontrolü, yorum, takip,
    profil düzenleme, gönderi/hikaye paylaşma (bkz. phone_actions)."""
    is_phone = True

    def __init__(self, row, base_dir: Path, notify: Callable[[str], None], device: dict):
        from .insta import CodeWaiter
        self.username = row["username"]
        self.notify = notify
        self.base_dir = base_dir
        self._init_error = ""
        try:
            self.phone = make_phone(int(row["phone_slot"] or 0), self.username, row["proxy"] or "", base_dir,
                                    device, phone_key(row),
                                    (row["phone_backend"] or "") if "phone_backend" in row.keys() else "")
        except PhoneError as e:      # bozuk kayıt tüm botu durdurmasın: hata girişte gösterilir
            self.phone, self._init_error = None, str(e)
        self.codes = CodeWaiter()
        self.session_file = base_dir / f".{self.username}.nosession"
        self.logged_in = False
        self.need_manual = False      # Instagram'a elle giriş yapılması bekleniyor
        self.manual_until = 0.0       # panelden ekran kullanılıyorsa bot dokunmaz
        self.state = "kapalı"
        self._told_manual = False
        self._d = None

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        raise PhoneUnsupported(f"Telefon modunda bu işlem henüz yok ({name})")

    def device_name(self) -> str:
        from .insta import DEVICE_NAMES
        if getattr(self.phone, "is_emu", False):
            return "📱 Android emülatörü"
        m = self.phone.props["model"] if self.phone else "?"
        return "📱 " + DEVICE_NAMES.get(m, m)

    # --- oturumu normal moda aktarma ---
    def export_session(self) -> dict:
        """Telefondaki Instagram uygulamasının oturum anahtarını (IGT:2 / sessionid) okur.
        Dönüş: sessionid, ds_user_id ve API'nin aynı cihaz/uygulama gibi görünmesi için cihaz bilgisi."""
        import base64
        import json as _json
        from urllib.parse import unquote
        from .utils import clean_sessionid
        if self.phone is None or not self.phone.running():
            raise PhoneError("Telefon kapalı: önce telefonu aç ve Instagram'a gir")
        self.phone.root_shell("id", timeout=20)     # veri klasörüne erişim yoksa burada anlaşılır hatayla durur
        app = f"/data/data/{PKG}"
        t0 = time.time()
        # tek geçişte ara; önbellek ve büyük dosyaları (video, resim) atla: yavaş telefonda dakikalarca sürüyordu
        files = (f"find {app} -type f -size -4096k ! -path '*/cache/*' ! -path '*/code_cache/*' "
                 f"! -path '*/app_webview/*' 2>/dev/null")
        found: list[str] = []
        for where in (f"{app}/shared_prefs", app):
            out = self.phone.root_shell(
                f"{files.replace(app, where, 1)} | xargs grep -ohaE 'IGT:2:[A-Za-z0-9+/=_-]{{20,}}' 2>/dev/null | head -50",
                timeout=120, check=False)
            found += re.findall(r"IGT:2:([A-Za-z0-9+/=_-]{20,})", out or "")
            if found:
                break
        log.info("@%s oturum araması %d sn sürdü (%d anahtar)", self.username, int(time.time() - t0), len(found))
        cands: dict[str, tuple[str, str]] = {}
        for tok in found:
            raw = None
            for dec in (base64.b64decode, base64.urlsafe_b64decode):
                try:
                    raw = _json.loads(dec(tok + "=" * (-len(tok) % 4)).decode("utf-8", "ignore"))
                    break
                except Exception:  # noqa: BLE001
                    continue
            if isinstance(raw, dict) and raw.get("sessionid"):
                sid = str(raw["sessionid"])
                cands[sid] = (str(raw.get("ds_user_id") or ""), sid)
        if not cands:
            # yedek yol: sessionid değeri düz yazıyla bir yerde duruyor olabilir (çerez dosyaları)
            out = self.phone.root_shell(f"{files} | xargs grep -ohaE '[0-9]{{6,}}(%3A|:)[A-Za-z0-9]{{8,}}(%3A|:)[0-9]{{1,3}}(%3A|:)[A-Za-z0-9_-]{{10,}}' "
                                   f"2>/dev/null | head -20", timeout=120, check=False)
            for sid in re.findall(r"[0-9]{6,}(?:%3A|:)[A-Za-z0-9]{8,}(?:%3A|:)[0-9]{1,3}(?:%3A|:)[A-Za-z0-9_-]{10,}", out or ""):
                cands[sid] = (sid.split("%3A")[0].split(":")[0], sid)
        if not cands:
            raise PhoneError("Telefonda oturum bulunamadı. Instagram'a telefonda giriş yaptığından emin ol "
                             "(📱 Ekran'da ana sayfa görünmeli), sonra tekrar dene.")
        # birden fazla hesap/oturum varsa en çok geçeni al
        best = max(cands.values(), key=lambda v: found.count(v[1]))
        uid, sid = best
        try:
            sid = clean_sessionid(unquote(sid) if "%" not in sid else sid)
        except ValueError as e:
            raise PhoneError(f"Telefondaki oturum okunamadı: {e}") from e
        uid = uid or sid.split("%3A")[0]
        # API tarafı aynı telefon ve aynı Instagram sürümü gibi görünsün
        dev = {**self.phone.device, "android_version": 31, "android_release": "12"}
        sdk = self.phone.shell("getprop ro.build.version.sdk", timeout=15, check=False).strip()
        rel = self.phone.shell("getprop ro.build.version.release", timeout=15, check=False).strip()
        if sdk.isdigit() and rel:
            dev["android_version"], dev["android_release"] = int(sdk), rel
        if getattr(self.phone, "is_emu", False):    # emülatör kendi modelini söyler: API de aynısını söylesin
            for k, prop in (("model", "ro.product.model"), ("device", "ro.product.device"),
                            ("manufacturer", "ro.product.manufacturer")):
                v = self.phone.shell(f"getprop {prop}", timeout=15, check=False).strip()
                if v:
                    dev[k] = v
        info = self.phone.shell(f"dumpsys package {PKG} | grep -m2 -E 'versionName|versionCode'", timeout=30, check=False)
        m = re.search(r"versionName=([0-9.]+)", info or "")
        c = re.search(r"versionCode=(\d+)", info or "")
        if m and c:
            dev["app_version"], dev["version_code"] = m.group(1), c.group(1)
        log.info("@%s telefondan oturum alındı (kullanıcı %s, %d aday)", self.username, uid, len(cands))
        return {"sessionid": sid, "ds_user_id": uid, "device": dev}

    def touch_manual(self, seconds: float = 90):
        self.manual_until = time.time() + seconds

    # --- uiautomator2 ---
    def ui(self):
        if self._d is None:
            import uiautomator2 as u2
            self.phone.connect()
            self._d = u2.connect(self.phone.serial)
            self._d.settings["wait_timeout"] = 10
        return self._d

    def _first(self, selectors: list[dict], timeout: float = 12):
        d = self.ui()
        end = time.time() + timeout
        while time.time() < end:
            for sel in selectors:
                el = d(**sel)
                if el.exists:
                    return el
            time.sleep(0.6)
        return None

    def page_text(self) -> str:
        try:
            xml = self.ui().dump_hierarchy(compressed=True)
        except Exception:  # noqa: BLE001
            return ""
        return " ".join(re.findall(r'(?:text|content-desc)="([^"]+)"', xml)).lower()

    @staticmethod
    def _pause(a: float = 0.8, b: float = 2.2):
        time.sleep(random.uniform(a, b))

    # --- panelden elle kullanım: uiautomator ile (adb "input" her seferinde yeni program açar, yavaş telefonda saniyeler sürer) ---
    UI_KEYS = {"back": "back", "home": "home", "enter": "enter", "del": "delete", "apps": "recent", "power": "power"}

    def press_key(self, name: str):
        if name not in self.UI_KEYS:
            raise PhoneError("Bilinmeyen tuş")
        try:
            self.ui().press(self.UI_KEYS[name])
        except Exception:  # noqa: BLE001
            self._d = None
            self.phone.key(name)

    def tap_at(self, xn: float, yn: float):
        try:
            w, h = self.phone.size()
            self.ui().click(int(xn * w), int(yn * h))
        except Exception:  # noqa: BLE001
            self._d = None
            self.phone.tap(xn, yn)

    def swipe_at(self, x1: float, y1: float, x2: float, y2: float, ms: int = 300):
        try:
            w, h = self.phone.size()
            self.ui().swipe(int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h), duration=max(0.05, ms / 1000))
        except Exception:  # noqa: BLE001
            self._d = None
            self.phone.swipe(x1, y1, x2, y2, ms)

    def type_text(self, text: str):
        """Paneldeki "Yaz" kutusu: odaktaki alana yapıştırır (Türkçe karakter ve emoji dahil)."""
        self.ui().send_keys(text)

    # --- açılış / giriş ---
    def boot(self):
        if self.phone is None:
            raise PhoneError(self._init_error or "Telefon kaydı bozuk")
        self.state = "açılıyor"
        try:
            self.phone.start()
            self.phone.first_setup()
            self.phone.clean_media()
            if not self.phone.installed():
                apk = apk_path(self.base_dir)
                if not apk:
                    self.state = "Instagram yok"
                    raise PhoneError("Instagram uygulaması yüklenmemiş: panelde telefon ekranından APK yükle")
                self.state = "Instagram kuruluyor"
                self.phone.install_apk(apk)
            self.state = "açık"
        except Exception:
            if self.state in ("açılıyor", "Instagram kuruluyor"):
                self.state = "hata"
            raise

    def check_login(self) -> bool:
        d = self.ui()
        d.app_start(PKG)
        home = [{"resourceId": RID + "tab_bar"}, {"resourceId": RID + "feed_tab"},
                {"descriptionMatches": "(?i)^(home|ana sayfa)$"}]
        login = [{"textMatches": "(?i)^(log in|giriş yap|create new account|yeni hesap oluştur)$"},
                 {"descriptionMatches": "(?i)^(log in|giriş yap)$"}]
        end = time.time() + 25
        while time.time() < end:
            if self._first(home, timeout=1):
                return True
            if self._first(login, timeout=1):
                return False
        return False

    def login(self) -> bool:
        if time.time() < self.manual_until:
            self.need_manual = True   # kullanıcı ekranda çalışıyor, araya girme
            return False
        self.boot()
        if self.check_login():
            self.logged_in, self.need_manual, self._told_manual = True, False, False
            self.state = "açık"
            return True
        self.need_manual, self.state = True, "giriş bekliyor"
        if not self._told_manual:
            self._told_manual = True
            self.notify(f"📱 @{self.username} telefonu açıldı ama Instagram'a giriş yapılmamış.\n"
                        "Panel → Hesaplar → bu hesap → 📱 Ekranı aç'a bas, Instagram'a kendin gir "
                        "(kod/doğrulama gelirse orada geç). Bot girişi birkaç dakika içinde kendisi fark eder.")
        return False

    # --- yorum ---
    def comment_post(self, code: str, kind: str, text: str):
        if time.time() < self.manual_until:
            raise PhoneError("Ekran şu an panelden kullanılıyor")
        try:
            return self._comment_post(code, kind, text)
        except Exception:
            # hata olunca yarım kalan yorum ekranında takılı kalmasın
            if time.time() >= self.manual_until:
                try:
                    self.hide_keyboard()
                    for _ in range(2):
                        self.ui().press("back")
                        time.sleep(0.6)
                except Exception:  # noqa: BLE001
                    pass
            raise

    def _comment_post(self, code: str, kind: str, text: str):
        d = self.ui()
        url = f"https://www.instagram.com/{'reel' if kind == 'reel' else 'p'}/{code}/"
        # önceki denemeden açık kalmış yorum penceresi varsa kapat (yeni post onun arkasında açılıyordu)
        for _ in range(2):
            if self._first(self.COMPOSER_SELS + [{"text": "Comments"}, {"text": "Yorumlar"}], timeout=1) is None:
                break
            self.hide_keyboard()
            d.press("back")
            self._pause(0.6, 1.2)
        self.phone.shell(f"am start -a android.intent.action.VIEW -d '{url}' {PKG}", timeout=20)
        self._pause(3, 6)
        btn_sels = [{"resourceId": RID + "row_feed_button_comment"},
                    {"resourceId": RID + "comment_button"},
                    {"resourceIdMatches": ".*(button_comment|comment_button).*"},
                    {"descriptionMatches": "(?i)^(comment|comments|yorum yap|yorum|yorumlar)$"}]
        btn = self._first(btn_sels, timeout=15)
        if btn is None:
            # uzun görselde butonlar ekranın altında kalabiliyor: biraz kaydırıp tekrar bak
            try:
                w, h = d.window_size()
                d.swipe(w // 2, int(h * 0.7), w // 2, int(h * 0.4), duration=0.3)
            except Exception:  # noqa: BLE001
                pass
            self._pause(1, 2)
            btn = self._first(btn_sels, timeout=6)
        if btn is None:
            self._raise_from_page("Yorum butonu bulunamadı [ekranda: " + self._screen_hint(10) + "]")
        self._pause()
        btn.click()
        self._pause(1.5, 3)
        if not self._fill_comment(text):
            diag = self._input_diag()
            self._raise_from_page("Yorum kutusuna yazılamadı" + (f" [{diag}]" if diag else ""))
        self._pause(1, 2.5)
        send = self._first([{"resourceId": RID + "layout_comment_thread_post_button_click_area"},
                            {"resourceId": RID + "layout_comment_thread_post_button"},
                            {"resourceIdMatches": ".*layout_comment_thread_post_button.*"},
                            {"textMatches": "(?i)^(post|paylaş|gönder)$"},
                            {"descriptionMatches": "(?i)^(post|paylaş|gönder)$"}], timeout=8)
        if send is None:
            self._raise_from_page("Paylaş butonu bulunamadı")
        send.click()
        time.sleep(random.uniform(3, 5))
        page = self.page_text()
        self._check_blocks(page)
        left = ""
        try:
            left = self._field_text()
        except Exception:  # noqa: BLE001
            pass
        if left.strip() and left.strip() == text.strip():
            raise PhoneError("Yorum gönderilemedi (kutuda kaldı)")
        for _ in range(2):
            self._pause(0.5, 1.2)
            d.press("back")

    COMPOSER_SELS = [
        {"resourceIdMatches": ".*layout_comment_thread_edittext.*"},
        {"resourceId": RID + "comment_composer_text_parent"},
        {"textMatches": "(?i)^(add a comment|start the conversation|join the conversation|yorum ekle|sohbeti başlat|sohbete katıl).*"},
        {"descriptionMatches": "(?i)^(add a comment|start the conversation|join the conversation|yorum ekle|sohbeti başlat|sohbete katıl).*"},
    ]

    def _comment_field(self, timeout: float = 4):
        # yeni tasarımda kutu AutoCompleteTextView ve kimliği layout_comment_thread_edittext_r… oluyor
        sels = [{"resourceId": RID + "layout_comment_thread_edittext"},
                {"resourceIdMatches": ".*layout_comment_thread_edittext.*"},
                {"classNameMatches": EDIT_CLASSES, "focused": True},
                {"classNameMatches": EDIT_CLASSES}]
        return self._first(sels, timeout=timeout)

    @staticmethod
    def _norm(t: str) -> str:
        return "".join(ch for ch in (t or "").lower() if ch.isalnum())

    def _field_text(self) -> str:
        try:
            f = self._comment_field(2)
            return (f.get_text() or "") if f is not None else ""
        except Exception:  # noqa: BLE001
            return ""

    def _full(self, text: str) -> bool:
        """Kutuda yorumun TAMAMI var mı (yarım ya da iki kez yazılmış olmasın)."""
        return self._norm(self._field_text()) == self._norm(text)

    def _clear_field(self):
        cur = self._field_text()
        low = cur.lower()
        if not self._norm(cur) or any(k in low for k in ("conversation", "add a comment", "yorum ekle", "sohbet")):
            return                          # boş (gösterilen ipucu yazısı)
        self.phone.shell("input keyevent 123", timeout=10, check=False)           # imleci sona al
        n = min(300, len(cur) + 5)
        self.phone.shell("input keyevent " + " ".join(["67"] * n), timeout=40, check=False)   # sil
        self._pause(0.5, 1)

    def _paste(self, text: str):
        """Panoya koyup tek seferde yapıştırır (harf harf yazınca Instagram yarıda kesiyordu)."""
        self.ui().set_clipboard(text)
        self._pause(0.3, 0.6)
        self.phone.shell("input keyevent 279", timeout=10, check=False)           # KEYCODE_PASTE

    def _quiet_keyboard(self) -> bool:
        """Ekranı kaplamayan klavyeye (uiautomator AdbKeyboard) geçer. Instagram'ın yorum kutusu
        normal klavye açılınca kayboluyordu; bununla kutu hep ekranda kalır, yazı yine klavyeden girer."""
        if getattr(self, "_ime_ok", None) is False:
            return False
        try:
            self.ui().set_input_ime(True)      # zaten seçiliyse hemen döner
            if not getattr(self, "_ime_ok", False):
                log.info("@%s görünmez klavyeye geçildi", self.username)
            self._ime_ok = True
        except Exception as e:  # noqa: BLE001
            log.info("@%s görünmez klavye kurulamadı: %s", self.username, str(e)[:120])
            self._ime_ok = False
        return self._ime_ok

    def _settled_full(self, text: str) -> bool:
        """Yazı tam girdi mi? Klavye kutuyu gizlemiş olabilir: gerekirse klavyeyi indirip yine bakar."""
        if self._full(text):
            self.hide_keyboard()
            return self._full(text)
        self.hide_keyboard()
        self._pause(0.8, 1.5)
        return self._full(text)

    def _fill_comment(self, text: str) -> bool:
        """Yorum kutusuna dokunur, içini temizler, yorumu yazar ve TAMAMININ girdiğini doğrular.
        Postta hiç yorum yoksa kutu "Start the conversation…" yazan farklı bir alan oluyor."""
        d = self.ui()
        ime = self._quiet_keyboard()
        methods = ("ime", "paste", "set") if ime else ("paste", "set", "paste")
        for attempt, how in enumerate(methods):
            self.hide_keyboard()
            field = self._comment_field(5 if attempt == 0 else 3)
            if field is None:
                field = self._first(self.COMPOSER_SELS, timeout=3)
                if field is None:
                    break
            try:
                field.click()
            except Exception:  # noqa: BLE001
                pass
            self._pause(1, 2)
            try:
                if ime:
                    try:
                        d.clear_text()
                    except Exception:  # noqa: BLE001
                        self._clear_field()
                else:
                    self._clear_field()
                self._pause(0.4, 0.8)
                if how == "ime":
                    d.send_keys(text)
                elif how == "paste":
                    self._paste(text)
                else:
                    f = self._comment_field(3)
                    if f is None:
                        continue
                    f.set_text(text)
            except Exception as e:  # noqa: BLE001
                log.info("@%s yorum yazma (%s) olmadı: %s", self.username, how, str(e)[:120])
            self._pause(1.5, 2.5)
            if self._settled_full(text):
                return True
            log.info("@%s kutuda eksik/yanlış yazı (%s): %r", self.username, how, self._field_text()[:80])
        try:
            d.clear_text() if ime else self._clear_field()
        except Exception:  # noqa: BLE001
            pass
        return False

    def _input_diag(self) -> str:
        """Yazılamayınca ekrandaki yazı kutularının özeti (hata mesajına eklenir)."""
        try:
            xml = self.ui().dump_hierarchy(compressed=False)
        except Exception:  # noqa: BLE001
            return ""
        out = []
        for m in re.finditer(r"<node ([^>]*)>", xml):
            at = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
            cls = at.get("class", "").rsplit(".", 1)[-1]
            rid = at.get("resource-id", "").rsplit("/", 1)[-1]
            txt = (at.get("text") or at.get("hint") or at.get("content-desc") or "")[:30]
            if cls in ("EditText", "AutoCompleteTextView") or "comment" in rid or "conversation" in txt.lower() or at.get("focused") == "true":
                out.append(f"{cls}:{rid or '-'}:{txt or '-'}" + (":F" if at.get("focused") == "true" else ""))
        try:
            ims = self.phone.shell("dumpsys input_method | grep -m1 mInputShown", timeout=10, check=False)
            out.append("klavye " + ("açık" if "mInputShown=true" in ims else "kapalı"))
        except Exception:  # noqa: BLE001
            pass
        return " | ".join(out[:8])

    def hide_keyboard(self):
        """Klavye açıksa kapat (yorum kutusu ve Paylaş butonu klavyenin altında kalıyor).
        Klavye kapalıyken Geri'ye basılmaz, yoksa yorum sayfası kapanır."""
        try:
            ims = self.phone.shell("dumpsys input_method | grep -m1 mInputShown", timeout=10, check=False)
            if "mInputShown=true" in ims:
                self.phone.shell("input keyevent 4", timeout=10, check=False)
                self._pause(0.6, 1.2)
        except Exception:  # noqa: BLE001
            pass

    def _typed(self, text: str) -> bool:
        """Yazı kutuya girdi mi? (kutunun içeriği ya da ekrandaki yazılar)"""
        norm = lambda t: "".join(ch for ch in (t or "").lower() if ch.isalnum())  # noqa: E731
        probe = norm(text)[:10]
        if not probe:
            return True
        try:
            for sel in ({"resourceIdMatches": ".*layout_comment_thread_edittext.*"}, {"classNameMatches": EDIT_CLASSES}):
                el = self.ui()(**sel)
                if el.exists and probe in norm(el.get_text()):
                    return True
        except Exception:  # noqa: BLE001
            pass
        return probe in norm(self.page_text())

    def _check_blocks(self, page: str):
        if any(k in page for k in BLOCK_KEYS):
            # engine bunu "kısıtlandı" sayar (hesap dinlenir)
            raise PhoneError("feedback_required: Instagram işlemi engelledi — " + page[:150])
        if any(k in page for k in CLOSED_KEYS):
            raise PhoneError("comments are turned off")

    def _raise_from_page(self, default: str):
        page = self.page_text()
        self._check_blocks(page)
        if any(k in page for k in GONE_KEYS):
            raise PhoneError("Post bulunamadı (silinmiş ya da gizli olabilir)")
        if any(k in page for k in ("log in", "giriş yap")) and "comment" not in page:
            self.logged_in = False
            raise PhoneError("Instagram oturumu kapanmış")
        raise PhoneError(default)

    # --- panel ---
    def info(self) -> dict:
        p = self.phone
        out = {"model": self.device_name(), "state": self.state}
        try:
            out["running"] = p.running()
            if not out["running"] and hasattr(p, "emulator_log"):
                out["log"] = p.emulator_log(10)[-700:]
            if out["running"]:
                p.connect()
                out["android"] = p.shell("getprop ro.build.version.release", timeout=10, check=False).strip()
                out["reported_model"] = p.shell("getprop ro.product.model", timeout=10, check=False).strip()
                out["instagram"] = p.installed()
                focus = p.shell("dumpsys window | grep -m1 mCurrentFocus", timeout=15, check=False).strip()
                out["focus"] = focus.split()[-1].rstrip("}") if focus else ""
                out["crash"] = p.crash_log()
                out["exit"] = p.last_exit()
                out["ip"] = p.public_ip()
                out["bridge"] = p.bridge_errors()
                out["dns"] = p.dns_desc()
                try:
                    out["diag"] = p.diagnose()
                except Exception as e:  # noqa: BLE001
                    out["diag"] = [f"Ağ testi yapılamadı: {e}"]
        except PhoneError as e:
            out["error"] = str(e)
        return out
