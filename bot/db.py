"""SQLite depolama.

Tablolar:
  accounts     takip edilen hedef hesaplar (reels'i izlenenler)
  ig_accounts  yorum atan Instagram hesap havuzu
  comments     yorum havuzu
  comment_log  atılan her yorum (hangi hesap, hangi reels)
  reels        bulunan yeni reels'ler (yarım kalan yorumlar yeniden başlatmada sürer)
  settings     ayarlar
"""
import sqlite3
import threading
from pathlib import Path


class DB:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock, self._conn:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    username   TEXT PRIMARY KEY,
                    user_id    TEXT,
                    last_pk    TEXT,
                    active     INTEGER DEFAULT 1,
                    added_at   TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS ig_accounts (
                    username   TEXT PRIMARY KEY,
                    password   TEXT NOT NULL,
                    proxy      TEXT DEFAULT '',
                    sessionid  TEXT DEFAULT '',
                    active     INTEGER DEFAULT 1,
                    added_at   TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS comments (
                    id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS comment_log (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    media_pk  TEXT NOT NULL,
                    target    TEXT,
                    code      TEXT,
                    comment   TEXT,
                    ig_user   TEXT,
                    at        TEXT DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (media_pk, ig_user)
                );
                CREATE TABLE IF NOT EXISTS reels (
                    media_pk  TEXT PRIMARY KEY,
                    media_id  TEXT,
                    target    TEXT,
                    code      TEXT,
                    found_at  TEXT DEFAULT CURRENT_TIMESTAMP,
                    done      INTEGER DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                );
                """
            )
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(accounts)")}
            for col in ("last_checked", "last_error"):
                if col not in cols:
                    self._conn.execute(f"ALTER TABLE accounts ADD COLUMN {col} TEXT")

    def _q(self, sql, args=(), one=False):
        with self._lock, self._conn:
            rows = self._conn.execute(sql, args).fetchall()
        return (rows[0] if rows else None) if one else rows

    def _exists(self, table, key, value) -> bool:
        return self._q(f"SELECT 1 FROM {table} WHERE {key}=?", (value,), one=True) is not None

    # ---------- eski sürümden taşıma ----------
    def migrate_legacy(self, username: str, password: str, proxy: str = "", sessionid: str = ""):
        """Tek hesaplı eski sürümün verisini yeni yapıya taşır (bir kere çalışır)."""
        if self.get("migrated_v2"):
            return
        if username and not self.ig_accounts():
            self.ig_add(username, password, proxy, sessionid)
        has_old = self._q("SELECT name FROM sqlite_master WHERE type='table' AND name='commented'", one=True)
        if has_old and username:
            self._q(
                "INSERT OR IGNORE INTO comment_log(media_pk, target, code, comment, ig_user, at) "
                "SELECT media_pk, username, code, comment, ?, at FROM commented",
                (username,),
            )
        self.set("interval_min", 2)
        self.set("migrated_v2", 1)

    # ---------- hedef hesaplar ----------
    def add_account(self, username: str) -> bool:
        try:
            self._q("INSERT INTO accounts(username) VALUES (?)", (username,))
            return True
        except sqlite3.IntegrityError:
            return False

    def remove_account(self, username: str) -> bool:
        existed = self._exists("accounts", "username", username)
        self._q("DELETE FROM accounts WHERE username=?", (username,))
        return existed

    def accounts(self, only_active=False):
        sql = "SELECT * FROM accounts" + (" WHERE active=1" if only_active else "")
        return self._q(sql + " ORDER BY added_at")

    def update_account(self, username: str, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE accounts SET {cols} WHERE username=?", (*fields.values(), username))

    def set_account_active(self, username: str, active: bool) -> bool:
        existed = self._exists("accounts", "username", username)
        self._q("UPDATE accounts SET active=? WHERE username=?", (int(active), username))
        return existed

    # ---------- Instagram hesap havuzu ----------
    def ig_add(self, username, password, proxy="", sessionid="") -> bool:
        try:
            self._q(
                "INSERT INTO ig_accounts(username, password, proxy, sessionid) VALUES (?,?,?,?)",
                (username, password, proxy or "", sessionid or ""),
            )
            return True
        except sqlite3.IntegrityError:
            return False

    def ig_accounts(self, only_active=False):
        sql = "SELECT * FROM ig_accounts" + (" WHERE active=1" if only_active else "")
        return self._q(sql + " ORDER BY added_at")

    def ig_get(self, username):
        return self._q("SELECT * FROM ig_accounts WHERE username=?", (username,), one=True)

    def ig_update(self, username, **fields) -> bool:
        existed = self._exists("ig_accounts", "username", username)
        if fields:
            cols = ", ".join(f"{k}=?" for k in fields)
            self._q(f"UPDATE ig_accounts SET {cols} WHERE username=?", (*fields.values(), username))
        return existed

    def ig_remove(self, username) -> bool:
        existed = self._exists("ig_accounts", "username", username)
        self._q("DELETE FROM ig_accounts WHERE username=?", (username,))
        return existed

    def ig_rename(self, old, new):
        """Instagram'da kullanıcı adı değişince kayıtları yeni ada taşır (günlük limit, yorum geçmişi korunur)."""
        self._q("UPDATE ig_accounts SET username=? WHERE username=?", (new, old))
        self._q("UPDATE OR IGNORE comment_log SET ig_user=? WHERE ig_user=?", (new, old))

    # ---------- yorum havuzu ----------
    def add_comment(self, text: str):
        self._q("INSERT INTO comments(text) VALUES (?)", (text,))

    def comments(self):
        return self._q("SELECT * FROM comments ORDER BY id")

    def remove_comment(self, cid: int) -> bool:
        existed = self._exists("comments", "id", cid)
        self._q("DELETE FROM comments WHERE id=?", (cid,))
        return existed

    # ---------- reels kuyruğu ----------
    def add_reel(self, media_pk, media_id, target, code) -> bool:
        try:
            self._q("INSERT INTO reels(media_pk, media_id, target, code) VALUES (?,?,?,?)",
                    (media_pk, media_id, target, code))
            return True
        except sqlite3.IntegrityError:
            return False

    def pending_reels(self, max_age_hours=24):
        return self._q("SELECT * FROM reels WHERE done=0 AND found_at >= datetime('now', ?)",
                       (f"-{max_age_hours} hours",))

    def reel_done(self, media_pk):
        self._q("UPDATE reels SET done=1 WHERE media_pk=?", (media_pk,))

    # ---------- yorum kaydı ----------
    def log_comment(self, media_pk, target, code, comment, ig_user):
        self._q(
            "INSERT OR IGNORE INTO comment_log(media_pk, target, code, comment, ig_user) VALUES (?,?,?,?,?)",
            (media_pk, target, code, comment, ig_user),
        )

    def has_commented(self, media_pk, ig_user) -> bool:
        return self._q("SELECT 1 FROM comment_log WHERE media_pk=? AND ig_user=?",
                       (media_pk, ig_user), one=True) is not None

    def comments_on(self, media_pk) -> list[str]:
        return [r["comment"] for r in self._q("SELECT comment FROM comment_log WHERE media_pk=?", (media_pk,))]

    def last_comment_of(self, ig_user) -> str | None:
        row = self._q("SELECT comment FROM comment_log WHERE ig_user=? ORDER BY id DESC LIMIT 1", (ig_user,), one=True)
        return row["comment"] if row else None

    def last_comment_at(self, ig_user) -> str:
        row = self._q("SELECT at FROM comment_log WHERE ig_user=? ORDER BY id DESC LIMIT 1", (ig_user,), one=True)
        return row["at"] if row else ""

    def comment_count_since(self, hours: int, ig_user: str | None = None) -> int:
        sql, args = "SELECT COUNT(*) c FROM comment_log WHERE at >= datetime('now', ?)", [f"-{hours} hours"]
        if ig_user:
            sql += " AND ig_user=?"
            args.append(ig_user)
        return self._q(sql, args, one=True)["c"]

    def total_commented(self) -> int:
        return self._q("SELECT COUNT(*) c FROM comment_log", one=True)["c"]

    def comment_counts(self) -> dict:
        """Hedef başına kaç farklı reels'e yorum atıldı."""
        return {r["target"]: r["c"] for r in
                self._q("SELECT target, COUNT(DISTINCT media_pk) c FROM comment_log GROUP BY target")}

    def recent_log(self, limit=100):
        return self._q("SELECT * FROM comment_log ORDER BY id DESC LIMIT ?", (limit,))

    # ---------- ayarlar ----------
    def get(self, key, default=None):
        row = self._q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        return row["value"] if row else default

    def set(self, key, value):
        self._q(
            "INSERT INTO settings(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
