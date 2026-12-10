"""Paylaşım saati analizi.

Mantık
------
1. Her paylaşılan reels 24. saatteki (yoksa en son ölçülen ≥6. saat) verisiyle
   puanlanır:
       puan = ln(1 + izlenme) + 4 * etkileşim_oranı
       etkileşim_oranı = (beğeni + 2*yorum + 3*kaydetme + 4*paylaşım) / izlenme
   Kaydetme ve paylaşım keşfet algoritmasında en güçlü sinyaller, ağırlıkları
   o yüzden yüksek.

2. Hesap büyüdükçe bütün videolar daha çok izlenir; bu yüzden ham puan değil,
   o hesabın komşu videolarının ortancasına göre FARK kullanılır
   ("bu video, o dönemdeki diğer videolarına göre ne kadar iyi gitti?").
   Böylece saat etkisi, hesap büyümesinden ayrılır.

3. Gün 24 saatlik dilime ayrılır, hafta içi / hafta sonu ayrı tutulur.
   Her dilimin tahmini = başlangıç bilgisi (Türkiye Reels yoğunluk eğrisi)
   + o dilimde ve yakın dilimlerde (±1-2 saat) paylaşılan videoların farkları.
   Veri arttıkça başlangıç bilgisinin etkisi azalır, hesabın kendi verisi baskın olur.
   Diğer hesapların verisi de düşük ağırlıkla katılır (aynı kitle varsayımı).

4. Saat seçimi "Thompson örneklemesi" ile yapılır: her dilim için
   tahmin ± belirsizlik kadar rastgele bir değer çekilir, en yüksekler seçilir.
   Az denenmiş saatlerin belirsizliği yüksek olduğu için ara ara onlar da
   denenir (keşif); veri biriktikçe bot en iyi saatlere yerleşir.

5. Dakika: algoritma ilk 30-60 dakikadaki etkileşime bakar. Bu yüzden video,
   yoğun saatin BAŞINDAN 6-20 dakika önce atılır; ilk saati tam yoğunluğa denk gelir.
"""
import hashlib
import math
import random
import statistics
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from .utils import TZ, local

# Türkiye'de Reels kullanım yoğunluğu (0-1), saat 0..23 — başlangıç bilgisi
PRIOR = {
    0: [0.55, 0.35, 0.20, 0.10, 0.08, 0.08, 0.15, 0.30, 0.40, 0.40, 0.42, 0.50,
        0.68, 0.70, 0.55, 0.50, 0.55, 0.62, 0.72, 0.85, 0.95, 1.00, 0.92, 0.75],  # hafta içi
    1: [0.70, 0.50, 0.30, 0.15, 0.10, 0.08, 0.10, 0.15, 0.25, 0.35, 0.50, 0.60,
        0.70, 0.75, 0.75, 0.70, 0.70, 0.72, 0.78, 0.86, 0.95, 1.00, 0.95, 0.85],  # hafta sonu
}
PRIOR_SCALE = 0.5      # başlangıç eğrisinin log-puan karşılığı
PRIOR_WEIGHT = 1.5     # başlangıç bilgisi kaç videoluk veri sayılır
OTHER_ACC_W = 0.35     # diğer hesapların verisinin ağırlığı
HOUR_KERNEL = {0: 1.0, 1: 0.45, 2: 0.15}
OTHER_DAYTYPE_W = 0.5
DEFAULT_SPREAD = 0.6
CHECKPOINTS = [1, 3, 6, 24, 48]


def daytype(d: date) -> int:
    return 1 if d.weekday() >= 5 else 0


def _prior_r(dt: int) -> list[float]:
    vals = PRIOR[dt]
    mean = sum(vals) / len(vals)
    return [PRIOR_SCALE * math.log(v / mean) for v in vals]


def score_from_metrics(ms: dict) -> float | None:
    """Bir reels'in kalite puanı. ms: {checkpoint: satır}"""
    m = ms.get(24) or ms.get(48)
    if m is None:
        later = [cp for cp in ms if cp >= 6]
        if not later:
            return None
        m = ms[max(later)]
    views = max(m.get("views") or 0, m.get("likes") or 0)
    eng = ((m.get("likes") or 0) + 2 * (m.get("comments") or 0)
           + 3 * (m.get("saves") or 0) + 4 * (m.get("shares") or 0)) / max(views, 30)
    return math.log1p(views) + 4 * min(eng, 0.5)


@dataclass
class Obs:
    account: str
    post_id: int
    hour: int
    dtype: int
    score: float
    rel: float = 0.0


def _relative(obs: list[Obs], posted_order: dict[int, float]):
    """Her hesabın puanlarını o dönemdeki komşu videolarına göre farka çevirir."""
    by_acc: dict[str, list[Obs]] = {}
    for o in obs:
        by_acc.setdefault(o.account, []).append(o)
    for items in by_acc.values():
        items.sort(key=lambda o: posted_order[o.post_id])
        scores = [o.score for o in items]
        for i, o in enumerate(items):
            neigh = scores[max(0, i - 5):i] + scores[i + 1:i + 6]
            o.rel = o.score - statistics.median(neigh) if neigh else 0.0


class Model:
    def __init__(self, posts, metrics_by_post: dict[int, dict]):
        """posts: status='posted' satırları; metrics_by_post: db.all_metrics()"""
        self.obs: list[Obs] = []
        order = {}
        for p in posts:
            s = score_from_metrics(metrics_by_post.get(p["id"], {}))
            if s is None or not p["posted_at"]:
                continue
            # Tahmin edilen dilim, paylaşımın denk geldiği yoğun saattir:
            # 20:47'de atılan video 21:00 dilimini ölçer.
            t = local(p["posted_at"] + 25 * 60)
            self.obs.append(Obs(p["username"], p["id"], t.hour, daytype(t.date()), s))
            order[p["id"]] = p["posted_at"]
        _relative(self.obs, order)
        rels = [o.rel for o in self.obs]
        self.spread = max(0.35, statistics.pstdev(rels)) if len(rels) >= 5 else DEFAULT_SPREAD

    def scored_count(self, account: str) -> int:
        return sum(1 for o in self.obs if o.account == account)

    def estimate(self, account: str, dt: int) -> list[tuple[float, float, float]]:
        """Her saat için (tahmin, belirsizlik, etkili veri sayısı)."""
        prior = _prior_r(dt)
        out = []
        for h in range(24):
            wsum, rsum = 0.0, 0.0
            for o in self.obs:
                d = min(abs(o.hour - h), 24 - abs(o.hour - h))
                kw = HOUR_KERNEL.get(d)
                if kw is None:
                    continue
                w = kw * (1.0 if o.dtype == dt else OTHER_DAYTYPE_W) * (1.0 if o.account == account else OTHER_ACC_W)
                wsum += w
                rsum += w * o.rel
            mean = (PRIOR_WEIGHT * prior[h] + rsum) / (PRIOR_WEIGHT + wsum)
            sd = self.spread / math.sqrt(PRIOR_WEIGHT + wsum)
            out.append((mean, sd, wsum))
        return out

    def explore_scale(self, account: str) -> float:
        n = self.scored_count(account)
        return 1.0 if n < 15 else 0.7 if n < 40 else 0.45

    def pick_hours(self, account: str, day: date, n: int, *, not_before: datetime,
                   taken: list[datetime], min_gap: int, quiet: tuple[int, int]) -> list[dict]:
        """O gün için n tane paylaşım zamanı seçer.

        taken: aralık kontrolü için o güne yakın (önceki/sonraki gün dahil) dolu zamanlar.
        Gece 00:00 dilimi o günün sonu sayılır (23:4x'te atılır).
        """
        if n <= 0:
            return []
        dt = daytype(day)
        est = self.estimate(account, dt)
        # Aynı gün/hesap/veri durumu için aynı sonucu ver (plan her dakika değişmesin)
        seed = hashlib.sha256(f"{account}|{day}|{len(self.obs)}".encode()).hexdigest()
        rng = random.Random(int(seed[:16], 16))
        scale = self.explore_scale(account)
        sampled = [(est[h][0] + scale * est[h][1] * rng.gauss(0, 1), h) for h in range(24)]
        minutes = {h: rng.randint(6, 20) for h in range(24)}
        best_by_mean = sorted(range(24), key=lambda h: est[h][0], reverse=True)

        def allowed(h):
            qs, qe = quiet
            in_quiet = (qs <= h < qe) if qs < qe else (h >= qs or h < qe)
            return not in_quiet

        def when(h):
            base = datetime(day.year, day.month, day.day, tzinfo=TZ) + timedelta(hours=h if h else 24)
            return base - timedelta(minutes=minutes[h])

        candidates = [h for _, h in sorted(sampled, reverse=True) if allowed(h) and when(h) >= not_before]
        for gap in range(max(min_gap, 1), 0, -1):
            picked: list[int] = []
            for h in candidates:
                t = when(h)
                if all(abs((t - x).total_seconds()) >= gap * 3600 - 1 for x in taken + [when(p) for p in picked]):
                    picked.append(h)
                if len(picked) == n:
                    break
            if len(picked) == n or gap == 1:
                break
        top = set(best_by_mean[:6])
        out = [{"at": when(h), "hour": h, "explore": h not in top, "estimate": est[h][0]} for h in picked]
        # Günde saat sayısından fazla paylaşım istenirse (ör. 20-30) en iyi saatlere yarım saatlik ek dilimler
        if len(out) < n:
            times = taken + [o["at"] for o in out]
            for back in (30, 45, 15):
                for h in candidates:
                    if len(out) >= n:
                        break
                    t = when(h) - timedelta(minutes=back)
                    if t < not_before or not allowed(t.hour):
                        continue
                    if all(abs((t - x).total_seconds()) >= 14 * 60 for x in times):
                        out.append({"at": t, "hour": h, "explore": h not in top, "estimate": est[h][0]})
                        times.append(t)
        return sorted(out, key=lambda o: o["at"])

    def report(self, account: str | None) -> dict:
        """Panel için: saat saat tahminler ve en iyi saatler."""
        acc = account or ""
        res = {}
        for dt, key in ((0, "weekday"), (1, "weekend")):
            est = self.estimate(acc, dt)
            means = [e[0] for e in est]
            lo, hi = min(means), max(means)
            res[key] = [
                {"hour": h, "score": round((est[h][0] - lo) / (hi - lo or 1) * 100),
                 "data": round(est[h][2], 1), "sure": round(1 - est[h][1] / (self.spread / math.sqrt(PRIOR_WEIGHT)), 2)}
                for h in range(24)
            ]
            res[key + "_best"] = sorted(range(24), key=lambda h: means[h], reverse=True)[:4]
        n = self.scored_count(acc) if account else len(self.obs)
        res["scored"] = n
        res["learning"] = min(100, round(n / 30 * 100))
        res["phase"] = ("Başlangıç: Türkiye ortalamasıyla deniyor" if n < 5 else
                        "Öğreniyor: saatleri deneyip karşılaştırıyor" if n < 30 else
                        "Oturdu: en iyi saatlerde paylaşıyor, ara ara yeni saat deniyor")
        return res
