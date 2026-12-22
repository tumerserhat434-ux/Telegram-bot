"""📱 Telefon modu: Android Studio emülatörü (redroid yerine).

Her hesaba sunucuda ayrı bir Android emülatörü açılır (Google Play hizmetli Android 13, ekransız).
Emülatör KVM ister: sunucuda /dev/kvm olmalı. Kurulum: bash deploy/setup_emulator.sh

Ağ: her telefon kendi Linux kullanıcısıyla (pbemu<numara>) çalışır. iptables bu kullanıcının bütün
TCP trafiğini hesabın proxy'sine giden köprüye (gost) yönlendirir, DNS de köprüden çözülür, geri kalan
her şey (UDP, IPv6, ping) engellenir. Proxy çökerse telefon internetsiz kalır, sunucunun kendi IP'si
Instagram'a görünmez.

Telefonlar bottan ayrı systemd birimleri olarak çalışır (pb-emu<numara>): bot yeniden başlayınca
(güncelleme) telefonlar kapanmaz.
"""
from __future__ import annotations

import hashlib
import logging
import os
import pwd
import shlex
import shutil
import time
from pathlib import Path

from .phone import Phone, PhoneError, gost_forwarder, phone_props, run

log = logging.getLogger(__name__)

SDK = Path(os.getenv("ANDROID_SDK_ROOT", "/opt/android-sdk"))
EMU_API = os.getenv("PHONE_EMU_API", "33")
EMU_TAG = os.getenv("PHONE_EMU_TAG", "google_apis_playstore")
EMU_RAM = int(os.getenv("PHONE_EMU_RAM", "4096"))       # MB
EMU_CORES = int(os.getenv("PHONE_EMU_CORES", "4"))
EMU_WIDTH = int(os.getenv("PHONE_EMU_WIDTH", "540"))    # ekran genişliği: küçük ekran = daha az çizim, daha akıcı
EMU_GPU = os.getenv("PHONE_EMU_GPU", "swiftshader_indirect")
EMU_DIR = Path(os.getenv("PHONE_EMU_DIR", "/var/lib/postbot-phones"))   # /root dışında: telefon kullanıcısı erişebilsin
GOST_BIN = os.getenv("PHONE_GOST_BIN", "/usr/local/bin/gost")
GOST_REV = "emu1"
TIMEZONE = os.getenv("PHONE_TZ", "Europe/Istanbul")

# İlk açılışta kapatılır (silinmez: panelden geri açılabilir). Instagram, Google Play hizmetleri, Play Store,
# WebView, galeri/medya, dosya seçici, klavye, ana ekran ve sistem parçaları açık kalır.
BLOAT = (
    "com.google.android.youtube", "com.google.android.apps.youtube.music", "com.google.android.apps.youtube.kids",
    "com.google.android.gm", "com.google.android.apps.maps", "com.android.chrome",
    "com.google.android.googlequicksearchbox", "com.google.android.apps.googleassistant",
    "com.google.android.apps.photos", "com.google.android.apps.docs", "com.google.android.calendar",
    "com.google.android.contacts", "com.google.android.dialer", "com.google.android.apps.messaging",
    "com.google.android.deskclock", "com.android.camera2", "com.google.android.GoogleCamera",
    "com.google.android.videos", "com.google.android.music", "com.google.android.apps.wellbeing",
    "com.google.android.apps.tachyon", "com.google.android.apps.subscriptions.red",
    "com.google.android.apps.restore", "com.google.android.feedback", "com.google.android.apps.wallpaper",
    "com.google.android.apps.safetyhub", "com.google.android.apps.nbu.files", "com.google.android.apps.magazines",
    "com.google.android.keep", "com.google.android.apps.recorder", "com.google.android.apps.podcasts",
    "com.google.android.apps.chromecast.app", "com.google.android.apps.walletnfcrel",
    "com.google.android.projection.gearhead", "com.google.android.apps.turbo", "com.google.android.as",
    "com.google.android.apps.photosgo", "com.google.android.apps.searchlite", "com.google.android.apps.assistant",
    "com.android.email", "com.android.calendar", "com.android.contacts", "com.android.dialer",
    "com.android.messaging", "com.android.deskclock", "com.android.music", "com.android.gallery3d",
)


def emulator_bin() -> Path:
    return SDK / "emulator" / "emulator"


def sysimg_rel() -> str:
    return f"system-images/android-{EMU_API}/{EMU_TAG}/x86_64/"


def backend() -> str:
    """"emu" (Android emülatörü) ya da "redroid". PHONE_BACKEND ile zorlanabilir; yoksa emülatör kuruluysa o."""
    b = os.getenv("PHONE_BACKEND", "").strip().lower()
    if b in ("emu", "redroid"):
        return b
    return "emu" if emulator_bin().exists() else "redroid"


def host_problem() -> str:
    msg = ""
    if not emulator_bin().exists():
        msg = "Android emülatörü kurulu değil"
    elif not (SDK / sysimg_rel()).exists():
        msg = f"Android sistem görüntüsü yok ({sysimg_rel()})"
    elif not Path("/dev/kvm").exists():
        msg = "Sunucuda KVM (/dev/kvm) yok: emülatör çalışmaz"
    elif not shutil.which("adb"):
        msg = "adb kurulu değil"
    elif not Path(GOST_BIN).exists():
        msg = "Proxy köprüsü (gost) kurulu değil"
    elif not shutil.which("systemd-run"):
        msg = "systemd-run yok"
    else:
        try:
            import uiautomator2  # noqa: F401
        except ImportError:
            msg = "uiautomator2 kurulu değil"
    if msg:
        msg += ". Sunucuda çalıştır: bash deploy/setup_emulator.sh"
    return msg


def unit_active(unit: str) -> bool:
    return run(["systemctl", "is-active", unit], check=False, timeout=15).strip() in ("active", "activating")


def unit_desc(unit: str) -> str:
    return run(["systemctl", "show", "-p", "Description", "--value", unit], check=False, timeout=15).strip()


def stop_unit(unit: str, timeout: float = 120):
    run(["systemctl", "stop", unit], check=False, timeout=timeout)
    run(["systemctl", "reset-failed", unit], check=False, timeout=15)


def start_unit(unit: str, cmd: list[str], desc: str, user: str = "", env: dict | None = None,
               props: tuple[str, ...] = ()):
    """Bottan bağımsız çalışan geçici systemd birimi (bot yeniden başlayınca kapanmaz)."""
    stop_unit(unit, timeout=60)
    args = ["systemd-run", f"--unit={unit}", f"--description={desc}", "--collect", "--quiet"]
    if user:
        args += [f"--uid={user}", f"--gid={user}", "-p", "SupplementaryGroups=kvm"]
    for k, v in (env or {}).items():
        args.append(f"--setenv={k}={v}")
    for p in props:
        args += ["-p", p]
    run(args + cmd, timeout=30)


class EmuPhone(Phone):
    is_emu = True
    # Google Play'li Android'de "adb root" yok: uygulama verisi (oturum) okunamaz
    can_root = "playstore" not in EMU_TAG

    def __init__(self, slot: int, username: str, proxy: str, base_dir: Path, device: dict, key: str = ""):
        super().__init__(slot, username, proxy, base_dir, device, key)
        self.key = key or username
        self.props = phone_props(device, EMU_WIDTH)
        self.data_dir = EMU_DIR / self.key
        self.user = f"pbemu{slot}"
        self.unit = f"pb-emu{slot}"
        self.gost_unit = f"pb-gost{slot}"
        self.gdns_unit = f"pb-gdns{slot}"
        self.name = self.unit
        # emülatör konsolu (çift), adb bir fazlası. 5554-5584 arasını adb kendisi bulur ("emulator-5554"):
        # adb yeniden başlasa da bağlantı kaybolmaz. 16'dan sonraki telefonlar adb connect ile bağlanır.
        if slot <= 16:
            self.console_port = 5552 + 2 * slot
            self.serial = f"emulator-{self.console_port}"
        else:
            self.console_port = 6000 + 2 * slot
            self.serial = f"127.0.0.1:{self.console_port + 1}"
        self.adb_port = self.console_port + 1
        self.red_port = 12700 + slot
        self.dns_ip = f"127.0.77.{slot}"              # telefona özel DNS köprüsü (loopback)

    # --- durum ---
    def running(self) -> bool:
        return unit_active(self.unit)

    def connect(self):
        """Açılış sırasında adb bağlantısı takılabilir: zaman aşımı hata sayılmaz, tekrar denenir."""
        try:
            run(["adb", "start-server"], timeout=20, check=False)
            if self.serial.startswith("emulator-"):
                return
            super().connect()
        except PhoneError as e:
            log.info("@%s adb bağlantısı bekleniyor: %s", self.username, e)

    def adb_state(self) -> str:
        try:
            out = run(["adb", "devices"], timeout=15, check=False)
        except PhoneError:
            return "?"
        line = next((l for l in out.splitlines() if l.startswith(self.serial + "\t")), "")
        return line.split("\t")[-1].strip() if line else "yok"

    def _exists(self, name: str) -> bool:
        return unit_active(name)

    # --- ağ ---
    def _rule_list(self):
        u, lo = self.user, "127.0.0.0/8"
        return [
            # sırayla en üste eklenir: önce DROP, sonra (onun üstüne) yönlendirme
            ("iptables", "filter", "OUTPUT", ["-m", "owner", "--uid-owner", u, "!", "-d", lo, "-j", "DROP"]),
            ("iptables", "nat", "OUTPUT", ["-m", "owner", "--uid-owner", u, "-p", "tcp", "!", "-d", lo,
                                           "-j", "REDIRECT", "--to-ports", str(self.red_port)]),
            ("ip6tables", "filter", "OUTPUT", ["-m", "owner", "--uid-owner", u, "!", "-d", "::1", "-j", "DROP"]),
        ]

    def _bridge_addrs(self) -> tuple[str, str]:
        return f"127.0.0.1:{self.red_port}", f"{self.dns_ip}:53"

    def _bridge(self, unit: str, tag: str, args: list[str]):
        desc = f"postbot proxy köprüsü {tag}"
        if unit_active(unit) and unit_desc(unit) == desc:
            return
        start_unit(unit, [GOST_BIN, *args], desc, props=("Restart=always", "RestartSec=3"))

    def _start_gost(self):
        fwd = gost_forwarder(self.proxy)
        doh = self._pick_dns()
        self.dns_mode = (f"proxy üzerinden ({doh.split('/')[2]})" if doh else
                         "sunucudan (proxy DNS sitelerine izin vermiyor; bağlantılar yine proxy'den)")
        tag = hashlib.sha256((fwd + GOST_REV + doh + str(self.slot)).encode()).hexdigest()[:12]
        args = ["-L", f"red://127.0.0.1:{self.red_port}?sniffing=true"]
        if doh:
            args += ["-L", f"dns://{self.dns_ip}:53/{doh}"]
        self._bridge(self.gost_unit, tag, args + ["-F", fwd])
        if doh:
            stop_unit(self.gdns_unit)
        else:
            self._bridge(self.gdns_unit, hashlib.sha256((GOST_REV + "direct" + str(self.slot)).encode()).hexdigest()[:12],
                         ["-L", f"dns://{self.dns_ip}:53/udp://1.1.1.1:53"])

    def dns_desc(self) -> str:
        if self.dns_mode:
            return self.dns_mode
        return "sunucudan (proxy DNS sitelerine izin vermiyor)" if unit_active(self.gdns_unit) else "proxy üzerinden"

    def bridge_logs(self, tail: int = 400) -> str:
        out = ""
        for u in (self.gost_unit, self.gdns_unit):
            out += run(["journalctl", "-u", u, "-n", str(tail), "-o", "cat", "--no-pager"], check=False, timeout=20)
        return out

    # --- kurulum ---
    def _ensure_user(self):
        try:
            pwd.getpwnam(self.user)
        except KeyError:
            run(["groupadd", "-f", "--system", "kvm"], check=False, timeout=30)
            run(["useradd", "--system", "--user-group", "--no-create-home", "--shell", "/usr/sbin/nologin",
                 "--groups", "kvm", self.user], timeout=30)
        run(["usermod", "-aG", "kvm", self.user], check=False, timeout=30)

    def _adb_key(self) -> str:
        """Sunucudaki adb anahtarı: emülatör bu anahtara güvensin (Play'li Android onay ister)."""
        key = Path.home() / ".android" / "adbkey"
        if not key.with_suffix(".pub").exists():
            key.parent.mkdir(parents=True, exist_ok=True)
            run(["adb", "keygen", str(key)], check=False, timeout=30)
            run(["adb", "kill-server"], check=False, timeout=15)
        try:
            return key.with_suffix(".pub").read_text()
        except OSError:
            return ""

    def avd_config(self) -> dict:
        p = self.props
        return {
            "AvdId": "phone", "avd.ini.displayname": "phone", "avd.ini.encoding": "UTF-8",
            "PlayStore.enabled": "true" if "playstore" in EMU_TAG else "false",
            "abi.type": "x86_64", "hw.cpu.arch": "x86_64", "hw.cpu.ncore": str(EMU_CORES),
            "image.sysdir.1": sysimg_rel(), "tag.id": EMU_TAG,
            "tag.display": "Google Play" if "playstore" in EMU_TAG else "Google APIs",
            "hw.ramSize": str(EMU_RAM), "vm.heapSize": "512", "disk.dataPartition.size": "8G",
            "hw.lcd.width": str(p["width"]), "hw.lcd.height": str(p["height"]), "hw.lcd.density": str(p["dpi"]),
            "hw.keyboard": "yes", "hw.mainKeys": "no", "hw.dPad": "no", "hw.trackBall": "no",
            "hw.gpu.enabled": "yes", "hw.gpu.mode": EMU_GPU,
            "hw.camera.back": "none", "hw.camera.front": "none", "hw.audioInput": "no", "hw.audioOutput": "no",
            "hw.accelerometer": "yes", "hw.gyroscope": "yes", "hw.gps": "yes", "hw.battery": "yes",
            "hw.sensors.proximity": "yes", "hw.sensors.orientation": "yes", "hw.sensors.light": "yes",
            "hw.sdCard": "no", "fastboot.forceColdBoot": "yes", "showDeviceFrame": "no",
        }

    def _ensure_avd(self):
        avd_home = self.data_dir / "avd"
        avd = avd_home / "phone.avd"
        avd.mkdir(parents=True, exist_ok=True)
        cfg_path = avd / "config.ini"
        old = {}
        if cfg_path.exists():
            for line in cfg_path.read_text(errors="ignore").splitlines():
                k, _, v = line.partition("=")
                old[k.strip()] = v.strip()
        cfg = {**old, **self.avd_config()}
        cfg_path.write_text("".join(f"{k}={v}\n" for k, v in cfg.items()))
        (avd_home / "phone.ini").write_text(
            f"avd.ini.encoding=UTF-8\npath={avd.resolve()}\npath.rel=avd/phone.avd\ntarget=android-{EMU_API}\n")
        # zorla kapatılan emülatör kilit dosyalarını bırakır: yenisi "bu telefon zaten açık" deyip kapanıyordu
        for lock in avd.glob("*.lock"):
            if lock.is_dir():
                shutil.rmtree(lock, ignore_errors=True)
            else:
                lock.unlink(missing_ok=True)
        # boş konsol anahtarı: bot telefonu "adb emu kill" ile düzgün kapatabilsin
        (self.data_dir / ".emulator_console_auth_token").write_text("")
        emu_home = self.data_dir / ".android"
        emu_home.mkdir(parents=True, exist_ok=True)
        pub = self._adb_key()
        if pub:
            (emu_home / "adbkey.pub").write_text(pub)
        EMU_DIR.mkdir(parents=True, exist_ok=True)
        os.chmod(EMU_DIR, 0o755)
        run(["chown", "-R", f"{self.user}:{self.user}", str(self.data_dir)], timeout=120)

    def emulator_cmd(self) -> list[str]:
        return [str(emulator_bin()), "-avd", "phone", "-no-window", "-no-audio", "-no-boot-anim",
                "-no-snapshot", "-gpu", EMU_GPU, "-ports", f"{self.console_port},{self.adb_port}",
                "-dns-server", self.dns_ip, "-timezone", TIMEZONE, "-memory", str(EMU_RAM),
                "-cores", str(EMU_CORES), "-accel", "on"]

    def start(self, wait_boot: bool = True):
        problem = host_problem()
        if problem:
            raise PhoneError(problem)
        self._ensure_user()
        self._start_gost()
        self._apply_rules()      # telefon açılmadan önce: ilk paketten itibaren proxy'den çıksın
        sig = f"telefon {self.console_port} r{EMU_RAM}c{EMU_CORES}w{self.props['width']}"     # ayar değişince telefon yeniden açılır
        desc = f"postbot {sig} @{self.username}"
        if self.running() and f"{sig} " not in unit_desc(self.unit) + " ":
            log.info("@%s emülatörü eski ayarlarla açık, yeniden başlatılıyor", self.username)
            self._graceful_stop()
        if not self.running():
            self._ensure_avd()
            self._size = None
            env = {"HOME": str(self.data_dir), "ANDROID_SDK_ROOT": str(SDK), "ANDROID_HOME": str(SDK),
                   "ANDROID_AVD_HOME": str(self.data_dir / "avd"),
                   "ANDROID_EMULATOR_HOME": str(self.data_dir / ".android"),
                   "ANDROID_USER_HOME": str(self.data_dir / ".android"),
                   "QT_QPA_PLATFORM": "offscreen"}
            # emülatör çökerse (SEGV) systemd 15 sn sonra kendisi yeniden açar; önce çökmenin bıraktığı kilitleri siler.
            # Bot "adb emu kill" ile düzgün kapatınca çıkış kodu 0 olur, yeniden açılmaz.
            avd = shlex.quote(str(self.data_dir / "avd" / "phone.avd"))
            cmd = ["/bin/sh", "-c", f"rm -rf {avd}/*.lock; exec " + " ".join(shlex.quote(c) for c in self.emulator_cmd())]
            start_unit(self.unit, cmd, desc, user=self.user, env=env,
                       props=("Restart=on-failure", "RestartSec=15", "TimeoutStopSec=60", "KillMode=mixed"))
            log.info("@%s emülatörü başlatıldı (%s)", self.username, self.unit)
        if wait_boot:
            self.wait_boot()

    def wait_boot(self, timeout: float = 420):
        end = time.time() + timeout
        while time.time() < end:
            if not self.running():
                tail = " | ".join(l.strip() for l in self.emulator_log(6).splitlines() if l.strip())[-400:]
                raise PhoneError(f"Emülatör kapandı: {tail or 'kayıt yok'} (sunucuda: journalctl -u {self.unit} -n 50)")
            self.connect()
            try:
                if self.shell("getprop sys.boot_completed", timeout=15, check=False).strip() == "1":
                    return
            except PhoneError:
                pass
            time.sleep(5)
        state = self.adb_state()
        hint = " (adb anahtarı onaylanmadı)" if state == "unauthorized" else ""
        raise PhoneError(f"Telefon açılmadı (7 dk, adb: {state}{hint}). Sunucuda bak: journalctl -u {self.unit} -n 50")

    def _graceful_stop(self):
        """Önce Android'i düzgün kapat (veri bozulmasın, kilit kalmasın), olmazsa systemd kapatır."""
        if not self.running():
            return
        try:
            self.adb("emu", "kill", timeout=15, check=False)
        except PhoneError:
            pass
        for _ in range(20):
            if not self.running():
                break
            time.sleep(1.5)
        stop_unit(self.unit)

    def stop(self):
        self._graceful_stop()
        for u in (self.gost_unit, self.gdns_unit):
            stop_unit(u)

    def remove(self):
        """Telefonu ve ağ kurallarını kaldırır; telefonun verisi (giriş, uygulama) diskte kalır."""
        self.stop()
        self._delete_rules()

    def wipe(self):
        self._graceful_stop()
        if self.data_dir.exists():
            shutil.rmtree(self.data_dir, ignore_errors=True)
        self._marker().unlink(missing_ok=True)
        self._size = None

    def _marker(self) -> Path:
        return EMU_DIR / f".{self.key}.setup"

    def root_shell(self, cmd: str, timeout: float = 60, check: bool = True) -> str:
        if self.shell("id -u", timeout=15, check=False).strip() != "0":
            out = self.adb("root", timeout=30, check=False)
            if "production" in out or "cannot" in out:
                raise PhoneError("Bu telefonda (Google Play'li Android) uygulama verisine erişilemiyor, "
                                 "oturum telefondan alınamaz")
            time.sleep(3)
            self.connect()
            time.sleep(2)
        return self.shell(cmd, timeout=timeout, check=check)

    def first_setup(self):
        marker = self._marker()
        if marker.exists():
            return
        for c in ("settings put global window_animation_scale 0",
                  "settings put global transition_animation_scale 0",
                  "settings put global animator_duration_scale 0",
                  "settings put global stay_on_while_plugged_in 7",
                  "settings put system screen_off_timeout 2147483647",
                  "settings put secure show_ime_with_hard_keyboard 1",
                  "settings put global package_verifier_user_consent -1",
                  "locksettings set-disabled true",
                  "input keyevent 82"):
            self.shell(c, timeout=15, check=False)
        self.disable_bloat()
        marker.touch()

    def disable_bloat(self) -> int:
        """Instagram için gereksiz uygulamaları kapatır (silmez). Kapatılan sayısı."""
        have = set(self.shell("pm list packages -e", timeout=30, check=False).replace("package:", "").split())
        todo = [p for p in BLOAT if p in have]
        if todo:
            script = "; ".join(f"pm disable-user --user 0 {p} >/dev/null 2>&1" for p in todo)
            self.shell(script, timeout=180, check=False)
        log.info("@%s telefonda %d gereksiz uygulama kapatıldı", self.username, len(todo))
        return len(todo)

    def enable_bloat(self) -> int:
        """Kapatılan uygulamaları geri açar."""
        off = set(self.shell("pm list packages -d", timeout=30, check=False).replace("package:", "").split())
        todo = [p for p in BLOAT if p in off]
        if todo:
            self.shell("; ".join(f"pm enable {p} >/dev/null 2>&1" for p in todo), timeout=180, check=False)
        return len(todo)

    def repair_app(self, apk):
        self.shell("am force-stop com.instagram.android", timeout=20, check=False)
        self.shell("pm trim-caches 999G", timeout=60, check=False)
        self.shell("cmd package compile --reset com.instagram.android", timeout=180, check=False)
        if apk:
            self.install_apk(apk)

    def emulator_log(self, n: int = 30) -> str:
        return run(["journalctl", "-u", self.unit, "-n", str(n), "-o", "cat", "--no-pager"], check=False, timeout=20)

