"""Basit SQLite depolama: takip edilen hesaplar, yorum havuzu, ayarlar, log."""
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
                    last_pk    TEXT,          -- en son görülen reels pk (baseline)
                    active     INTEGER DEFAULT 1,
                    added_at   TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS comments (
                    id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS commented (
                    media_pk  TEXT PRIMARY KEY,
                    username  TEXT,
                    code      TEXT,
                    comment   TEXT,
                    at        TEXT DEFAULT CURRENT_TIMESTAMP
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
            cur = self._conn.execute(sql, args)
            rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows

    # --- accounts ---
    def add_account(self, username: str) -> bool:
        try:
            self._q("INSERT INTO accounts(username) VALUES (?)", (username,))
            return True
        except sqlite3.IntegrityError:
            return False

    def remove_account(self, username: str) -> bool:
        before = self._q("SELECT 1 FROM accounts WHERE username=?", (username,), one=True)
        self._q("DELETE FROM accounts WHERE username=?", (username,))
        return before is not None

    def accounts(self, only_active=False):
        sql = "SELECT * FROM accounts"
        if only_active:
            sql += " WHERE active=1"
        return self._q(sql + " ORDER BY added_at")

    def update_account(self, username: str, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE accounts SET {cols} WHERE username=?", (*fields.values(), username))

    # --- comments ---
    def add_comment(self, text: str):
        self._q("INSERT INTO comments(text) VALUES (?)", (text,))

    def comments(self):
        return self._q("SELECT * FROM comments ORDER BY id")

    def remove_comment(self, cid: int) -> bool:
        before = self._q("SELECT 1 FROM comments WHERE id=?", (cid,), one=True)
        self._q("DELETE FROM comments WHERE id=?", (cid,))
        return before is not None

    # --- commented log ---
    def was_commented(self, media_pk: str) -> bool:
        return self._q("SELECT 1 FROM commented WHERE media_pk=?", (media_pk,), one=True) is not None

    def mark_commented(self, media_pk, username, code, comment):
        self._q(
            "INSERT OR IGNORE INTO commented(media_pk, username, code, comment) VALUES (?,?,?,?)",
            (media_pk, username, code, comment),
        )

    def comment_counts(self) -> dict:
        return {r["username"]: r["c"] for r in
                self._q("SELECT username, COUNT(*) c FROM commented GROUP BY username")}

    def total_commented(self) -> int:
        return self._q("SELECT COUNT(*) c FROM commented", one=True)["c"]

    def set_account_active(self, username: str, active: bool) -> bool:
        before = self._q("SELECT 1 FROM accounts WHERE username=?", (username,), one=True)
        self._q("UPDATE accounts SET active=? WHERE username=?", (int(active), username))
        return before is not None

    def recent_commented(self, limit=10):
        return self._q("SELECT * FROM commented ORDER BY at DESC LIMIT ?", (limit,))

    def comment_count_since(self, hours: int) -> int:
        row = self._q(
            "SELECT COUNT(*) c FROM commented WHERE at >= datetime('now', ?)",
            (f"-{hours} hours",),
            one=True,
        )
        return row["c"]

    # --- settings ---
    def get(self, key, default=None):
        row = self._q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        return row["value"] if row else default

    def set(self, key, value):
        self._q(
            "INSERT INTO settings(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
