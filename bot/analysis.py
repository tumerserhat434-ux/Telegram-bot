"""Tweet saati analizi (Reels Zamanlayıcı'daki yöntemin X'e uyarlanmış hali).

1. Puan: her tweet 24. saatteki verisiyle (yoksa ≥6. saatteki son ölçüm) puanlanır:
       puan = ln(1 + görüntülenme) + 4 * etkileşim_oranı
       etkileşim_oranı = (beğeni + 2*yanıt + 3*retweet + 3*alıntı + 2*yer işareti) / görüntülenme
2. Hesap büyüdükçe bütün tweetler daha çok görülür; bu yüzden her tweet, aynı dönemdeki komşu
   tweetlerinin ortancasıyla karşılaştırılır (saat etkisi, büyümeden ayrılır).
3. Gün 24 dilime bölünür, hafta içi / hafta sonu ayrı. Başlangıçta Türkiye'nin X kullanım eğrisi
   kullanılır; veri geldikçe hesabın kendi sonuçları ağır basar. Yakın saatler (±2) birbirine bilgi verir.
4. Saat seçimi Thompson örneklemesi: az denenmiş saatler ara ara denenir (🧪), ~30 tweetten sonra
   bot en iyi saatlere yerleşir.
5. Dakika: tweet, yoğun saatin başından 3-15 dk önce atılır; ilk dakikaları yoğunluğa denk gelir.
"""
import hashlib
import math
import random
import statistics
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .utils import TZ, local

# Türkiye'de X kullanım yoğunluğu (0-1), saat 0..23
PRIOR = {
    0: [0.48, 0.30, 0.16, 0.09, 0.06, 0.07, 0.18, 0.45, 0.70, 0.74, 0.70, 0.70,
        0.80, 0.78, 0.68, 0.65, 0.68, 0.74, 0.82, 0.90, 0.96, 1.00, 0.92, 0.72],   # hafta içi
    1: [0.62, 0.45, 0.28, 0.14, 0.09, 0.07, 0.10, 0.20, 0.38, 0.55, 0.68, 0.76,
        0.80, 0.80, 0.76, 0.72, 0.72, 0.75, 0.80, 0.88, 0.95, 1.00, 0.95, 0.80],   # hafta sonu
}
PRIOR_SCALE = 0.5
PRIOR_WEIGHT = 1.5
HOUR_KERNEL = {0: 1.0, 1: 0.45, 2: 0.15}
OTHER_DAYTYPE_W = 0.5
DEFAULT_SPREAD = 0.6
CHECKPOINTS = [1, 3, 6, 24, 48]
SLOT_OFFSET = 15 * 60   # 20:50'de atılan tweet 21:00 dilimini ölçer


def daytype(d: date) -> int:
    return 1 if d.weekday() >= 5 else 0


def _prior_r(dt: int) -> list[float]:
    vals = PRIOR[dt]
    mean = sum(vals) / len(vals)
    return [PRIOR_SCALE * math.log(v / mean) for v in vals]


def score_from_metrics(ms: dict) -> float | None:
    """ms: {checkpoint_saat: {"views", "likes", ...}}"""
    m = ms.get(24) or ms.get(48)
    if m is None:
        later = [cp for cp in ms if cp >= 6]
        if not later:
            return None
        m = ms[max(later)]
    views = max(m.get("views") or 0, m.get("likes") or 0)
    eng = ((m.get("likes") or 0) + 2 * (m.get("replies") or 0) + 3 * (m.get("retweets") or 0)
           + 3 * (m.get("quotes") or 0) + 2 * (m.get("bookmarks") or 0)) / max(views, 30)
    return math.log1p(views) + 4 * min(eng, 0.5)


@dataclass
class Obs:
    post_id: int
    posted_at: float
    hour: int
    dtype: int
    score: float
    rel: float = 0.0


class Model:
    def __init__(self, posts, metrics_by_post: dict[int, dict]):
        """posts: paylaşılmış tweet satırları; metrics_by_post: {post_id: {checkpoint: metrics}}"""
        self.obs: list[Obs] = []
        for p in posts:
            s = score_from_metrics(metrics_by_post.get(p["id"], {}))
            if s is None or not p["posted_at"]:
                continue
            t = local(p["posted_at"] + SLOT_OFFSET)
            self.obs.append(Obs(p["id"], p["posted_at"], t.hour, daytype(t.date()), s))
        self.obs.sort(key=lambda o: o.posted_at)
        scores = [o.score for o in self.obs]
        for i, o in enumerate(self.obs):
            neigh = scores[max(0, i - 5):i] + scores[i + 1:i + 6]
            o.rel = o.score - statistics.median(neigh) if neigh else 0.0
        rels = [o.rel for o in self.obs]
        self.spread = max(0.35, statistics.pstdev(rels)) if len(rels) >= 5 else DEFAULT_SPREAD

    def estimate(self, dt: int) -> list[tuple[float, float, float]]:
        """Her saat için (tahmin, belirsizlik, etkili veri sayısı)."""
        prior = _prior_r(dt)
        out = []
        for h in range(24):
            wsum = rsum = 0.0
            for o in self.obs:
                d = min(abs(o.hour - h), 24 - abs(o.hour - h))
                kw = HOUR_KERNEL.get(d)
                if kw is None:
                    continue
                w = kw * (1.0 if o.dtype == dt else OTHER_DAYTYPE_W)
                wsum += w
                rsum += w * o.rel
            mean = (PRIOR_WEIGHT * prior[h] + rsum) / (PRIOR_WEIGHT + wsum)
            sd = self.spread / math.sqrt(PRIOR_WEIGHT + wsum)
            out.append((mean, sd, wsum))
        return out

    def explore_scale(self) -> float:
        n = len(self.obs)
        return 1.0 if n < 15 else 0.7 if n < 40 else 0.45

    def pick_times(self, day: date, n: int, *, not_before: datetime, taken: list[datetime],
                   min_gap: float, quiet: tuple[int, int]) -> list[dict]:
        """O gün için n paylaşım zamanı seçer. 00:00 dilimi o günün sonu sayılır."""
        if n <= 0:
            return []
        dt = daytype(day)
        est = self.estimate(dt)
        seed = hashlib.sha256(f"{day}|{len(self.obs)}".encode()).hexdigest()
        rng = random.Random(int(seed[:16], 16))
        scale = self.explore_scale()
        sampled = [(est[h][0] + scale * est[h][1] * rng.gauss(0, 1), h) for h in range(24)]
        minutes = {h: rng.randint(3, 15) for h in range(24)}
        best_by_mean = sorted(range(24), key=lambda h: est[h][0], reverse=True)

        def allowed(h):
            qs, qe = quiet
            if qs == qe:
                return True
            return not ((qs <= h < qe) if qs < qe else (h >= qs or h < qe))

        def when(h):
            base = datetime(day.year, day.month, day.day, tzinfo=TZ) + timedelta(hours=h if h else 24)
            return base - timedelta(minutes=minutes[h])

        cands = [h for _, h in sorted(sampled, reverse=True) if allowed(h) and when(h) >= not_before]
        # Aralık kısaltılmaz: sığmayan tweet ertesi güne kalır
        picked: list[int] = []
        gap = max(min_gap, 0.5)
        for h in cands:
            t = when(h)
            if all(abs((t - x).total_seconds()) >= gap * 3600 - 1 for x in taken + [when(p) for p in picked]):
                picked.append(h)
            if len(picked) == n:
                break
        top = set(best_by_mean[:6])
        return [{"at": when(h), "hour": h, "explore": h not in top} for h in sorted(picked, key=lambda x: x or 24)]

    def report(self) -> dict:
        res = {}
        for dt, key in ((0, "weekday"), (1, "weekend")):
            est = self.estimate(dt)
            means = [e[0] for e in est]
            lo, hi = min(means), max(means)
            res[key] = [round((m - lo) / (hi - lo or 1) * 100) for m in means]
            res[key + "_best"] = sorted(range(24), key=lambda h: means[h], reverse=True)[:4]
        n = len(self.obs)
        res["scored"] = n
        res["learning"] = min(100, round(n / 30 * 100))
        res["phase"] = ("Başlangıç: Türkiye ortalamasıyla deniyor" if n < 5 else
                        "Öğreniyor: saatleri deneyip karşılaştırıyor" if n < 30 else
                        "Oturdu: en iyi saatlerde atıyor, ara ara yeni saat deniyor")
        return res
