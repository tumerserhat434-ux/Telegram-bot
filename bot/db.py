"""SQLite depolama.

Tablolar:
  ig_accounts  yorum atan Instagram hesapları (her biri kendi takip listesini gezer)
  follows      hangi Instagram hesabı kimi takip ediyor (Instagram'dan otomatik çekilir)
  targets      takip edilen kişiler: son görülen post ve sıradaki yorumcu bilgisi
  posts        bulunan yeni postlar (yorum kuyruğu)
  comments     yorum havuzu
  comment_log  atılan her yorum
  settings     ayarlar
"""
import sqlite3
import threading
import time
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
                CREATE TABLE IF NOT EXISTS ig_accounts (
                    username        TEXT PRIMARY KEY,
                    password        TEXT NOT NULL,
                    proxy           TEXT DEFAULT '',
                    sessionid       TEXT DEFAULT '',
                    active          INTEGER DEFAULT 1,
                    follows_synced  INTEGER DEFAULT 0,
                    added_at        TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS follows (
                    ig_user    TEXT NOT NULL,
                    target_pk  TEXT NOT NULL,
                    PRIMARY KEY (ig_user, target_pk)
                );
                CREATE INDEX IF NOT EXISTS follows_target ON follows(target_pk);
                CREATE TABLE IF NOT EXISTS targets (
                    pk              TEXT PRIMARY KEY,
                    username        TEXT,
                    last_pk         TEXT,
                    last_checked    INTEGER DEFAULT 0,
                    last_commenter  TEXT,
                    last_error      TEXT
                );
                CREATE TABLE IF NOT EXISTS posts (
                    media_pk    TEXT PRIMARY KEY,
                    media_id    TEXT NOT NULL,
                    target_pk   TEXT NOT NULL,
                    target      TEXT,
                    code        TEXT,
                    taken_at    INTEGER,
                    found_at    INTEGER,
                    found_by    TEXT,
                    status      TEXT DEFAULT 'pending',
                    ig_user     TEXT,
                    attempts    INTEGER DEFAULT 0,
                    error       TEXT
                );
                CREATE INDEX IF NOT EXISTS posts_status ON posts(status, found_at);
                CREATE TABLE IF NOT EXISTS comments (
                    id   INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS comment_log (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    media_pk   TEXT NOT NULL,
                    target_pk  TEXT,
                    target     TEXT,
                    code       TEXT,
                    comment    TEXT,
                    ig_user    TEXT,
                    ts         INTEGER,
                    at         TEXT DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS log_user_ts ON comment_log(ig_user, ts);
                CREATE TABLE IF NOT EXISTS setups (
                    username      TEXT PRIMARY KEY,
                    photo         TEXT DEFAULT '',
                    full_name     TEXT DEFAULT '',
                    new_username  TEXT DEFAULT '',
                    bio           TEXT DEFAULT '',
                    private       INTEGER DEFAULT 1,
                    source        TEXT DEFAULT '',
                    follow_hours  INTEGER DEFAULT 24,
                    daily_max     INTEGER DEFAULT 150,
                    start_after   INTEGER DEFAULT 150,
                    status        TEXT DEFAULT 'profile',
                    log           TEXT DEFAULT '',
                    created_at    INTEGER
                );
                CREATE TABLE IF NOT EXISTS follow_queue (
                    username         TEXT NOT NULL,
                    target_pk        TEXT NOT NULL,
                    target_username  TEXT,
                    status           TEXT DEFAULT 'pending',
                    at               INTEGER,
                    PRIMARY KEY (username, target_pk)
                );
                CREATE TABLE IF NOT EXISTS sources (
                    username      TEXT PRIMARY KEY,
                    pk            TEXT,
                    active        INTEGER DEFAULT 1,
                    synced_at     INTEGER DEFAULT 0,
                    total         INTEGER DEFAULT 0,
                    public        INTEGER DEFAULT 0,
                    last_error    TEXT,
                    added_at      INTEGER
                );
                CREATE TABLE IF NOT EXISTS source_targets (
                    source     TEXT NOT NULL,
                    target_pk  TEXT NOT NULL,
                    PRIMARY KEY (source, target_pk)
                );
                CREATE TABLE IF NOT EXISTS shares (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    username    TEXT NOT NULL,
                    kind        TEXT NOT NULL,          -- post | story
                    photo       TEXT NOT NULL,
                    caption     TEXT DEFAULT '',
                    text        TEXT DEFAULT '',
                    link        TEXT DEFAULT '',
                    status      TEXT DEFAULT 'pending', -- pending | done | failed
                    result      TEXT DEFAULT '',
                    created_at  INTEGER,
                    done_at     INTEGER
                );
                CREATE TABLE IF NOT EXISTS share_clicks (
                    share_id  INTEGER NOT NULL,
                    visitor   TEXT,
                    at        INTEGER
                );
                CREATE INDEX IF NOT EXISTS share_clicks_id ON share_clicks(share_id);
                CREATE TABLE IF NOT EXISTS wa_sent (
                    media_pk  TEXT PRIMARY KEY,
                    at        INTEGER
                );
                CREATE TABLE IF NOT EXISTS settings (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                );
                """
            )
            # Eski veritabanlarına yeni sütunlar
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(ig_accounts)")}
            if "idle_until" not in cols:   # bekletme: bağlı kalır ama hiçbir işlem yapmaz
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN idle_until INTEGER DEFAULT 0")
            if "cycle_start" not in cols:   # hesabın kendi çalışma/dinlenme saatinin başlangıcı
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN cycle_start INTEGER DEFAULT 0")
            if "reels_any" not in cols:   # Reels modunda takip etmediği (gizli olmayan) profillerin reels'lerine de yorum
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN reels_any INTEGER DEFAULT 0")
            if "reels_mode" not in cols:   # açıksa sadece kendi takiplerinin yeni reels'lerine yorum atar
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN reels_mode INTEGER DEFAULT 0")
            if "phone" not in cols:   # 📱 Telefon modu: hesap sunucudaki Android telefondan çalışır
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN phone INTEGER DEFAULT 0")
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN phone_slot INTEGER DEFAULT 0")
            if "phone_key" not in cols:   # telefonun verisi ve modeli bu ada bağlı (kullanıcı adı değişse de aynı kalır)
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN phone_key TEXT DEFAULT ''")
            if "wa_notify" not in cols:   # bulduğu reels'leri WhatsApp'a bildir
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN wa_notify INTEGER DEFAULT 0")
            if "phone_backend" not in cols:   # "" = sunucudaki varsayılan, "emu" = Android emülatörü, "redroid" = Docker
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN phone_backend TEXT DEFAULT ''")
            if "phone_new" not in cols:   # telefonla eklendi: Instagram'a girilince adı telefondan okunacak
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN phone_new INTEGER DEFAULT 0")
            if "role" not in cols:   # both | comment (sadece yorum) | scan (sadece tarama)
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN role TEXT DEFAULT 'both'")
            if "scan_own" not in cols:   # mevcut hesaplar kendi takiplerini taramaya devam eder
                self._conn.execute("ALTER TABLE ig_accounts ADD COLUMN scan_own INTEGER DEFAULT 1")
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(comments)")}
            if "pool" not in cols:   # post | reel (Reels modu hesaplarının ayrı yorumları)
                self._conn.execute("ALTER TABLE comments ADD COLUMN pool TEXT DEFAULT 'post'")
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(posts)")}
            if "kind" not in cols:   # post | reel
                self._conn.execute("ALTER TABLE posts ADD COLUMN kind TEXT DEFAULT 'post'")
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(setups)")}
            if "professional" not in cols:
                self._conn.execute("ALTER TABLE setups ADD COLUMN professional INTEGER DEFAULT 0")
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(shares)")}
            for col, typ in (("media_pk", "TEXT DEFAULT ''"), ("text_size", "TEXT DEFAULT 'm'"),
                             ("text_pos", "TEXT DEFAULT 'top'"), ("link_pos", "TEXT DEFAULT 'bottom'"), ("stats", "TEXT DEFAULT ''"),
                             ("stats_at", "INTEGER DEFAULT 0"),
                             ("token", "TEXT DEFAULT ''"),        # bot sayımlı kısa bağlantının anahtarı
                             ("highlight", "TEXT DEFAULT ''")):    # eklendiği öne çıkanın adı
                if col not in cols:
                    self._conn.execute(f"ALTER TABLE shares ADD COLUMN {col} {typ}")
            scols = {r[1] for r in self._conn.execute("PRAGMA table_info(sources)")}
            if "kind" not in scols:   # "post": takip ettiklerinin postları, "reel": reels'leri (Reels modundaki hesaplar)
                self._conn.execute("ALTER TABLE sources ADD COLUMN kind TEXT DEFAULT 'post'")
            cols = {r[1] for r in self._conn.execute("PRAGMA table_info(targets)")}
            if "closed_until" not in cols:   # kişi yorumları kısıtladıysa o zamana kadar atlanır
                self._conn.execute("ALTER TABLE targets ADD COLUMN closed_until INTEGER DEFAULT 0")
            if "is_private" not in cols:  # NULL = bilinmiyor (gizli sayılır)
                self._conn.execute("ALTER TABLE targets ADD COLUMN is_private INTEGER")
                # gizlilik bilgisi gelsin diye takip listeleri kısa sürede yenilensin
                self._conn.execute("UPDATE ig_accounts SET follows_synced=1 WHERE follows_synced>0")

    def _q(self, sql, args=(), one=False):
        with self._lock, self._conn:
            rows = self._conn.execute(sql, args).fetchall()
        return (rows[0] if rows else None) if one else rows

    def _exists(self, table, key, value) -> bool:
        return self._q(f"SELECT 1 FROM {table} WHERE {key}=?", (value,), one=True) is not None

    # ---------- Instagram hesapları ----------
    def ig_add(self, username, password, proxy="", sessionid="", scan_own=False) -> bool:
        try:
            self._q(
                "INSERT INTO ig_accounts(username, password, proxy, sessionid, scan_own) VALUES (?,?,?,?,?)",
                (username, password, proxy or "", sessionid or "", int(bool(scan_own))),
            )
            return True
        except sqlite3.IntegrityError:
            return False

    def ig_accounts(self, only_active=False):
        sql = "SELECT * FROM ig_accounts" + (" WHERE active=1" if only_active else "")
        return self._q(sql + " ORDER BY added_at, username")

    def ig_get(self, username):
        return self._q("SELECT * FROM ig_accounts WHERE username=?", (username,), one=True)

    def ig_update(self, username, **fields) -> bool:
        existed = self._exists("ig_accounts", "username", username)
        if fields:
            cols = ", ".join(f"{k}=?" for k in fields)
            self._q(f"UPDATE ig_accounts SET {cols} WHERE username=?", (*fields.values(), username))
        return existed

    def free_phone_slot(self, max_slots: int = 200) -> int:
        used = {r[0] for r in self._conn.execute("SELECT phone_slot FROM ig_accounts WHERE phone_slot > 0")}
        for i in range(1, max_slots + 1):
            if i not in used:
                return i
        return 0

    def ig_remove(self, username) -> bool:
        existed = self._exists("ig_accounts", "username", username)
        self._q("DELETE FROM ig_accounts WHERE username=?", (username,))
        self._q("DELETE FROM follows WHERE ig_user=?", (username,))
        self.setup_delete(username)
        return existed

    # ---------- takip listeleri ----------
    @staticmethod
    def _target_rows(users):
        """[(pk, username[, is_private])] -> targets tablosu için satırlar"""
        return [(u[0], u[1], (None if len(u) < 3 or u[2] is None else int(bool(u[2])))) for u in users]

    _UPSERT_TARGET = ("INSERT INTO targets(pk, username, is_private) VALUES (?,?,?) "
                      "ON CONFLICT(pk) DO UPDATE SET username=excluded.username, "
                      "is_private=COALESCE(excluded.is_private, targets.is_private)")

    def set_follows(self, ig_user: str, users: list[tuple]):
        """Hesabın takip listesini Instagram'dan gelen listeyle değiştirir. users: [(pk, username[, is_private])]"""
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM follows WHERE ig_user=?", (ig_user,))
            self._conn.executemany("INSERT OR IGNORE INTO follows(ig_user, target_pk) VALUES (?,?)",
                                   [(ig_user, u[0]) for u in users])
            self._conn.executemany(self._UPSERT_TARGET, self._target_rows(users))
            self._conn.execute("UPDATE ig_accounts SET follows_synced=? WHERE username=?",
                               (int(time.time()), ig_user))

    # ---------- paylaşımlar ----------
    def share_add(self, username, kind, photo, caption="", text="", link="", text_size="m",
                  text_pos="top", link_pos="bottom", token=""):
        self._q("INSERT INTO shares(username, kind, photo, caption, text, link, text_size, text_pos, link_pos, "
                "created_at, token) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (username, kind, photo, caption, text, link, text_size, text_pos, link_pos, int(time.time()), token))

    def share_by_token(self, token: str):
        return self._q("SELECT * FROM shares WHERE token=? AND token!=''", (token,), one=True)

    def share_update(self, share_id, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE shares SET {cols} WHERE id=?", (*fields.values(), share_id))

    def click_add(self, share_id: int, visitor: str):
        self._q("INSERT INTO share_clicks(share_id, visitor, at) VALUES (?,?,?)", (share_id, visitor, int(time.time())))

    def click_counts(self) -> dict[int, tuple[int, int]]:
        """share_id -> (toplam tıklama, farklı kişi)"""
        return {r["share_id"]: (r["c"], r["u"]) for r in self._q(
            "SELECT share_id, COUNT(*) c, COUNT(DISTINCT visitor) u FROM share_clicks GROUP BY share_id")}

    def highlight_names(self) -> list[str]:
        return [r["highlight"] for r in self._q(
            "SELECT highlight, MAX(id) m FROM shares WHERE highlight!='' GROUP BY highlight ORDER BY m DESC LIMIT 12")]

    def shares_for_stats(self, story_age: int, post_age: int):
        now = int(time.time())
        return self._q("SELECT * FROM shares WHERE status='done' AND media_pk!='' AND "
                       "((kind='story' AND done_at>=?) OR (kind='post' AND done_at>=?)) ORDER BY stats_at",
                       (now - story_age, now - post_age))

    def share_set_stats(self, share_id, stats_json: str):
        self._q("UPDATE shares SET stats=?, stats_at=? WHERE id=?", (stats_json, int(time.time()), share_id))

    def share_get(self, share_id):
        return self._q("SELECT * FROM shares WHERE id=?", (share_id,), one=True)

    def shares_pending(self):
        return self._q("SELECT * FROM shares WHERE status='pending' ORDER BY id")

    def share_finish(self, share_id, status, result="", media_pk=""):
        self._q("UPDATE shares SET status=?, result=?, media_pk=?, done_at=? WHERE id=?",
                (status, result, media_pk, int(time.time()), share_id))

    def shares_recent(self, limit=20):
        return self._q("SELECT * FROM shares ORDER BY id DESC LIMIT ?", (limit,))

    def share_delete(self, share_id) -> bool:
        row = self._q("SELECT photo FROM shares WHERE id=?", (share_id,), one=True)
        existed = row is not None
        if row and not self._q("SELECT 1 FROM shares WHERE photo=? AND id!=? AND status='pending'",
                               (row["photo"], share_id), one=True):
            Path(row["photo"]).unlink(missing_ok=True)
        self._q("DELETE FROM shares WHERE id=?", (share_id,))
        self._q("DELETE FROM share_clicks WHERE share_id=?", (share_id,))
        return existed

    # ---------- kaynak profiller ----------
    def source_add(self, username, kind: str = "post") -> bool:
        try:
            self._q("INSERT INTO sources(username, added_at, kind) VALUES (?,?,?)",
                    (username, int(time.time()), "reel" if kind == "reel" else "post"))
            return True
        except sqlite3.IntegrityError:
            return False

    def sources(self):
        return self._q("SELECT * FROM sources ORDER BY added_at, username")

    def source_get(self, username):
        return self._q("SELECT * FROM sources WHERE username=?", (username,), one=True)

    def source_update(self, username, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE sources SET {cols} WHERE username=?", (*fields.values(), username))

    def source_remove(self, username) -> bool:
        existed = self._exists("sources", "username", username)
        self._q("DELETE FROM sources WHERE username=?", (username,))
        self._q("DELETE FROM source_targets WHERE source=?", (username,))
        return existed

    def set_source_targets(self, source: str, users: list[tuple]):
        rows = self._target_rows(users)
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM source_targets WHERE source=?", (source,))
            self._conn.executemany("INSERT OR IGNORE INTO source_targets(source, target_pk) VALUES (?,?)",
                                   [(source, r[0]) for r in rows])
            self._conn.executemany(self._UPSERT_TARGET, rows)
            self._conn.execute(
                "UPDATE sources SET synced_at=?, total=?, public=?, last_error=NULL WHERE username=?",
                (int(time.time()), len(rows), sum(1 for r in rows if r[2] == 0), source))

    @staticmethod
    def _kind_sql(kind) -> str:
        if kind == "reel":
            return " AND s.kind='reel'"
        if kind == "post":
            return " AND COALESCE(s.kind,'post')<>'reel'"
        return ""

    def source_targets(self, kind: str | None = None):
        """Aktif kaynak profillerin takip ettiği, gizli OLMAYAN kişiler (kind: "post"/"reel" kaynakları)."""
        return self._q(
            "SELECT DISTINCT t.* FROM source_targets st "
            "JOIN sources s ON s.username=st.source AND s.active=1" + self._kind_sql(kind) + " "
            "JOIN targets t ON t.pk=st.target_pk WHERE t.is_private=0")

    def is_source_target(self, target_pk: str, kind: str | None = None) -> bool:
        return self._q(
            "SELECT 1 FROM source_targets st JOIN sources s ON s.username=st.source AND s.active=1" + self._kind_sql(kind) + " "
            "JOIN targets t ON t.pk=st.target_pk WHERE st.target_pk=? AND t.is_private=0", (target_pk,), one=True) is not None

    def follows_of(self, ig_user: str):
        return self._q(
            "SELECT t.* FROM follows f JOIN targets t ON t.pk=f.target_pk WHERE f.ig_user=?", (ig_user,))

    def follow_pks(self, ig_user: str) -> set[str]:
        return {r["target_pk"] for r in self._q("SELECT target_pk FROM follows WHERE ig_user=?", (ig_user,))}

    def follow_counts(self) -> dict[str, int]:
        return {r["ig_user"]: r["c"] for r in
                self._q("SELECT ig_user, COUNT(*) c FROM follows GROUP BY ig_user")}

    def followers_of(self, target_pk: str) -> list[str]:
        return [r["ig_user"] for r in self._q("SELECT ig_user FROM follows WHERE target_pk=?", (target_pk,))]

    def target_count(self) -> int:
        return self._q(
            "SELECT COUNT(*) c FROM (SELECT target_pk FROM follows UNION "
            "SELECT st.target_pk FROM source_targets st JOIN sources s ON s.username=st.source AND s.active=1 "
            "JOIN targets t ON t.pk=st.target_pk WHERE t.is_private=0)", one=True)["c"]

    # ---------- hedefler ----------
    def target(self, pk: str):
        return self._q("SELECT * FROM targets WHERE pk=?", (pk,), one=True)

    def update_target(self, pk: str, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE targets SET {cols} WHERE pk=?", (*fields.values(), pk))

    # ---------- post kuyruğu ----------
    def add_post(self, media_pk, media_id, target_pk, target, code, taken_at, found_by, kind="post") -> bool:
        try:
            self._q(
                "INSERT INTO posts(media_pk, media_id, target_pk, target, code, taken_at, found_at, found_by, kind) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (media_pk, media_id, target_pk, target, code, taken_at, int(time.time()), found_by, kind),
            )
            return True
        except sqlite3.IntegrityError:
            return False

    def expire_posts(self, max_age_sec: int, kind: str | None = None) -> int:
        cutoff = int(time.time()) - max_age_sec
        where, args = "status='pending' AND found_at < ?", [cutoff]
        if kind:
            where += " AND COALESCE(kind, 'post')=?"
            args.append(kind)
        rows = self._q(f"SELECT media_pk FROM posts WHERE {where}", args)
        if rows:
            self._q(f"UPDATE posts SET status='expired' WHERE {where}", args)
        return len(rows)

    def pending_posts(self):
        return self._q("SELECT * FROM posts WHERE status='pending' ORDER BY found_at, media_pk")

    def finish_post(self, media_pk, status, ig_user=None, error=None):
        self._q("UPDATE posts SET status=?, ig_user=?, error=? WHERE media_pk=?",
                (status, ig_user, error, media_pk))

    def post_attempt(self, media_pk) -> int:
        self._q("UPDATE posts SET attempts=attempts+1 WHERE media_pk=?", (media_pk,))
        return self._q("SELECT attempts FROM posts WHERE media_pk=?", (media_pk,), one=True)["attempts"]

    def target_failed_since(self, target_pk, since_sec: int) -> int:
        cutoff = int(time.time()) - since_sec
        # "📱" ile başlayan hatalar telefonun ekran sorunu: kişinin yorumları kısıtlı sayılmaz
        return self._q("SELECT COUNT(*) c FROM posts WHERE target_pk=? AND status='failed' AND found_at>=? "
                       "AND COALESCE(error,'') NOT LIKE '📱%'", (target_pk, cutoff), one=True)["c"]

    def post_counts(self, since_sec: int) -> dict[str, int]:
        cutoff = int(time.time()) - since_sec
        return {r["status"]: r["c"] for r in
                self._q("SELECT status, COUNT(*) c FROM posts WHERE found_at >= ? GROUP BY status", (cutoff,))}

    # ---------- yorum havuzu ----------
    def add_comment(self, text: str, pool: str = "post"):
        self._q("INSERT INTO comments(text, pool) VALUES (?,?)", (text, pool))

    def comments(self, pool: str = "post"):
        return self._q("SELECT * FROM comments WHERE COALESCE(pool, 'post')=? ORDER BY id", (pool,))

    def remove_comment(self, cid: int) -> bool:
        existed = self._exists("comments", "id", cid)
        self._q("DELETE FROM comments WHERE id=?", (cid,))
        return existed

    def clear_comments(self, pool: str = "post") -> int:
        n = self._q("SELECT COUNT(*) c FROM comments WHERE COALESCE(pool, 'post')=?", (pool,), one=True)["c"]
        self._q("DELETE FROM comments WHERE COALESCE(pool, 'post')=?", (pool,))
        return n

    # ---------- yorum kaydı ----------
    def log_comment(self, media_pk, target_pk, target, code, comment, ig_user):
        self._q(
            "INSERT INTO comment_log(media_pk, target_pk, target, code, comment, ig_user, ts) VALUES (?,?,?,?,?,?,?)",
            (media_pk, target_pk, target, code, comment, ig_user, int(time.time())),
        )

    def last_comment_of(self, ig_user) -> str | None:
        row = self._q("SELECT comment FROM comment_log WHERE ig_user=? ORDER BY id DESC LIMIT 1", (ig_user,), one=True)
        return row["comment"] if row else None

    def recent_comments_on_target(self, target_pk, limit=5) -> list[str]:
        return [r["comment"] for r in self._q(
            "SELECT comment FROM comment_log WHERE target_pk=? ORDER BY id DESC LIMIT ?", (target_pk, limit))]

    def count_since(self, seconds: int, ig_user: str | None = None) -> int:
        sql, args = "SELECT COUNT(*) c FROM comment_log WHERE ts >= ?", [int(time.time()) - seconds]
        if ig_user:
            sql += " AND ig_user=?"
            args.append(ig_user)
        return self._q(sql, args, one=True)["c"]

    def target_count_since(self, target_pk: str, seconds: int) -> int:
        return self._q("SELECT COUNT(*) c FROM comment_log WHERE target_pk=? AND ts >= ?",
                       (target_pk, int(time.time()) - seconds), one=True)["c"]

    def total_commented(self) -> int:
        return self._q("SELECT COUNT(*) c FROM comment_log", one=True)["c"]

    def recent_log(self, limit=50):
        return self._q("SELECT * FROM comment_log ORDER BY id DESC LIMIT ?", (limit,))

    # ---------- hesap hazırlama ----------
    SETUP_FIELDS = ("photo", "full_name", "new_username", "bio", "private", "source",
                    "follow_hours", "daily_max", "start_after")

    def setup_save(self, username, **fields):
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM setups WHERE username=?", (username,))
            self._conn.execute("DELETE FROM follow_queue WHERE username=?", (username,))
            cols = ["username", "created_at", *fields]
            self._conn.execute(
                f"INSERT INTO setups({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                (username, int(time.time()), *fields.values()),
            )

    def setup_get(self, username):
        return self._q("SELECT * FROM setups WHERE username=?", (username,), one=True)

    def setup_update(self, username, **fields):
        cols = ", ".join(f"{k}=?" for k in fields)
        self._q(f"UPDATE setups SET {cols} WHERE username=?", (*fields.values(), username))

    def setup_delete(self, username) -> bool:
        existed = self._exists("setups", "username", username)
        self._q("DELETE FROM setups WHERE username=?", (username,))
        self._q("DELETE FROM follow_queue WHERE username=?", (username,))
        return existed

    def fq_fill(self, username, users: list[tuple[str, str]]):
        with self._lock, self._conn:
            self._conn.executemany(
                "INSERT OR IGNORE INTO follow_queue(username, target_pk, target_username) VALUES (?,?,?)",
                [(username, pk, un) for pk, un in users])

    def fq_next(self, username):
        return self._q("SELECT * FROM follow_queue WHERE username=? AND status='pending' LIMIT 1",
                       (username,), one=True)

    def fq_mark(self, username, target_pk, status):
        self._q("UPDATE follow_queue SET status=?, at=? WHERE username=? AND target_pk=?",
                (status, int(time.time()), username, target_pk))

    def fq_counts(self, username) -> dict[str, int]:
        return {r["status"]: r["c"] for r in self._q(
            "SELECT status, COUNT(*) c FROM follow_queue WHERE username=? GROUP BY status", (username,))}

    def fq_done_since(self, username, seconds) -> int:
        return self._q("SELECT COUNT(*) c FROM follow_queue WHERE username=? AND status='done' AND at >= ?",
                       (username, int(time.time()) - seconds), one=True)["c"]

    def add_follow(self, ig_user, target_pk, target_username):
        with self._lock, self._conn:
            self._conn.execute("INSERT OR IGNORE INTO follows(ig_user, target_pk) VALUES (?,?)", (ig_user, target_pk))
            self._conn.execute("INSERT INTO targets(pk, username) VALUES (?,?) ON CONFLICT(pk) DO NOTHING",
                               (target_pk, target_username))

    def rename_account(self, old, new):
        """Instagram kullanıcı adı değişince tüm kayıtları yeni ada taşır."""
        with self._lock, self._conn:
            c = self._conn
            c.execute("UPDATE ig_accounts SET username=? WHERE username=?", (new, old))
            c.execute("UPDATE follows SET ig_user=? WHERE ig_user=?", (new, old))
            c.execute("UPDATE comment_log SET ig_user=? WHERE ig_user=?", (new, old))
            c.execute("UPDATE posts SET ig_user=? WHERE ig_user=?", (new, old))
            c.execute("UPDATE posts SET found_by=? WHERE found_by=?", (new, old))
            c.execute("UPDATE targets SET last_commenter=? WHERE last_commenter=?", (new, old))
            c.execute("UPDATE setups SET username=? WHERE username=?", (new, old))
            c.execute("UPDATE follow_queue SET username=? WHERE username=?", (new, old))

    # ---------- ayarlar ----------
    def wa_mark(self, media_pk: str) -> bool:
        """Bu reels için WhatsApp bildirimi daha önce gönderilmediyse işaretle ve True dön."""
        try:
            self._q("INSERT INTO wa_sent(media_pk, at) VALUES (?,?)", (str(media_pk), int(time.time())))
            return True
        except sqlite3.IntegrityError:
            return False

    def get(self, key, default=None):
        row = self._q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        return row["value"] if row else default

    def set(self, key, value):
        self._q(
            "INSERT INTO settings(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
