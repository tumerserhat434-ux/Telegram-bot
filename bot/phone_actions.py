"""Telefon modunda gerçek Instagram uygulamasına dokunarak yapılan işler:
takip etme, profil düzenleme (fotoğraf, ad, biyografi, kullanıcı adı, gizli/açık), gönderi ve hikaye paylaşma.

PhoneInsta bu sınıftan türer; ekran bulma/yazma yardımcıları (ui, _first, page_text, hide_keyboard,
_check_blocks, _raise_from_page, _pause) PhoneInsta'dadır.
"""
from __future__ import annotations

import logging
import random
import re
import time
from pathlib import Path

log = logging.getLogger(__name__)

PKG = "com.instagram.android"
RID = PKG + ":id/"


def words(*ws: str) -> list[dict]:
    """Yazısı ya da açıklaması bu kelimelerden biri olan eleman (büyük/küçük harf fark etmez)."""
    rx = "(?i)^(" + "|".join(re.escape(w) for w in ws) + ")$"
    return [{"textMatches": rx}, {"descriptionMatches": rx}]


FOLLOW_WORDS = ("Follow", "Follow back", "Follow Back", "Takip et", "Takip Et", "Sen de takip et",
                "Geri takip et")
ALREADY_WORDS = ("following", "requested", "takip ediliyor", "takiptesin", "istek gönderildi", "istendi")
NOT_NOW = words("Not now", "Not Now", "Şimdi değil", "Skip", "Atla", "Dismiss")
DONE_SELS = [{"resourceId": RID + "action_bar_button_action"}, {"resourceId": RID + "save"},
             *words("Done", "Bitti", "Save", "Kaydet", "Tamam")]
NEXT_SELS = [{"resourceId": RID + "next_button_textview"}, {"resourceId": RID + "next_button_imageview"},
             *words("Next", "İleri", "Sonraki")]
EDIT_FIELD = [{"className": "android.widget.EditText", "focused": True}, {"className": "android.widget.EditText"}]


class PhoneActions:
    # ---------- ortak ----------
    def _begin(self):
        from .phone import PhoneError
        if self.phone is None:
            raise PhoneError(self._init_error or "Telefon kaydı bozuk")
        if time.time() < self.manual_until:
            raise PhoneError("Ekran şu an panelden kullanılıyor")

    def _tap(self, sels: list[dict], timeout: float = 8) -> bool:
        if time.time() < self.manual_until:   # sen ekranı kullanmaya başladın: bot hemen bırakır
            from .phone import PhoneError
            raise PhoneError("Ekran şu an panelden kullanılıyor")
        el = self._first(sels, timeout=timeout)
        if el is None:
            return False
        self._pause(0.5, 1.2)
        el.click()
        return True

    def _dismiss_popups(self):
        """"Şimdi değil" türü tanıtım pencerelerini kapat."""
        for _ in range(2):
            if not self._tap(NOT_NOW, timeout=1.5):
                return
            self._pause(0.8, 1.5)

    def _open_url(self, url: str):
        self.phone.shell(f"am start -a android.intent.action.VIEW -d '{url}' {PKG}", timeout=20)
        self._pause(3, 6)

    HOME_SELS = [{"resourceId": RID + "tab_bar"}, {"resourceId": RID + "feed_tab"},
                 {"resourceId": RID + "profile_tab"}, {"descriptionMatches": "(?i)^(home|ana sayfa)$"}]

    def _fresh_app(self):
        """Instagram'ın alt menülü ana ekranına dön. Uygulamayı kapatmaz. Ana ekrandayken (ya da açılış
        logosundayken) asla Geri'ye basmaz: Instagram ana ekranda Geri'ye basınca uygulamadan çıkar."""
        self._begin()
        d = self.ui()

        def in_app() -> bool:
            try:
                return d.app_current().get("package") == PKG
            except Exception:  # noqa: BLE001
                return True

        if not in_app():
            d.app_start(PKG)
        if self._first(self.HOME_SELS, timeout=12) is None and in_app():
            for _ in range(4):      # bir alt sayfadaysa geri gel (her basıştan sonra ana ekran mı diye bakar)
                d.press("back")
                if self._first(self.HOME_SELS, timeout=4) is not None:
                    break
                if not in_app():
                    break
        if not in_app():
            d.app_start(PKG)
        if self._first(self.HOME_SELS, timeout=20) is None:
            from .phone import PhoneError
            raise PhoneError("Instagram ana ekranı açılmadı. Ekranda: " + self._screen_hint())
        self._pause(1.5, 3)
        self._dismiss_popups()

    def _back(self, n: int = 1):
        for _ in range(n):
            self._pause(0.5, 1.2)
            self.ui().press("back")

    def _label(self, el) -> str:
        try:
            info = el.info
            t = (info.get("text") or info.get("contentDescription") or "").strip()
            if not t:
                ch = el.child(className="android.widget.TextView")
                if ch.exists:
                    t = (ch.get_text() or "").strip()
            return t.lower()
        except Exception:  # noqa: BLE001
            return ""

    def _dialog_text(self) -> str:
        for sel in ({"resourceId": "android:id/message"}, {"resourceId": RID + "igds_alert_dialog_subtitle"},
                    {"resourceId": RID + "dialog_body"}, {"resourceId": RID + "message"}):
            try:
                el = self.ui()(**sel)
                if el.exists:
                    return (el.get_text() or "").strip()
            except Exception:  # noqa: BLE001
                pass
        return ""

    # ---------- takip ----------
    def follow_user(self, username: str) -> str:
        """Profili açıp Takip et'e basar. Dönüş: "done" ya da "already"."""
        from .phone import PhoneError
        self._begin()
        self._open_url(f"https://www.instagram.com/{username}/")
        btn = self._first([{"resourceId": RID + "profile_header_follow_button"}, *words(*FOLLOW_WORDS)], timeout=15)
        if btn is None:
            from .phone import GONE_KEYS
            page = self.page_text()
            self._check_blocks(page)
            if any(k in page for k in GONE_KEYS):
                raise PhoneError(f"@{username} profili bulunamadı (silinmiş ya da adı değişmiş olabilir)")
            self._raise_from_page("Takip butonu bulunamadı")
        before = self._label(btn)
        if any(w == before or before.startswith(w) for w in ALREADY_WORDS):
            self._back()
            return "already"
        self._pause()
        btn.click()
        time.sleep(random.uniform(2, 4))
        self._check_blocks(self.page_text())
        after = self._label(self.ui()(resourceId=RID + "profile_header_follow_button"))
        if after and after == before and any(after == w.lower() for w in FOLLOW_WORDS):
            raise PhoneError("Takip edilemedi (buton değişmedi)")
        self._back()
        return "done"

    def follow(self, user_pk):   # engine telefonda follow_user(kullanıcı adı) çağırır
        from .phone import PhoneUnsupported
        raise PhoneUnsupported("Telefon modunda takip kullanıcı adıyla yapılır")

    # ---------- takip istekleri ----------
    def pending_requests(self) -> tuple[int, bool]:
        """Bildirimler ekranındaki "Takip istekleri" satırından bekleyen istek sayısı.
        "ali + 23 kişi daha" → 24. Satır yoksa 0 (hesap açıksa ya da istek yoksa)."""
        from .phone import PhoneError
        self._begin()
        self._fresh_app()
        if not self._tap([{"descriptionMatches": "(?i)^(notifications|activity|bildirimler|hareketler|etkinlik)$"},
                          {"resourceId": RID + "action_bar_inbox_button"},
                          {"descriptionMatches": "(?i).*(notification|bildirim).*"}], timeout=8):
            raise PhoneError("Bildirimler (kalp) butonu bulunamadı. Ekranda: " + self._screen_hint())
        self._pause(2.5, 4)
        page = self.page_text()
        n = 0
        if any(k in page for k in ("follow requests", "follow request", "takip istekleri", "takip isteği")):
            m = re.search(r"\+\s*([\d.,]+)\s*(others?|kişi|diğer)", page)
            if m:
                n = int(re.sub(r"[.,]", "", m.group(1))) + 1
            else:
                m = re.search(r"(?:follow requests?|takip istekleri?)\D{0,6}([\d.,]+)", page)
                n = int(re.sub(r"[.,]", "", m.group(1))) if m else 1
        self._back()
        return n, False

    # ---------- profil ----------
    def _open_own_profile(self):
        """Alt menüden kendi profiline geç (adresle açmak kullanıcı adı değişince "User not found" veriyor)."""
        from .phone import PhoneError
        self._fresh_app()
        if not self._tap([{"resourceId": RID + "profile_tab"},
                          {"descriptionMatches": "(?i)^(profile|profil)$"}], timeout=4):
            # profil sekmesi alt menünün en sağındadır: alt menünün (ya da Ana sayfa simgesinin) hizasında sağa dokun
            ref = self._first([{"resourceId": RID + "tab_bar"}, {"resourceId": RID + "feed_tab"},
                               {"descriptionMatches": "(?i)^(home|ana sayfa)$"}], timeout=4)
            if ref is None:
                raise PhoneError("Instagram'ın alt menüsü bulunamadı. Ekranda: " + self._screen_hint())
            b = ref.info.get("bounds") or {}
            w, _ = self.phone.size()
            self.ui().click(int(w * 0.9), (b["top"] + b["bottom"]) // 2)
        self._pause(2, 3.5)
        self._dismiss_popups()

    TITLE_SELS = [{"resourceId": RID + "action_bar_large_title_auto_size"}, {"resourceId": RID + "action_bar_large_title"},
                  {"resourceId": RID + "action_bar_title"}, {"resourceId": RID + "action_bar_textview_title"},
                  {"resourceIdMatches": r".*action_bar.*title.*"}]

    def own_username(self) -> str:
        """Telefonda girilmiş Instagram hesabının kullanıcı adı (kendi profilinin başlığından)."""
        from .phone import PhoneError
        self._begin()
        self._open_own_profile()
        for _ in range(3):
            d = self.ui()
            for sel in self.TITLE_SELS:
                try:
                    els = d(**sel)
                    for i in range(min(els.count, 3)):
                        t = (els[i].get_text() or "").strip().lstrip("@").lower()
                        if re.fullmatch(r"[a-z0-9._]{1,30}", t):
                            return t
                except Exception:  # noqa: BLE001
                    continue
            name = self._username_from_header()
            if name:
                return name
            self._pause(1.5, 2.5)
        raise PhoneError("Profilde kullanıcı adı okunamadı. Ekranda: " + self._screen_hint())

    NOT_NAMES = {"posts", "post", "followers", "following", "gönderi", "takipçi", "takip", "edit", "share",
                 "profile", "discover", "people", "grid", "reels", "tagged", "home", "search", "gönderiler"}

    def _username_from_header(self) -> str:
        """Başlığın kimliği tanınmazsa: ekranın üst kısmında, gönderi/takipçi sayılarından önce görünen
        ilk kullanıcı adı biçimindeki yazı."""
        try:
            xml = self.ui().dump_hierarchy(compressed=False)
        except Exception:  # noqa: BLE001
            return ""
        _, h = self.phone.size()
        for m in re.finditer(r'<node[^>]*?\btext="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
            t = m.group(1).strip().lstrip("@").lower()
            top = int(m.group(3))
            if t in ("posts", "gönderi", "gönderiler"):
                break                       # sayılara geldik: kullanıcı adı bunlardan önce olmalı
            if top > h * 0.3 or t in self.NOT_NAMES:
                continue
            if re.fullmatch(r"[a-z0-9._]{1,30}", t) and re.search(r"[a-z]", t):
                return t
        return ""

    def _on_edit_profile(self) -> bool:
        return self._first(words("Bio", "Biyografi"), timeout=1.5) is not None and \
            self._first(words("Name", "Ad", "İsim", "Username", "Kullanıcı adı"), timeout=1.5) is not None

    def _open_edit_profile(self):
        if self._on_edit_profile():     # zaten açık: uygulamayı baştan açma
            return
        self._open_own_profile()
        if not self._tap([{"resourceId": RID + "profile_header_edit_profile_button"},
                          *words("Edit profile", "Edit Profile", "Profili düzenle", "Profili Düzenle")], timeout=12):
            self._raise_from_page("“Profili düzenle” butonu bulunamadı. Ekranda: " + self._screen_hint())
        self._pause(2, 3.5)
        self._dismiss_popups()

    def _screen_hint(self, n: int = 14) -> str:
        """Hata mesajına ekrandaki yazı/açıklamalardan birkaçı (neyin bulunamadığını anlamak için)."""
        try:
            xml = self.ui().dump_hierarchy(compressed=True)
        except Exception:  # noqa: BLE001
            return "?"
        seen = []
        for t in re.findall(r'(?:text|content-desc)="([^"]{1,40})"', xml):
            if t not in seen:
                seen.append(t)
        return ", ".join(seen[:n]) or "boş"

    def _edit_box_near(self, label_top: int):
        """Etiketin altındaki yazı kutusu (düzenleme aynı ekrandaysa) ya da açılan tek kutu."""
        d = self.ui()
        boxes = []
        for _ in range(4):   # ekran geçişi bitmeden sayılırsa eleman kaybolur: oturana kadar tekrar dene
            boxes = []
            try:
                n = d(className="android.widget.EditText").count
                for i in range(n):
                    el = d(className="android.widget.EditText", instance=i)
                    info = el.info
                    boxes.append(((info.get("bounds") or {}).get("top", 0), bool(info.get("focused")), el))
                break
            except Exception:  # noqa: BLE001
                time.sleep(1.5)
        if not boxes:
            return None
        if len(boxes) == 1:
            return boxes[0][2]
        focused = [x for x in boxes if x[1]]
        if focused:
            return focused[0][2]
        below = sorted((x for x in boxes if x[0] >= label_top - 10), key=lambda x: x[0])
        return (below or boxes)[0][2]

    EDIT_ANY = r"android\.widget\.(EditText|AutoCompleteTextView|MultiAutoCompleteTextView)"

    def _box_text(self, field) -> str:
        """Kutudaki yazı. Ekran yavaşsa elde tutulan kutu kaybolabilir: odaktaki kutuyu yeniden bulur."""
        d = self.ui()
        for _ in range(3):
            for el in (field, d(classNameMatches=self.EDIT_ANY, focused=True), d(classNameMatches=self.EDIT_ANY)):
                try:
                    if el is not None and el.exists:
                        return el.get_text() or ""
                except Exception:  # noqa: BLE001
                    continue
            time.sleep(1)
        return ""

    def _replace_text(self, field, value: str) -> str:
        """Kutudaki eski yazıyı tamamen silip yenisini yazar (Instagram'ın klavyeden yazılmış gibi görmesi için).
        Görünmez klavyeyle odaktaki kutuya yazar: ekran yavaşken kutu kaybolsa da yazı yarım kalmaz."""
        norm = lambda t: "".join(ch for ch in (t or "").lower() if ch.isalnum())  # noqa: E731
        d = self.ui()
        try:
            field.click()
        except Exception:  # noqa: BLE001
            pass
        self._pause(0.8, 1.5)
        got = ""
        for attempt in range(3):
            if self._quiet_keyboard() and attempt < 2:
                try:
                    d.clear_text()
                    self._pause(0.4, 0.8)
                    d.send_keys(value)
                except Exception:  # noqa: BLE001
                    pass
            else:
                cur = self._box_text(field)
                self.phone.shell("input keyevent 123", timeout=10, check=False)            # imleci sona al
                n = min(200, len(cur) + 5)
                self.phone.shell("input keyevent " + " ".join(["67"] * n), timeout=30, check=False)   # sil
                self._pause(0.5, 1)
                try:
                    d.send_keys(value)
                except Exception:  # noqa: BLE001
                    try:
                        d(classNameMatches=self.EDIT_ANY, focused=True).set_text(value)
                    except Exception:  # noqa: BLE001
                        pass
            self._pause(1.2, 2)
            got = self._box_text(field)
            if norm(got) == norm(value):
                return got
            try:      # odak kaçtıysa kutuya tekrar dokun
                d(classNameMatches=self.EDIT_ANY).click()
            except Exception:  # noqa: BLE001
                pass
            self._pause(0.8, 1.5)
        return got

    def _edit_text_field(self, labels: tuple[str, ...], value: str, what: str):
        from .phone import PhoneError
        try:
            self._edit_text_field_inner(labels, value, what)
        except PhoneError:
            raise
        except Exception as e:  # noqa: BLE001  (uiautomator: eleman ekran değişirken kayboldu vb.)
            raise PhoneError(f"{what}: ekran beklenmedik şekilde değişti ({type(e).__name__}). "
                             f"Ekranda: {self._screen_hint()}") from e

    def _edit_text_field_inner(self, labels: tuple[str, ...], value: str, what: str):
        from .phone import PhoneError
        norm = lambda t: "".join(ch for ch in (t or "").lower() if ch.isalnum())  # noqa: E731
        self._begin()
        self._open_edit_profile()
        d = self.ui()
        lab = self._first(words(*labels), timeout=10)
        if lab is None:
            try:   # alt tarafta kalmış olabilir
                d(scrollable=True).scroll.to(textMatches=words(*labels)[0]["textMatches"])
            except Exception:  # noqa: BLE001
                pass
            lab = self._first(words(*labels), timeout=4)
        if lab is None:
            raise PhoneError(f"Profil düzenlemede {what} alanı bulunamadı. Ekranda: {self._screen_hint()}")
        label_top = (lab.info.get("bounds") or {}).get("top", 0)
        lab.click()
        self._pause(1.5, 3)
        field = self._edit_box_near(label_top)
        if field is None:
            raise PhoneError(f"{what} kutusu açılmadı. Ekranda: {self._screen_hint()}")
        if norm(self._box_text(field)) == norm(value):     # zaten öyle
            self.hide_keyboard()
            if not self._on_edit_profile():
                self._back()
            return
        got = self._replace_text(field, value)
        if norm(got) != norm(value):
            raise PhoneError(f"{what} kutusuna yazılamadı (kutuda: {got[:40]})")
        self.hide_keyboard()
        if what == "kullanıcı adı":
            self._wait_username_check()
        if not self._tap(DONE_SELS, timeout=8):
            raise PhoneError(f"{what}: Kaydet/Bitti butonu bulunamadı. Ekranda: {self._screen_hint()}")
        time.sleep(random.uniform(2.5, 4))
        # "Kullanıcı adını değiştir?" gibi onaylar
        self._tap(words("Change name", "Change username", "Adı değiştir", "İsmi değiştir", "Kullanıcı adını değiştir",
                        "Change", "Değiştir", "Confirm", "Onayla"), timeout=4)
        time.sleep(random.uniform(1.5, 3))
        page = self.page_text()
        self._check_blocks(page)
        # Hâlâ aynı düzenleme ekranındaysa kaydedilmedi (ör. ad 14 günde 2 kez değişir, kullanıcı adı alınmış)
        still = self._first(EDIT_FIELD, timeout=1.5)
        if still is not None and self._first(DONE_SELS, timeout=1) is not None and not self._on_edit_profile():
            msg = self._dialog_text() or page[:150]
            self._tap(words("OK", "Tamam"), timeout=1)
            self._back(2)
            raise PhoneError(f"{what} kaydedilmedi: {msg}")
        if not self._on_edit_profile():
            self._back()
        # Gerçekten kaydedildi mi: profil düzenleme ekranında yeni değer görünmeli (yavaş telefonda geç yenilenir)
        if self._on_edit_profile():
            for _ in range(4):
                if norm(value)[:20] in norm(self.page_text()):
                    return
                time.sleep(2.5)
            if what == "kullanıcı adı":      # düzenleme ekranı yazıyı göstermeyebilir: profil başlığından bak
                try:
                    if norm(self.own_username()) == norm(value):
                        return
                except PhoneError:
                    pass
            raise PhoneError(f"{what} kaydedilmedi (Instagram eski değeri gösteriyor)")

    TAKEN_KEYS = ("isn't available", "is not available", "not available", "already taken", "is taken",
                  "kullanılamıyor", "alınmış", "kullanımda", "mevcut değil", "can't use", "kullanamazsın")

    def _wait_username_check(self, timeout: float = 25):
        """Instagram yazılan kullanıcı adının boşta olup olmadığını birkaç saniye kontrol eder:
        kontrol bitip onay (Bitti) butonu açılmadan basılırsa ad kaydedilmiyordu."""
        from .phone import PhoneError
        d = self.ui()
        time.sleep(3)
        end, calm = time.time() + timeout, 0
        while time.time() < end:
            page = self.page_text()
            if any(k in page for k in self.TAKEN_KEYS):
                raise PhoneError("kullanıcı adı alınmış ya da kullanılamıyor: " + (self._dialog_text() or page[:120]))
            try:
                busy = d(className="android.widget.ProgressBar").exists
            except Exception:  # noqa: BLE001
                busy = False
            done = self._first(DONE_SELS, timeout=1)
            enabled = True
            try:
                enabled = bool(done.info.get("enabled", True)) if done is not None else False
            except Exception:  # noqa: BLE001
                pass
            calm = calm + 1 if (enabled and not busy) else 0
            if calm >= 2:          # iki kontrol üst üste sakin: kontrol bitti
                return
            time.sleep(1.5)
        log.info("@%s kullanıcı adı kontrolü %d sn'de bitmedi, yine de kaydediliyor", self.username, int(timeout))

    def set_full_name(self, name: str):
        self._edit_text_field(("Name", "Ad", "İsim", "Ad soyad"), name, "ad soyad")

    def set_bio(self, bio: str):
        self._edit_text_field(("Bio", "Biyografi"), bio, "biyografi")

    def edit_profile(self, username: str = "", **_):
        if username:
            self._edit_text_field(("Username", "Kullanıcı adı"), username, "kullanıcı adı")

    def change_picture(self, path: str):
        from .phone import PhoneError
        self._begin()
        self._push_media(path)
        self._open_edit_profile()
        if not self._tap([{"resourceId": RID + "change_avatar_button"},
                          *words("Edit picture or avatar", "Edit picture", "Change profile photo",
                                 "Change Profile Photo", "Resmi veya avatarı düzenle", "Resmi düzenle",
                                 "Profil fotoğrafını değiştir", "Fotoğrafı düzenle")], timeout=10):
            raise PhoneError("“Profil fotoğrafını değiştir” bulunamadı")
        self._pause(1.5, 3)
        if not self._tap(words("New profile picture", "New profile photo", "Choose from library",
                               "Choose from Library", "Yeni profil fotoğrafı", "Kitaplıktan seç", "Galeriden seç"),
                         timeout=8):
            raise PhoneError("“Yeni profil fotoğrafı” seçeneği bulunamadı")
        self._pause(3, 5)
        self._pick_newest_photo()
        # kırpma / filtre ekranlarını İleri-Bitti ile geç, profil düzenlemeye dönünce bitti
        back_home = words("Edit profile", "Edit Profile", "Profili düzenle", "Profili Düzenle")
        for _ in range(5):
            if self._first(words("Name", "Ad", "İsim", "Bio", "Biyografi"), timeout=1.5) and \
                    self._first(back_home, timeout=1.5):
                break
            if not self._tap(NEXT_SELS + DONE_SELS, timeout=6):
                break
            time.sleep(random.uniform(2.5, 4))
        time.sleep(random.uniform(3, 6))   # fotoğraf yükleniyor
        self._check_blocks(self.page_text())
        if not self._on_edit_profile():     # sıradaki düzenleme için profil düzenlemede kal
            self._back()

    def _pick_newest_photo(self):
        """Instagram'ın galerisinde en yeni fotoğrafa (az önce gönderdiğimiz) dokun."""
        el = self._first([{"resourceId": RID + "gallery_grid_item_thumbnail"},
                          {"resourceId": RID + "media_thumbnail_tray_item"},
                          {"resourceId": RID + "gallery_grid_format_thumbnail"}], timeout=8)
        if el is not None:
            el.click()
            self._pause(1.5, 2.5)

    # ---------- gizli / açık hesap ----------
    def _set_privacy(self, private: bool):
        from .phone import PhoneError
        self._begin()
        self._open_own_profile()
        d = self.ui()
        if not self._tap([{"descriptionMatches": "(?i)^(options|seçenekler|menu|menü|settings|ayarlar)$"},
                          {"resourceId": RID + "action_bar_overflow_icon"},
                          {"descriptionMatches": "(?i).*(options|seçenekler|menu|menü).*"}], timeout=8):
            raise PhoneError("Profildeki menü (≡) bulunamadı. Ekranda: " + self._screen_hint())
        self._pause(1.5, 3)
        self._tap(words("Settings and activity", "Settings and privacy", "Ayarlar ve hareketler",
                        "Ayarlar ve gizlilik", "Settings", "Ayarlar"), timeout=6)
        self._pause(2, 3.5)
        rx = "(?i)^(account privacy|hesap gizliliği)$"
        if self._first([{"textMatches": rx}], timeout=4) is None:
            try:
                d(scrollable=True).scroll.to(textMatches=rx)
            except Exception:  # noqa: BLE001
                pass
        if not self._tap([{"textMatches": rx}], timeout=5):
            raise PhoneError("Ayarlarda “Hesap gizliliği” bulunamadı. Ekranda: " + self._screen_hint())
        self._pause(2, 3)
        sw = self._first([{"className": "android.widget.Switch"}, {"className": "android.widget.CompoundButton"},
                          {"checkable": True}], timeout=8)
        if sw is None:
            raise PhoneError("Gizli hesap düğmesi bulunamadı")
        if bool(sw.info.get("checked")) != private:
            sw.click()
            self._pause(1.5, 3)
            self._tap(words("Switch to private", "Switch to Private", "Switch to public", "Switch to Public",
                            "Gizli hesaba geç", "Herkese açık hesaba geç", "Herkese açık yap", "Gizli yap",
                            "Switch", "Geç", "OK", "Tamam"), timeout=5)
            time.sleep(random.uniform(2, 4))
            self._check_blocks(self.page_text())
            sw = self._first([{"className": "android.widget.Switch"}, {"className": "android.widget.CompoundButton"},
                              {"checkable": True}], timeout=4)
            if sw is not None and bool(sw.info.get("checked")) != private:
                raise PhoneError("Gizlilik değişmedi")
        self._back(3)

    def set_private(self):
        self._set_privacy(True)

    def set_public(self):
        self._set_privacy(False)

    def make_creator(self):
        from .phone import PhoneError
        raise PhoneError("telefon modunda profesyonel hesaba geçiş bottan yapılmıyor; "
                         "telefon ekranından Ayarlar → Hesap türü ve araçları'ndan elle yap")

    # ---------- paylaşım ----------
    def _push_media(self, path: str) -> str:
        """Dosyayı telefonun galerisine koyar. Dönüş: content:// adresi (bulunamazsa file://)."""
        ext = Path(path).suffix.lower() or ".jpg"
        name = f"pb_{int(time.time())}{ext}"
        remote = f"/sdcard/Pictures/{name}"
        self.phone.shell("mkdir -p /sdcard/Pictures", timeout=20, check=False)
        self.phone.clean_media()
        self.phone.adb("push", path, remote, timeout=180)
        self.phone.shell(f"am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file://{remote}",
                         timeout=20, check=False)
        for _ in range(12):
            out = self.phone.shell("content query --uri content://media/external/images/media --projection _id "
                                   f"--where \"_display_name='{name}'\"", timeout=20, check=False)
            m = re.search(r"_id=(\d+)", out)
            if m:
                return f"content://media/external/images/media/{m.group(1)}"
            time.sleep(1)
        return f"file://{remote}"

    def _share_component(self, story: bool) -> str:
        if not hasattr(self, "_share_comps"):
            out = self.phone.shell("cmd package query-activities --brief -a android.intent.action.SEND "
                                   f"-t image/jpeg {PKG}", timeout=20, check=False)
            self._share_comps = [l.strip() for l in out.splitlines() if l.strip().startswith(PKG + "/")]
        comps = [c for c in self._share_comps if "direct" not in c.lower()]
        if story:
            hit = [c for c in comps if "story" in c.lower() and "custom" not in c.lower()]
            return hit[0] if hit else PKG + "/com.instagram.share.handleractivity.StoryShareHandlerActivity"
        hit = [c for c in comps if "story" not in c.lower() and "sharehandler" in c.lower()]
        return hit[0] if hit else PKG + "/com.instagram.share.handleractivity.ShareHandlerActivity"

    def _send_to_instagram(self, path: str, story: bool):
        uri = self._push_media(path)
        self._pause(1, 2)
        comp = self._share_component(story)
        self.phone.shell(f"am start -a android.intent.action.SEND -t image/jpeg --eu android.intent.extra.STREAM "
                         f"'{uri}' --grant-read-uri-permission -n {comp}", timeout=20)
        time.sleep(random.uniform(5, 8))
        self._dismiss_popups()

    def upload_story(self, path: str, link: str = "", link_box=None) -> str:
        from .phone import PhoneError
        self._begin()
        self._send_to_instagram(path, story=True)
        share = [{"resourceId": RID + "share_story_button"},
                 *words("Your story", "Your Story", "Hikayen", "Hikâyen", "Hikayende paylaş")]
        if self._first(share, timeout=20) is None:
            self._raise_from_page("Hikaye ekranı açılmadı")
        if link:
            self._add_link_sticker(link, link_box)
        self._close_tray()
        if not self._tap(share, timeout=8):
            raise PhoneError("“Hikayen” butonu bulunamadı")
        time.sleep(random.uniform(2, 3))
        self._tap(words("Share", "Paylaş"), timeout=3)   # bazı sürümler bir kez daha sorar
        time.sleep(random.uniform(6, 10))                 # yükleniyor
        self._check_blocks(self.page_text())
        return ""

    def _add_link_sticker(self, link: str, box):
        from .phone import PhoneError
        d = self.ui()
        if not self._tap([{"descriptionMatches": "(?i)^(stickers?|çıkartmalar?|sticker ekle)$"},
                          {"resourceId": RID + "asset_button"}], timeout=8):
            raise PhoneError("Çıkartma butonu bulunamadı (bağlantı eklenemedi)")
        self._pause(2, 3)
        link_sel = [{"textMatches": "(?i)^(link|bağlantı)$", "className": "android.widget.TextView"},
                    {"descriptionMatches": "(?i)^(link|bağlantı)( sticker| çıkartması)?$"}]
        if not self._tap(link_sel, timeout=4):
            search = self._first([{"resourceId": RID + "row_search_edit_text"},
                                  {"className": "android.widget.EditText"}], timeout=4)
            if search is not None:
                search.set_text("link")
                self._pause(2, 3)
            if not self._tap(link_sel, timeout=6):
                raise PhoneError("Bağlantı çıkartması bulunamadı (hesapta bağlantı çıkartması açık olmayabilir)")
        self._pause(1.5, 3)
        field = self._first(EDIT_FIELD, timeout=8)
        if field is None:
            raise PhoneError("Bağlantı kutusu açılmadı")
        field.set_text(link)
        self._pause(1, 2)
        self.hide_keyboard()
        if not self._tap(DONE_SELS, timeout=6):
            raise PhoneError("Bağlantı çıkartmasında Bitti bulunamadı")
        self._pause(2, 3)
        if box:
            self._move_sticker(link, box)
        self._close_tray()

    def _tray_open(self) -> bool:
        return self._first(words("Location", "Konum"), timeout=1) is not None and \
            self._first(words("Poll", "Anket", "Questions", "Sorular", "Countdown", "Geri sayım"), timeout=1.5) is not None

    def _close_tray(self):
        """Çıkartma listesi açık kaldıysa kapat (Hikayen butonunu örtüyor)."""
        for _ in range(2):
            if not self._tray_open():
                return
            self.ui().press("back")
            self._pause(1, 1.8)

    def _move_sticker(self, link: str, box):
        """Bağlantı çıkartmasını bulup tutarak seçilen yere sürükler.
        Çıkartma bulunamazsa boşluğa kaydırmaz (boşlukta kaydırmak çıkartma listesini açıyor)."""
        from urllib.parse import urlsplit
        try:
            host = urlsplit(link if "//" in link else "https://" + link).hostname or link
            rx = "(?i).*" + re.escape(host[:14]) + ".*"
            el = self._first([{"textMatches": rx}, {"descriptionMatches": rx}], timeout=3)
            if el is None:
                log.info("@%s bağlantı çıkartması ekranda bulunamadı, yerinde bırakıldı", self.username)
                return
            b = el.info.get("bounds") or {}
            sx, sy = (b["left"] + b["right"]) // 2, (b["top"] + b["bottom"]) // 2
            w, h = self.phone.size()
            # hikaye önizlemesi 9:16, ekranın üstünden başlar
            pw = w
            ph = min(h, int(pw * 16 / 9))
            top = max(0, int(h * 0.02)) if ph < h else 0
            tx = int(float(box.get("x", 0.5)) * pw)
            ty = top + int(float(box.get("y", 0.5)) * ph)
            ty = max(int(h * 0.12), min(int(h * 0.85), ty))   # alttaki butonların üstüne gelmesin
            if abs(ty - sy) < h * 0.03 and abs(tx - sx) < w * 0.03:
                return
            self.ui().drag(sx, sy, tx, ty, 0.9)
            self._pause(1, 2)
        except Exception as e:  # noqa: BLE001
            log.info("@%s çıkartma taşınamadı: %s", self.username, e)

    def upload_post(self, path: str, caption: str = "") -> tuple[str, str]:
        from .phone import PhoneError
        self._begin()
        self._send_to_instagram(path, story=False)
        cap_sels = [{"resourceId": RID + "caption_input_text_view"}, {"resourceId": RID + "caption_text_view"},
                    {"textMatches": "(?i)^(write a caption.*|add a caption.*|açıklama yaz.*|açıklama ekle.*)$"}]
        found = None
        for _ in range(4):   # kırpma → filtre → açıklama ekranı
            found = self._first(cap_sels, timeout=4)
            if found is not None:
                break
            if not self._tap(NEXT_SELS, timeout=8):
                break
            time.sleep(random.uniform(2.5, 4))
            self._dismiss_popups()
        if found is None:
            self._raise_from_page("Gönderi açıklama ekranı açılmadı")
        if caption:
            found.set_text(caption)
            self._pause(1, 2)
            self.hide_keyboard()
        share = [{"resourceId": RID + "share_footer_button"}, {"resourceId": RID + "next_button_textview"},
                 *words("Share", "Paylaş")]
        if not self._tap(share, timeout=8):
            raise PhoneError("Paylaş butonu bulunamadı")
        time.sleep(random.uniform(2, 3))
        self._tap(words("OK", "Tamam"), timeout=2)   # "gönderiler artık reels olarak paylaşılıyor" türü bilgi
        time.sleep(random.uniform(8, 14))            # yükleniyor
        self._check_blocks(self.page_text())
        return "", ""
