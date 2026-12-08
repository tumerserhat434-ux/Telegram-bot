"""Instagram şifrelerini veritabanında şifreli saklar (Fernet).

Anahtar .env'deki SECRET_KEY'den gelir; yoksa data/secret.key dosyası bir kere
oluşturulur. Bu dosyayı kaybedersen kayıtlı şifreler çözülemez, hesapları
panelden yeniden eklemen gerekir.
"""
import os
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken


class Vault:
    def __init__(self, data_dir: Path):
        key = os.getenv("SECRET_KEY", "").strip()
        if not key:
            f = data_dir / "secret.key"
            data_dir.mkdir(parents=True, exist_ok=True)
            if not f.exists():
                f.write_bytes(Fernet.generate_key())
                f.chmod(0o600)
            key = f.read_text().strip()
        self._f = Fernet(key.encode())

    def enc(self, text: str) -> str:
        return self._f.encrypt(text.encode()).decode()

    def dec(self, token: str) -> str:
        try:
            return self._f.decrypt(token.encode()).decode()
        except (InvalidToken, ValueError):
            return ""
