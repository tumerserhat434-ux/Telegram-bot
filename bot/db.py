"""SQLite depolama.

Tablolar:
  targets   takip edilen X hesapları
  replies   yanıt havuzu (şablonlar)
  tweets    bulunan yeni tweetler ve onlara atılan yanıtlar
  posts     planlanan / paylaşılan kendi tweetlerimiz
  metrics   paylaşılan tweetlerin 1/3/6/24/48. saat istatistikleri
  accounts  X hesapları (her birinin proxy'si); giriş bilgileri settings'te `acc{id}.` önekiyle
  settings  ayarlar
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
                CREATE TABLE IF NOT EXISTS targets (
                    username     TEXT PRIMARY KEY,
                    user_id      TEXT,
                    name         TEXT,
                    active       INTEGER DEFAULT 1,
                    in_list      INTEGER DEFAULT 0,
                    added_at     TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_checked TEXT,
                    last_error   TEXT
                );
                CREATE TABLE IF NOT EXISTS replies (
                    id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tweets (
                    tweet_id    TEXT PRIMARY KEY,
                    target      TEXT,
                    text        TEXT,
                    created_at  TEXT,
                    found_at    TEXT DEFAULT CURRENT_TIMESTAMP,
                    status      TEXT DEFAULT 'pending',
                    reply_id    TEXT,
                    reply_text  TEXT,
                    error       TEXT,
                    replied_at  TEXT
                );
                CREATE INDEX IF NOT EXISTS tweets_status ON tweets(status, replied_at);
                CREATE TABLE IF NOT EXISTS posts (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    text         TEXT NOT NULL DEFAULT '',
                    link         TEXT DEFAULT '',
                    images       TEXT DEFAULT '',       -- data/media altındaki dosya adları, virgüllü
                    sort         REAL,
                    status       TEXT DEFAULT 'queued', -- queued | posting | posted | failed
                    manual_at    REAL,                  -- kullanıcının seçtiği saat (epoch) ya da NULL
                    scheduled_at REAL,                  -- planlanan saat (epoch)
                    explore      INTEGER DEFAULT 0,
                    posted_at    REAL,
                    tweet_id     TEXT,
                    error        TEXT,
                    created_at   TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS metrics (
                    post_id    INTEGER,
                    checkpoint INTEGER,
                    views      INTEGER, likes INTEGER, replies INTEGER,
                    retweets   INTEGER, quotes INTEGER, bookmarks INTEGER,
                    measured_at REAL,
                    PRIMARY KEY (post_id, checkpoint)
                );
                CREATE TABLE IF NOT EXISTS accounts (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    proxy      TEXT DEFAULT '',
                    active     INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                );
                """
            )
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(posts)")}
            if "account_id" not in cols:
                self._conn.execute("ALTER TABLE posts ADD COLUMN account_id INTEGER")

    def migrate_single_account(self, data_dir: Path):
        """Tek hesaplı sürümden geçiş: eski hesap 1 numaralı hesap olur (bir kere çalışır)."""
        if self.get("migrated_multi"):
            return
        if self.get("x_method") and not self.accounts():
            aid = self.add_account(self.get("proxy", "") or "")
            for k in ("x_method", "x_user", "x_email", "x_password", "x_totp", "x_auth_token", "x_ct0"):
                v = self.get(k)
                if v is not None:
                    self.set(f"acc{aid}.{k}", v)
                    self.delete(k)
            old = data_dir / "x_cookies.json"
            if old.exists():
                (data_dir / "sessions").mkdir(parents=True, exist_ok=True)
                old.rename(data_dir / "sessions" / f"{aid}.json")
            self._q("UPDATE posts SET account_id=? WHERE account_id IS NULL", (aid,))
            self.set("reply_account", aid)
        self.set("migrated_multi", 1)

    # ---------- X hesapları ----------
    def add_account(self, proxy: str = "") -> int:
        with self._lock, self._conn:
            return self._conn.execute("INSERT INTO accounts(proxy) VALUES (?)", (proxy or "",)).lastrowid

    def accounts(self):
        return self._q("SELECT * FROM accounts ORDER BY id")

    def account(self, aid):
        return self._q("SELECT * FROM accounts WHERE id=?", (aid,), one=True)

    def update_account(self, aid, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE accounts SET {cols} WHERE id=?", (*fields.values(), aid))

    def remove_account(self, aid):
        self._q("DELETE FROM accounts WHERE id=?", (aid,))
        self.delete_prefix(f"acc{aid}.")
        rows = self._q("SELECT images FROM posts WHERE account_id=? AND status IN ('queued','failed')", (aid,))
        self._q("DELETE FROM posts WHERE account_id=? AND status IN ('queued','failed')", (aid,))
        return [r["images"] for r in rows]

    def delete_prefix(self, prefix: str):
        self._q("DELETE FROM settings WHERE substr(key, 1, ?)=?", (len(prefix), prefix))

    def _q(self, sql, args=(), one=False):
        with self._lock, self._conn:
            rows = self._conn.execute(sql, args).fetchall()
        return (rows[0] if rows else None) if one else rows

    def _exists(self, table, key, value) -> bool:
        return self._q(f"SELECT 1 FROM {table} WHERE {key}=?", (value,), one=True) is not None

    # ---------- hedefler ----------
    def add_target(self, username: str) -> bool:
        try:
            self._q("INSERT INTO targets(username) VALUES (?)", (username,))
            return True
        except sqlite3.IntegrityError:
            return False

    def remove_target(self, username: str):
        """Siler; silinen satırı döner (listeden çıkarmak için user_id lazım)."""
        row = self.target(username)
        self._q("DELETE FROM targets WHERE username=?", (username,))
        return row

    def target(self, username: str):
        return self._q("SELECT * FROM targets WHERE username=?", (username,), one=True)

    def targets(self, only_active=False):
        sql = "SELECT * FROM targets" + (" WHERE active=1" if only_active else "")
        return self._q(sql + " ORDER BY added_at")

    def update_target(self, username: str, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE targets SET {cols} WHERE username=?", (*fields.values(), username))

    def reset_in_list(self):
        self._q("UPDATE targets SET in_list=0")

    # ---------- yanıt havuzu ----------
    def add_reply(self, text: str):
        self._q("INSERT INTO replies(text) VALUES (?)", (text,))

    def replies(self):
        return self._q("SELECT * FROM replies ORDER BY id")

    def remove_reply(self, rid: int) -> bool:
        existed = self._exists("replies", "id", rid)
        self._q("DELETE FROM replies WHERE id=?", (rid,))
        return existed

    # ---------- tweetler ----------
    def add_tweet(self, tweet_id, target, text, created_at) -> bool:
        try:
            self._q("INSERT INTO tweets(tweet_id, target, text, created_at) VALUES (?,?,?,?)",
                    (tweet_id, target, text, created_at))
            return True
        except sqlite3.IntegrityError:
            return False

    def pending_tweets(self, max_age_hours: int):
        return self._q("SELECT * FROM tweets WHERE status='pending' AND found_at >= datetime('now', ?) "
                       "ORDER BY tweet_id", (f"-{max_age_hours} hours",))

    def expire_pending(self, max_age_hours: int):
        self._q("UPDATE tweets SET status='skipped', error='süresi geçti' "
                "WHERE status='pending' AND found_at < datetime('now', ?)", (f"-{max_age_hours} hours",))

    def tweet_replied(self, tweet_id, reply_id, reply_text):
        self._q("UPDATE tweets SET status='done', reply_id=?, reply_text=?, error=NULL, "
                "replied_at=CURRENT_TIMESTAMP WHERE tweet_id=?", (reply_id, reply_text, tweet_id))

    def tweet_failed(self, tweet_id, error, final=True):
        self._q("UPDATE tweets SET status=?, error=? WHERE tweet_id=?",
                ("failed" if final else "pending", error[:300], tweet_id))

    def reply_count_since(self, hours: int) -> int:
        return self._q("SELECT COUNT(*) c FROM tweets WHERE status='done' AND replied_at >= datetime('now', ?)",
                       (f"-{hours} hours",), one=True)["c"]

    def last_reply_at(self) -> str | None:
        row = self._q("SELECT MAX(replied_at) m FROM tweets WHERE status='done'", one=True)
        return row["m"] if row else None

    def recent_reply_texts(self, limit=8) -> list[str]:
        return [r["reply_text"] for r in self._q(
            "SELECT reply_text FROM tweets WHERE status='done' ORDER BY replied_at DESC LIMIT ?", (limit,))]

    def total_replied(self) -> int:
        return self._q("SELECT COUNT(*) c FROM tweets WHERE status='done'", one=True)["c"]

    def reply_counts(self) -> dict:
        return {r["target"]: r["c"] for r in
                self._q("SELECT target, COUNT(*) c FROM tweets WHERE status='done' GROUP BY target")}

    def recent_tweets(self, limit=50):
        return self._q("SELECT * FROM tweets ORDER BY found_at DESC, tweet_id DESC LIMIT ?", (limit,))

    # ---------- planlı tweetler ----------
    def add_post(self, account_id, text, link, images, manual_at=None) -> int:
        row = self._q("SELECT COALESCE(MAX(sort), 0) + 1 s FROM posts", one=True)
        with self._lock, self._conn:
            cur = self._conn.execute(
                "INSERT INTO posts(account_id, text, link, images, sort, manual_at) VALUES (?,?,?,?,?,?)",
                (account_id, text, link or "", ",".join(images), row["s"], manual_at))
            return cur.lastrowid

    def post(self, pid):
        return self._q("SELECT * FROM posts WHERE id=?", (pid,), one=True)

    @staticmethod
    def _acc_filter(account_id):
        return (" AND account_id=?", (account_id,)) if account_id is not None else ("", ())

    def queued_posts(self, account_id=None):
        f, a = self._acc_filter(account_id)
        return self._q(f"SELECT * FROM posts WHERE status IN ('queued','posting'){f} ORDER BY sort", a)

    def posted_posts(self, limit=None, account_id=None):
        f, a = self._acc_filter(account_id)
        sql = f"SELECT * FROM posts WHERE status='posted'{f} ORDER BY posted_at DESC"
        return self._q(sql + (" LIMIT ?" if limit else ""), a + ((limit,) if limit else ()))

    def failed_posts(self, limit=10, account_id=None):
        f, a = self._acc_filter(account_id)
        return self._q(f"SELECT * FROM posts WHERE status='failed'{f} ORDER BY id DESC LIMIT ?", a + (limit,))

    def update_post(self, pid, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE posts SET {cols} WHERE id=?", (*fields.values(), pid))

    def delete_post(self, pid):
        row = self.post(pid)
        self._q("DELETE FROM posts WHERE id=?", (pid,))
        self._q("DELETE FROM metrics WHERE post_id=?", (pid,))
        return row

    def posts_between(self, start: float, end: float):
        """Bu aralıkta paylaşılmış ya da planlanmış tweetler."""
        return self._q(
            "SELECT * FROM posts WHERE (status='posted' AND posted_at BETWEEN ? AND ?) "
            "OR (status IN ('queued','posting') AND scheduled_at BETWEEN ? AND ?)", (start, end, start, end))

    def save_metrics(self, pid, cp, m: dict):
        self._q("INSERT OR REPLACE INTO metrics VALUES (?,?,?,?,?,?,?,?,?)",
                (pid, cp, m["views"], m["likes"], m["replies"], m["retweets"], m["quotes"], m["bookmarks"],
                 __import__("time").time()))

    def metrics_of(self, pid) -> dict:
        return {r["checkpoint"]: dict(r) for r in self._q("SELECT * FROM metrics WHERE post_id=?", (pid,))}

    def all_metrics(self) -> dict:
        out: dict = {}
        for r in self._q("SELECT * FROM metrics"):
            out.setdefault(r["post_id"], {})[r["checkpoint"]] = dict(r)
        return out

    # ---------- ayarlar ----------
    def get(self, key, default=None):
        row = self._q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        return row["value"] if row else default

    def set(self, key, value):
        self._q(
            "INSERT INTO settings(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, "" if value is None else str(value)),
        )

    def delete(self, key):
        self._q("DELETE FROM settings WHERE key=?", (key,))
