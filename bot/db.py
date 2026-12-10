"""SQLite depolama.

Tablolar:
  accounts  Instagram hesapları (şifre şifreli saklanır)
  posts     sıradaki / paylaşılmış reels'ler
  metrics   paylaşılan reels'in 1/3/6/24/48. saat istatistikleri
  settings  ayarlar (proxy, günlük paylaşım sayısı ...)
"""
import sqlite3
import threading
import time
from pathlib import Path

DEFAULTS = {
    "running": 1,
    "proxy": "",
    "per_day_start": 3,     # ilk günlerde günlük reels
    "per_day_after": 4,     # sonrasında günlük reels
    "ramp_days": 7,         # kaç gün sonra artırılsın
    "min_gap_hours": 3,     # aynı hesapta iki paylaşım arası en az
    "quiet_start": 2,       # bu saatler arasında paylaşma (02:00-08:00)
    "quiet_end": 8,
    "default_music": "auto",  # yeni videolarda: auto | none
    "default_volume": 30,     # müzik eklenince videonun kendi sesi %
    "default_effect": "",     # yeni videolarda efekt
    "wm_on": 1,               # @kullanıcıadı filigranı
    "wm_pos": "move",         # move | right | left | top
}


class DB:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock, self._conn:
            self._conn.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS accounts (
                    username   TEXT PRIMARY KEY,
                    password   TEXT NOT NULL,
                    active     INTEGER DEFAULT 1,
                    start_at   REAL DEFAULT 0,      -- bu zamandan önce paylaşım yapma
                    added_at   REAL,
                    info       TEXT DEFAULT '{}'    -- son profil bilgisi (JSON)
                );
                CREATE TABLE IF NOT EXISTS posts (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    username   TEXT NOT NULL,
                    kind       TEXT DEFAULT 'reel',
                    video      TEXT NOT NULL,
                    thumb      TEXT,
                    caption    TEXT DEFAULT '',
                    status     TEXT DEFAULT 'queued',   -- queued | posting | posted | failed
                    position   REAL,
                    planned_at REAL,
                    slot_hour  INTEGER,
                    explore    INTEGER DEFAULT 0,
                    posted_at  REAL,
                    media_pk   TEXT,
                    code       TEXT,
                    error      TEXT,
                    tries      INTEGER DEFAULT 0,
                    created_at REAL
                );
                CREATE INDEX IF NOT EXISTS posts_user ON posts(username, status);
                CREATE TABLE IF NOT EXISTS metrics (
                    post_id    INTEGER NOT NULL,
                    checkpoint INTEGER NOT NULL,     -- paylaşımdan kaç saat sonra
                    at         REAL,
                    views      INTEGER DEFAULT 0,
                    likes      INTEGER DEFAULT 0,
                    comments   INTEGER DEFAULT 0,
                    saves      INTEGER,
                    shares     INTEGER,
                    reach      INTEGER,
                    PRIMARY KEY (post_id, checkpoint)
                );
                CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
                CREATE TABLE IF NOT EXISTS stories (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    username   TEXT NOT NULL,
                    media_pk   TEXT,
                    kind       TEXT,          -- photo | video
                    link       TEXT,
                    thumb      TEXT,
                    posted_at  REAL,
                    views      INTEGER,
                    likes      INTEGER,
                    viewers    TEXT,          -- ilk görenlerin kullanıcı adları (JSON)
                    checked_at REAL,
                    final      INTEGER DEFAULT 0  -- 24 saat doldu, son sayı alındı
                );
                """
            )
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(posts)")}
            for col, typ in (("music_mode", "TEXT DEFAULT 'auto'"),   # auto | track | none
                             ("music", "TEXT"),                      # seçilen / kullanılan şarkı (JSON)
                             ("orig_volume", "INTEGER DEFAULT 30"),   # videonun kendi sesi %
                             ("effect", "TEXT DEFAULT ''"),           # efekt anahtarı (boş = yok)
                             ("processed", "TEXT"),                   # efekt/filigran uygulanmış dosya
                             ("processed_key", "TEXT"),
                             ("cover", "TEXT")):                      # kullanıcının seçtiği kapak fotoğrafı              # hangi ayarlarla hazırlandığı
                if col not in cols:
                    self._conn.execute(f"ALTER TABLE posts ADD COLUMN {col} {typ}")
            acols = {r[1] for r in self._conn.execute("PRAGMA table_info(accounts)")}
            scols = {r[1] for r in self._conn.execute("PRAGMA table_info(stories)")}
            if "link_ok" not in scols:  # Instagram bağlantı çıkartmasını kabul etti mi (1/0/NULL)
                self._conn.execute("ALTER TABLE stories ADD COLUMN link_ok INTEGER")
            if "sessionid" not in acols:  # şifreli sessionid (çerezle giriş)
                self._conn.execute("ALTER TABLE accounts ADD COLUMN sessionid TEXT")

    def _q(self, sql, args=(), one=False):
        with self._lock, self._conn:
            rows = self._conn.execute(sql, args).fetchall()
        return (rows[0] if rows else None) if one else rows

    def _x(self, sql, args=()) -> int:
        with self._lock, self._conn:
            cur = self._conn.execute(sql, args)
        return cur.lastrowid if sql.lstrip().upper().startswith("INSERT") else cur.rowcount

    # ---------- ayarlar ----------
    def get(self, key):
        r = self._q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        default = DEFAULTS.get(key)
        if r is None:
            return default
        return int(r["value"]) if isinstance(default, int) else r["value"]

    def set(self, key, value):
        self._x("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)))

    # ---------- hesaplar ----------
    def accounts(self):
        return self._q("SELECT * FROM accounts ORDER BY added_at")

    def account(self, u):
        return self._q("SELECT * FROM accounts WHERE username=?", (u,), one=True)

    def add_account(self, u, password_enc, start_at, sessionid_enc=None) -> bool:
        if self.account(u):
            return False
        self._x("INSERT INTO accounts(username,password,start_at,added_at,sessionid) VALUES(?,?,?,?,?)",
                (u, password_enc, start_at, time.time(), sessionid_enc))
        return True

    def update_account(self, u, **fields) -> bool:
        if not fields:
            return bool(self.account(u))
        cols = ", ".join(f"{k}=?" for k in fields)
        return self._x(f"UPDATE accounts SET {cols} WHERE username=?", (*fields.values(), u)) > 0

    def rename_account(self, old, new):
        with self._lock, self._conn:
            self._conn.execute("UPDATE accounts SET username=? WHERE username=?", (new, old))
            self._conn.execute("UPDATE posts SET username=? WHERE username=?", (new, old))
            self._conn.execute("UPDATE stories SET username=? WHERE username=?", (new, old))

    def remove_account(self, u) -> bool:
        self._x("DELETE FROM stories WHERE username=?", (u,))
        self._x("DELETE FROM metrics WHERE post_id IN (SELECT id FROM posts WHERE username=?)", (u,))
        self._x("DELETE FROM posts WHERE username=?", (u,))
        return self._x("DELETE FROM accounts WHERE username=?", (u,)) > 0

    # ---------- paylaşımlar ----------
    def add_post(self, u, video, thumb, caption, music_mode="auto", music=None, orig_volume=30, effect="") -> int:
        pos = self._q("SELECT COALESCE(MAX(position),0)+1 AS p FROM posts WHERE username=?", (u,), one=True)["p"]
        return self._x(
            "INSERT INTO posts(username,video,thumb,caption,position,created_at,music_mode,music,orig_volume,effect) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            (u, video, thumb, caption, pos, time.time(), music_mode, music, orig_volume, effect or ""),
        )

    def recent_music_ids(self, u, days=7) -> "set[str]":
        """Hesabın son günlerde kullandığı şarkılar (aynı şarkıyı tekrar tekrar kullanmamak için)."""
        import json
        rows = self._q("SELECT music FROM posts WHERE username=? AND status='posted' AND posted_at>=? AND music IS NOT NULL",
                       (u, time.time() - days * 86400))
        out = set()
        for r in rows:
            try:
                out.add(str(json.loads(r["music"]).get("audio_cluster_id")))
            except (ValueError, AttributeError):
                pass
        return out

    def post(self, pid):
        return self._q("SELECT * FROM posts WHERE id=?", (pid,), one=True)

    def update_post(self, pid, **fields) -> bool:
        cols = ", ".join(f"{k}=?" for k in fields)
        return self._x(f"UPDATE posts SET {cols} WHERE id=?", (*fields.values(), pid)) > 0

    def delete_post(self, pid) -> bool:
        self._x("DELETE FROM metrics WHERE post_id=?", (pid,))
        return self._x("DELETE FROM posts WHERE id=?", (pid,)) > 0

    def queue(self, u=None):
        if u:
            return self._q("SELECT * FROM posts WHERE username=? AND status IN ('queued','failed','posting') "
                           "ORDER BY position", (u,))
        return self._q("SELECT * FROM posts WHERE status IN ('queued','failed','posting') ORDER BY planned_at IS NULL, planned_at")

    def posted(self, u=None, limit=500):
        if u:
            return self._q("SELECT * FROM posts WHERE username=? AND status='posted' ORDER BY posted_at DESC LIMIT ?",
                           (u, limit))
        return self._q("SELECT * FROM posts WHERE status='posted' ORDER BY posted_at DESC LIMIT ?", (limit,))

    def posted_since(self, u, ts):
        return self._q("SELECT * FROM posts WHERE username=? AND status='posted' AND posted_at>=? ORDER BY posted_at",
                       (u, ts))

    def first_post_at(self, u):
        r = self._q("SELECT MIN(posted_at) AS t FROM posts WHERE username=? AND status='posted'", (u,), one=True)
        return r["t"] if r else None

    def move_to_top(self, pid):
        p = self.post(pid)
        if not p:
            return False
        top = self._q("SELECT COALESCE(MIN(position),1)-1 AS p FROM posts WHERE username=?", (p["username"],), one=True)["p"]
        return self.update_post(pid, position=top)

    # ---------- istatistik ----------
    def save_metric(self, pid, cp, m: dict):
        self._x(
            "INSERT OR REPLACE INTO metrics(post_id,checkpoint,at,views,likes,comments,saves,shares,reach) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (pid, cp, time.time(), m.get("views", 0), m.get("likes", 0), m.get("comments", 0),
             m.get("saves"), m.get("shares"), m.get("reach")),
        )

    def metrics(self, pid):
        return {r["checkpoint"]: dict(r) for r in self._q("SELECT * FROM metrics WHERE post_id=?", (pid,))}

    # ---------- hikayeler ----------
    def add_story(self, u, media_pk, kind, link, thumb) -> int:
        return self._x("INSERT INTO stories(username,media_pk,kind,link,thumb,posted_at) VALUES(?,?,?,?,?,?)",
                       (u, media_pk, kind, link, thumb, time.time()))

    def story(self, sid):
        return self._q("SELECT * FROM stories WHERE id=?", (sid,), one=True)

    def stories(self, u=None, limit=30):
        if u:
            return self._q("SELECT * FROM stories WHERE username=? ORDER BY posted_at DESC LIMIT ?", (u, limit))
        return self._q("SELECT * FROM stories ORDER BY posted_at DESC LIMIT ?", (limit,))

    def delete_story(self, sid):
        return self._x("DELETE FROM stories WHERE id=?", (sid,)) > 0

    def update_story(self, sid, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        return self._x(f"UPDATE stories SET {cols} WHERE id=?", (*fields.values(), sid)) > 0

    def all_metrics(self):
        out: dict[int, dict] = {}
        for r in self._q("SELECT * FROM metrics"):
            out.setdefault(r["post_id"], {})[r["checkpoint"]] = dict(r)
        return out
