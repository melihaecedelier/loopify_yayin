"""Fotoğraftan örgü şeması ve tarif çıkarır (ilmek tespiti -> esnek ızgara -> tarif).

Çalıştırma:  python tarif.py foto.jpg
Seçenekler:  --agirlik <last.pt yolu>   --conf 0.25   --dairesel   --sira 20   --sutun 20
Çıktı:       cikti/<ad>_sema.png, _overlay.png, _tarif.txt, _izgara.txt (degerlendir.py için)

Varsayımlar:
  * Fotoğraf dik durur, örgünün başlangıç (ilk sıra) kenarı altta kalır.
  * Fotoğraf örgünün ön yüzünü gösterir.
  * Varsayılan düz (gidiş-dönüş) örgüdür: tek sıralar sağdan sola ve görünen gibi,
    çift sıralar soldan sağa ve düz/ters yer değiştirerek yazılır. Dairesel örgüde
    --dairesel kullan, tüm sıralar sağdan sola ve görünen gibi yazılır.
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import find_peaks

DEFAULT_WEIGHTS = "runs/detect/final_runs/son_model/weights/last.pt"
UNKNOWN = -1
DRIFT = True
LATTICE = True                # sıra/sütun sayısı verilmediğinde kafes uydurma kullan (--eski-izgara ile kapanır)


# ------------------------------ ızgara kurma (YOLO'dan bağımsız) ------------------------------
def dedup(points, scale, confs, thr=0.5):
    """Aynı ilmeğe çizilmiş çift kutuları eler (güveni yüksek olan kalır). scale = (sütun, satır) aralığı."""
    keep = []
    for i in np.argsort(-confs):
        if keep:
            d = (points[keep] - points[i]) / scale
            if ((d ** 2).sum(axis=1) < thr ** 2).any():
                continue
        keep.append(i)
    return np.array(keep)


def estimate_angle(centers, h):
    """Satırlar yatay olana kadar döndürülecek açıyı (derece) bulur (izdüşüm profili)."""
    bin_ = max(h / 4, 1.0)
    best, best_score = 0.0, -1.0
    for deg in np.arange(-15, 15.01, 0.5):
        t = np.deg2rad(deg)
        y = -centers[:, 0] * np.sin(t) + centers[:, 1] * np.cos(t)
        counts, _ = np.histogram(y, bins=np.arange(y.min(), y.max() + bin_, bin_))
        score = float((counts.astype(float) ** 2).sum())
        if score > best_score:
            best, best_score = float(deg), score
    return best


def estimate_pitch(values, size):
    """Konumların kendi yinelenme aralığını (otokorelasyon) bulur; bulamazsa size döner.

    Kutular ilmekten büyük çizildiyse kutu boyutu aralığı olduğundan büyük gösterir,
    bu yüzden aralık kutudan değil konumlardan kestirilir.
    """
    bin_ = max(size / 16, 1.0)
    edges = np.arange(values.min() - bin_, values.max() + 2 * bin_, bin_)
    counts, _ = np.histogram(values, bins=edges)
    k = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2)
    c = np.convolve(counts.astype(float), k / k.sum(), mode="same")
    c = c - c.mean()
    ac = np.correlate(c, c, mode="full")[len(c) - 1:]
    lo, hi = int(0.25 * size / bin_), int(min(2.5 * size / bin_, len(ac) - 1))
    if hi - lo < 3:
        return size
    seg = ac[lo:hi]
    peaks, _ = find_peaks(seg)
    if len(peaks) == 0:
        return size
    if seg[peaks].max() <= 0:
        return size
    strong = [q for q in peaks if seg[q] >= 0.6 * seg[peaks].max()]     # ilk güçlü tepe (katlarını değil)
    if not strong:
        return size
    return float((lo + strong[0]) * bin_)


def axis_centers(values, size, min_prom=0.1):
    """Bir eksendeki değerlerin yoğunlaştığı yerleri (satır veya sütun merkezleri) bulur."""
    bin_ = max(size / 8, 1.0)
    edges = np.arange(values.min() - bin_, values.max() + 2 * bin_, bin_)
    counts, edges = np.histogram(values, bins=edges)
    k = np.exp(-0.5 * (np.arange(-5, 6) / 1.5) ** 2)
    sm = np.convolve(counts.astype(float), k / k.sum(), mode="same")
    peaks, _ = find_peaks(sm, distance=max(1, int(0.6 * size / bin_)), prominence=min_prom * sm.max())
    return (edges[peaks] + edges[peaks + 1]) / 2


def axis_centers_n(values, size, n=None):
    """n verilmişse, merkez sayısını n'e en çok yaklaştıran eşiği seçer (seyrek kenar sıraları için)."""
    if not n:
        return axis_centers(values, size)
    best, best_gap = None, None
    for prom in (0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2, 0.3):
        c = axis_centers(values, size, prom)
        gap = abs(len(c) - n)
        if best is None or gap < best_gap or (gap == best_gap and prom > 0):   # eşitlikte daha yüksek eşik (daha temkinli)
            best, best_gap = c, gap
    return best


def split_heavy(values, centers, size, n, tol=0.6):
    """Beklenenden az merkez varsa, iki sırayı (sütunu) birleştirmiş görünen merkezi ikiye böler.

    Birleşmiş bir merkezde diğerlerinin yaklaşık iki katı tespit toplanır. Böyle bir
    merkez yoksa (ör. kenardaki bir sıra hiç bulunamamışsa) bölmez.
    """
    centers = list(centers)
    for _ in range(n - len(centers)):
        c = np.array(centers)
        idx, ok = assign(values, c, size, tol)
        counts = np.array([(ok & (idx == i)).sum() for i in range(len(c))])
        i = int(counts.argmax())
        if counts[i] < 1.5 * np.median(counts):
            break
        v = values[ok & (idx == i)]
        lo, hi = np.percentile(v, 25), np.percentile(v, 75)
        for _ in range(10):                         # 2-means
            m = np.abs(v - lo) < np.abs(v - hi)
            if m.all() or (~m).all():
                break
            lo, hi = v[m].mean(), v[~m].mean()
        centers[i:i + 1] = [lo, hi]
        centers.sort()
    return np.array(centers)


def assign(values, centers, size, tol=0.6):
    d = np.abs(values[:, None] - centers[None, :])
    idx = d.argmin(axis=1)
    return idx, d[np.arange(len(values)), idx] < tol * size


def trim(grid, min_fill=0.4):
    """Dış kenarlardaki seyrek (çoğu tespit edilememiş) satır ve sütunları atar."""
    filled = lambda a: float((a != UNKNOWN).mean())
    t = b = l = r = 0
    while grid.shape[0] > 1 and filled(grid[0]) < min_fill:
        grid = grid[1:]
        t += 1
    while grid.shape[0] > 1 and filled(grid[-1]) < min_fill:
        grid = grid[:-1]
        b += 1
    while grid.shape[1] > 1 and filled(grid[:, 0]) < min_fill:
        grid = grid[:, 1:]
        l += 1
    while grid.shape[1] > 1 and filled(grid[:, -1]) < min_fill:
        grid = grid[:, :-1]
        r += 1
    return grid, (t, b, l, r)


def best_window(fill, n):
    """Eksen boyunca dolu hücre oranlarından, n uzunluğundaki en dolu ardışık pencereyi seçer."""
    if len(fill) <= n:
        return 0, len(fill)
    s = int(np.convolve(fill, np.ones(n), mode="valid").argmax())
    return s, s + n


def fit_expected(grid, n_rows=None, n_cols=None):
    """Gerçek sıra/sütun sayısı biliniyorsa kırpma eşiği yerine en dolu pencereyi seçer."""
    R, C = grid.shape
    r0, r1 = (0, R) if not n_rows else best_window((grid != UNKNOWN).mean(axis=1), n_rows)
    sub = grid[r0:r1]
    c0, c1 = (0, C) if not n_cols else best_window((sub != UNKNOWN).mean(axis=0), n_cols)
    return sub[:, c0:c1], (r0, R - r1, c0, C - c1)


def _rotate(centers, deg):
    t = np.deg2rad(deg)
    return (centers[:, 0] * np.cos(t) + centers[:, 1] * np.sin(t),
            -centers[:, 0] * np.sin(t) + centers[:, 1] * np.cos(t))


def lattice_fit(v, size, lo=0.7, hi=1.15, step=0.004):
    """Konumları en iyi açıklayan düzenli aralığı bulur: aralık [lo*boyut, hi*boyut] içinde,
    konumların faz uyumu (Rayleigh) en büyük olan p seçilir. Aralığın katlarını (ör. seyrek ters ilmek
    bölgesinde 2p) elemek için üst sınır kutu boyutuna bağlıdır. döner: p, ofset o (konum = o + p*k)."""
    best = (-1.0, None, None)
    for p in np.arange(lo * size, hi * size, step * size):
        z = np.exp(2j * np.pi * np.asarray(v, float) / p).mean()
        if abs(z) > best[0]:
            best = (abs(z), p, np.angle(z) / (2 * np.pi) * p)
    return best[1], best[2]


def neighbor_pitch(v, other, cross, size):
    """Bu eksendeki aralığı komşu tespitlerden tahmin eder: çapraz eksende aynı hizadaki (|fark| < 0.4*cross)
    tespitleri gruplar, grup içi ardışık mesafelerin alt kısmının medyanını alır. Eksik tespitler mesafeyi
    2 katına çıkardığından yalnızca alt çeyreğin 1,5 katına kadar olan değerler kullanılır. Yetersiz veri varsa None."""
    order = np.argsort(other)
    cuts = np.where(np.diff(other[order]) > 0.4 * cross)[0]
    d = []
    for g in np.split(order, cuts + 1):
        d += list(np.diff(np.sort(v[g])))
    d = np.array([x for x in d if 0.5 * size < x < 1.6 * size])
    if len(d) < 15:
        return None
    q = np.percentile(d, 25)
    return float(np.median(d[d <= 1.5 * q]))


def lattice_axis(v, size, conf, trunc, cls, other, cross, min_support=0.3, olcek=1.0, p_sabit=None):
    """Bir eksen için düzenli kafes kurar. Kafes, kesik olmayan ve güveni yeterli tespitlerden uydurulur;
    kesik (fotoğraf kenarında yarım kalmış) tespitler yalnızca kenardaki sıranın var olduğunu göstermek için sayılır.
    Kenarda yeterince desteklenmeyen (az tespitli) eksenler atılır. döner: merkezler, aralık."""
    v = np.asarray(v, float)
    use = (conf >= 0.4) & ~trunc
    if use.sum() < 10:
        use = ~trunc if (~trunc).sum() >= 10 else np.ones(len(v), bool)
    fit = use
    if cls is not None:                                  # aralığı çoğunluk sınıfından uydur: seyrek tespit edilen
        major = np.bincount(cls[use]).argmax()           # türün (ör. ters ilmek) katı aralıklar tepeyi saptırabiliyor
        if (cls[use] == major).sum() >= 0.6 * use.sum() and (cls[use] == major).sum() >= 10:
            fit = use & (cls == major)
    p0 = neighbor_pitch(v[fit], np.asarray(other)[fit], cross, size)
    if p0 is None:
        p0, _ = lattice_fit(v[fit], size)
    p0 = p0 * olcek                                          # kullanıcı aralığı elle büyütüp/küçülttüyse (ör. yarıya bölünmüş sütunlar)
    if p_sabit:                                              # açı elle değiştiriliyorsa aralık otomatik çözümden alınır (yarıya/ikiye zıplamasın)
        p, o = lattice_fit(v[fit], float(p_sabit), lo=0.98, hi=1.02, step=0.001)
    else:
        p, o = lattice_fit(v[fit], p0, lo=0.92, hi=1.08, step=0.001)      # komşu mesafesi çevresinde faz uyumu ile ince arama
    k = np.round((v - o) / p).astype(int)
    k0 = k.min()
    k_all = k - k0
    cnt = np.bincount(k - k0)
    core = np.bincount(k[use] - k0, minlength=len(cnt))
    med = np.median(core[core > 0])
    ok = np.where(cnt >= min_support * med)[0]
    # Kumaş tam düzenli değildir: bir sütun/sıra iki kafes indeksinin arasına düşüp ikiye bölünebilir.
    # Komşu iki indeksin tespitleri toplam olarak tek eksen kadar ve dar bir bant içindeyse tek eksen say.
    centers, i = [], 0
    while i < len(ok):
        k = ok[i]
        if (i + 1 < len(ok) and ok[i + 1] == k + 1 and cnt[k] + cnt[k + 1] <= 1.4 * med):
            sel = (k_all == k) | (k_all == k + 1)
            vals = v[sel]
            if len(vals) and np.percentile(vals, 75) - np.percentile(vals, 25) < 0.5 * p:
                centers.append(float(np.median(vals)))
                i += 2
                continue
        centers.append(float(o + p * (k + k0)))
        i += 1
    return np.array(centers), float(p)               # iç kısımdaki desteksiz (boş) eksenler de atılır


def drift_refine(xs, ys, row_c, col_c, pw, ph, iters=3, deg=2):
    """Büyük desenlerde kayma: kumaş hafif eğri/perspektifli olabilir, tek bir düzgün kafes sona doğru kayar.
    Tespitlerin kendi hücre merkezinden sapması, konumun düzgün (düşük dereceli) bir fonksiyonu olarak uydurulup
    çıkarılır; merkezler de atanan tespitlerin medyanına çekilir. döner: xs, ys, row_c, col_c"""
    xs, ys = xs.copy(), ys.copy()
    row_c, col_c = row_c.copy(), col_c.copy()
    for _ in range(iters):
        ri, rok = assign(ys, row_c, ph, 0.45)
        ci, cok = assign(xs, col_c, pw, 0.45)
        if rok.sum() >= 50:
            dy = ys[rok] - row_c[ri[rok]]
            co = np.polyfit(xs[rok], dy, deg)
            ys = ys - (np.polyval(co, xs) - np.median(np.polyval(co, xs[rok])))
        if cok.sum() >= 50:
            dx = xs[cok] - col_c[ci[cok]]
            co = np.polyfit(ys[cok], dx, deg)
            xs = xs - (np.polyval(co, ys) - np.median(np.polyval(co, ys[cok])))
        ri, rok = assign(ys, row_c, ph, 0.45)
        ci, cok = assign(xs, col_c, pw, 0.45)
        for k in range(len(row_c)):
            sel = rok & (ri == k)
            if sel.sum() >= 3:
                row_c[k] = float(np.median(ys[sel]))
        for k in range(len(col_c)):
            sel = cok & (ci == k)
            if sel.sum() >= 3:
                col_c[k] = float(np.median(xs[sel]))
    return xs, ys, row_c, col_c


def build_grid(centers, sizes, classes, confs, n_rows=None, n_cols=None, birlestir=0.45, olcek_x=1.0, olcek_y=1.0, aci=None, aralik=None):
    """Tespitlerden (merkez, boyut, sınıf, güven) satır x sütun sınıf matrisi kurar."""
    w, h = float(np.median(sizes[:, 0])), float(np.median(sizes[:, 1]))
    deg = estimate_angle(centers, h) if aci is None else float(aci)
    xs, ys = _rotate(centers, deg)
    pw, ph = estimate_pitch(xs, w), estimate_pitch(ys, h)      # sütun ve satır aralığı
    if LATTICE and not n_rows:
        ph = 0.85 * h                  # otokorelasyon aralığın katını seçebiliyor; kafes aşaması gerçek aralığı bulur
    deg = estimate_angle(centers, ph) if aci is None else float(aci)
    xs, ys = _rotate(centers, deg)
    keep = dedup(np.column_stack([xs, ys]), np.array([pw, ph]), confs)
    if birlestir and birlestir > 0:        # kutu boyutuna göre çok yakın noktaları tek ilmek say (aralık küçük tahmin edildiğinde)
        p2 = np.column_stack([xs, ys])[keep]
        k2 = dedup(p2, np.array([w, h]), confs[keep], thr=birlestir)
        keep = keep[np.sort(k2)]
    classes, confs, xs, ys = classes[keep], confs[keep], xs[keep], ys[keep]

    trunc = ((sizes[:, 1] < 0.7 * h) | (sizes[:, 0] < 0.7 * w))[keep]
    auto_r, auto_c = LATTICE and not n_rows, LATTICE and not n_cols
    if auto_r:
        row_c, ph = lattice_axis(ys, h, confs, trunc, classes, xs, pw, olcek=olcek_y, p_sabit=None if aralik is None else aralik[1])
    else:
        row_c = axis_centers_n(ys, ph, n_rows)
    if auto_c:
        col_c, pw = lattice_axis(xs, w, confs, trunc, classes, ys, ph, olcek=olcek_x, p_sabit=None if aralik is None else aralik[0])
    else:
        col_c = axis_centers_n(xs, pw, n_cols)
    if n_rows and len(row_c) < n_rows:
        row_c = split_heavy(ys, row_c, ph, n_rows)
    if n_cols and len(col_c) < n_cols:
        col_c = split_heavy(xs, col_c, pw, n_cols)
    if DRIFT and auto_r and auto_c:
        xs, ys, row_c, col_c = drift_refine(xs, ys, row_c, col_c, pw, ph)
    ri, rok = assign(ys, row_c, ph)
    ci, cok = assign(xs, col_c, pw)
    grid = np.full((len(row_c), len(col_c)), UNKNOWN, dtype=int)
    best = np.full(grid.shape, -1.0)
    for i in np.where(rok & cok)[0]:
        if confs[i] > best[ri[i], ci[i]]:
            best[ri[i], ci[i]] = confs[i]
            grid[ri[i], ci[i]] = classes[i]
    used = rok & cok
    row_counts = np.bincount(ri[used], minlength=len(row_c))
    col_counts = np.bincount(ci[used], minlength=len(col_c))
    collided = int(used.sum() - (grid != UNKNOWN).sum())
    if n_rows or n_cols:
        final, off = fit_expected(grid, n_rows, n_cols)
    elif auto_r and auto_c:
        final, off = grid, (0, 0, 0, 0)                  # kafes yöntemi kenarları zaten destek eşiğiyle eledi
    else:
        final, off = trim(grid)
    return dict(grid=final, angle=deg, w=pw, h=ph, kept=keep, raw_shape=grid.shape, trimmed=off,
                row_c=row_c, col_c=col_c,
                row_counts=row_counts, col_counts=col_counts,
                unassigned=int((~used).sum()), collided=collided,
                det=dict(ri=ri, ci=ci, used=used, classes=classes, confs=confs, xs=xs, ys=ys))


def fill_unknown(grid, knit_id, purl_id):
    """Bilinmeyen (?) hücreleri tahminle doldurur ve hangilerinin tahmin olduğunu döndürür.
    Kural: alttaki/üstteki bilinen komşu aynıysa onu al; tek komşu biliniyorsa onu al;
    hiç bilinen dikey komşu yoksa sağ/sol komşuya, o da yoksa ızgaradaki çoğunluk sınıfına bak.
    Bunlar fotoğraftan okunmuş değil, tahmindir; şemada ve ızgara dosyasında ayrıca işaretlenir."""
    g = grid.copy()
    est = np.zeros(g.shape, dtype=bool)
    R, C = g.shape
    known = g[g != UNKNOWN]
    major = knit_id if (known == knit_id).sum() > (known == purl_id).sum() else purl_id
    for _ in range(R + C):                      # boş sıralar için tahmin yukarıdan aşağıya yayılsın
        todo = np.argwhere(g == UNKNOWN)
        if len(todo) == 0:
            break
        new = []
        for r, c in todo:
            up = g[r - 1, c] if r > 0 else UNKNOWN
            dn = g[r + 1, c] if r < R - 1 else UNKNOWN
            vals = [v for v in (up, dn) if v != UNKNOWN]
            if not vals:
                vals = [v for v in (g[r, c - 1] if c > 0 else UNKNOWN,
                                    g[r, c + 1] if c < C - 1 else UNKNOWN) if v != UNKNOWN]
            if vals and len(set(vals)) == 1:
                new.append((r, c, vals[0]))
            elif vals:                           # komşular çelişiyor: çoğunluk sınıfı
                new.append((r, c, major))
        if not new:
            break
        for r, c, v in new:                      # aynı turda eklenenler birbirini etkilemesin
            g[r, c] = v; est[r, c] = True
    g[g == UNKNOWN] = major
    est |= (grid == UNKNOWN)
    return g, est


# ------------------------------ tarif metni ------------------------------
def complete_symmetry(grid, min_agree=0.9, margin=0.06):
    """Desen simetrikse (sağ-sol veya üst-alt) okunamayan hücreleri aynadaki karşılığından tamamlar.
    Simetri yalnızca iki yansıyan hücre çiftinin çoğu bilindiğinde ve uyum çoğunluk sınıfı tabanının
    belirgin üstündeyse kabul edilir; aksi halde hiçbir şey doldurulmaz.
    döner: yeni ızgara, doldurulan hücre maskesi, bilgi metni (ya da None)"""
    g = grid.copy()
    est = np.zeros(g.shape, bool)
    known = g[g != UNKNOWN]
    if known.size == 0:
        return g, est, None
    vals, cnts = np.unique(known, return_counts=True)
    base = cnts.max() / known.size
    need = max(min_agree, base + margin)
    for name, m in (("sağ-sol", g[:, ::-1]), ("üst-alt", g[::-1, :])):
        both = (g != UNKNOWN) & (m != UNKNOWN)
        if both.sum() < 0.25 * g.size:
            continue
        ag = ((g == m) & both).sum() / both.sum()
        if ag >= need:
            fill = (g == UNKNOWN) & (m != UNKNOWN)
            g[fill] = m[fill]
            est |= fill
            return g, est, f"{name} simetri (uyum %{100 * ag:.0f})"
    return g, est, None


def tarif_satirlari(grid, knit_id, dairesel=False):
    """Sıra 1 = fotoğrafta en alttaki sıra."""
    R = grid.shape[0]
    lines = []
    for n in range(1, R + 1):
        row = grid[R - n]
        on_yuz = dairesel or n % 2 == 1
        seq = row[::-1] if on_yuz else row                  # ön yüz: sağdan sola, geri sıra: soldan sağa
        tokens = []
        for v in seq:
            if v == UNKNOWN:
                tokens.append("belirsiz")
            else:
                duz = (v == knit_id) if on_yuz else (v != knit_id)   # geri sırada düz/ters yer değiştirir
                tokens.append("düz" if duz else "ters")
        parts, i = [], 0
        while i < len(tokens):
            j = i
            while j < len(tokens) and tokens[j] == tokens[i]:
                j += 1
            parts.append(f"{j - i} {tokens[i]}")
            i = j
        yon = "ön yüz, sağdan sola" if on_yuz and not dairesel else ("dairesel" if dairesel else "geri sıra, soldan sağa")
        lines.append(f"Sıra {n} ({yon}): " + ", ".join(parts))
    return lines


def tarif_metni(grid, knit_id, dairesel=False, dil="tr"):
    """Okunaklı, başlıklı tarif metni. dil="tr": d = düz, t = ters;  dil="en": k = knit, p = purl;  ? = okunamayan ilmek."""
    en = dil == "en"
    R, C = grid.shape
    if en:
        out = ["KNITTING PATTERN", "=" * 16, f"Size: {C} stitches x {R} rows", "",
               "Abbreviations:  k = knit   p = purl   ? = stitch not readable in the photo", ""]
        out.append("Worked in the round: every row from the right side, right to left." if dairesel else
                   "Worked flat: odd rows from the right side (right to left), even rows from the wrong side (left to right).")
        out += ["Row 1 is the bottom row of the chart; the chart shows the right side.", ""]
    else:
        out = ["ÖRGÜ TARİFİ", "=" * 11, f"Boyut: {C} ilmek x {R} sıra", "",
               "Kısaltmalar:  d = düz ilmek   t = ters ilmek   ? = fotoğrafta okunamayan ilmek", ""]
        out.append("Dairesel örgü: tüm sıralar ön yüzden, sağdan sola örülür." if dairesel else
                   "Gidiş-dönüş örgü: tek sıralar ön yüzden (sağdan sola), çift sıralar arka yüzden (soldan sağa) örülür.")
        out += ["Sıra 1 şemanın en alt satırıdır; şema ön yüzü gösterir.", ""]
    duz_h, ters_h = ("k", "p") if en else ("d", "t")
    for n in range(1, R + 1):
        row = grid[R - n]
        on_yuz = dairesel or n % 2 == 1
        seq = row[::-1] if on_yuz else row
        tokens = []
        for v in seq:
            if v == UNKNOWN:
                tokens.append("?")
            else:
                duz = (v == knit_id) if on_yuz else (v != knit_id)
                tokens.append(duz_h if duz else ters_h)
        parts, i = [], 0
        while i < len(tokens):
            j = i
            while j < len(tokens) and tokens[j] == tokens[i]:
                j += 1
            parts.append(f"{j - i} {tokens[i]}")
            i = j
        if en:
            out.append(f"Row {n:>2} ({'RS' if on_yuz else 'WS'}):  " + ", ".join(parts) + f"   [{len(tokens)} sts]")
        else:
            yon = "ön yüz" if on_yuz else "arka yüz"
            out.append(f"{n:>2}. sıra ({yon}):  " + ", ".join(parts) + f"   [{len(tokens)} ilmek]")
    return "\n".join(out) + "\n"


def image_period_x(img):
    """Fotoğrafın kendisinden yatay ilmek aralığını (px) tahmin eder (kenar enerjisinin baskın periyodu).
    Tespit aralığıyla karşılaştırıp sütunların atlanıp atlanmadığını anlamak için kullanılır."""
    g = np.asarray(Image.open(img).convert("L") if isinstance(img, (str, Path)) else img.convert("L"), float)
    prof = np.abs(np.diff(g, axis=1)).mean(0)
    prof = (prof - prof.mean()) * np.hanning(len(prof))
    n = np.arange(len(prof))
    best, bp = -1.0, None
    for p in np.arange(8.0, len(prof) / 3, 0.25):
        a = abs((prof * np.exp(-2j * np.pi * n / p)).sum())
        if a > best:
            best, bp = a, p
    return bp


# ------------------------------ görseller ------------------------------
def _font(size):
    """Türkçe karakterleri (ı, ş, ü...) gösteren bir yazı tipi seçer."""
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


MOR_DUZ = "#a36bbd"      # düz ilmek simgesi: mor V
PEMBE_TERS = "#ec6f98"   # ters ilmek simgesi: pembe Ω
_SEMBOL_ONBELLEK = {}


def _bezier(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def _sembol_karo(duz, cell):
    """Hücre boyutunda şeffaf simge (4 kat büyük çizilip küçültülür: pürüzsüz kenar)."""
    anahtar = (duz, cell)
    if anahtar in _SEMBOL_ONBELLEK:
        return _SEMBOL_ONBELLEK[anahtar]
    yol = Path(__file__).parent / "assets" / ("duz.png" if duz else "ters.png")      # yeni yumuşak ilmek görselleri
    if yol.exists():
        try:
            ikon = Image.open(yol).convert("RGBA")
            ic = max(1, round(cell * .92))
            tile = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
            tile.paste(ikon.resize((ic, ic), Image.LANCZOS), ((cell - ic) // 2, (cell - ic) // 2))
            _SEMBOL_ONBELLEK[anahtar] = tile
            return tile
        except Exception:
            pass
    S = cell * 4
    tile = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    w = int(S * (.16 if duz else .13))
    if duz:
        renk = MOR_DUZ
        pts = [(.20, .28), (.50, .74), (.80, .28)]
    else:
        renk = PEMBE_TERS
        pts = [(.12, .78), (.36, .78)]
        pts += _bezier((.36, .78), (.30, .70), (.26, .62), (.26, .50))
        for i in range(25):                                   # üst yarım daire (merkez .5,.5  yarıçap .24)
            a = math.pi + math.pi * i / 24
            pts.append((.5 + .24 * math.cos(a), .5 + .24 * math.sin(a)))
        pts += _bezier((.74, .50), (.74, .62), (.70, .70), (.64, .78))
        pts += [(.88, .78)]
    pts = [(x * S, y * S) for x, y in pts]
    d.line(pts, fill=renk, width=w, joint="curve")
    r = w / 2
    for x, y in (pts[0], pts[-1]):                            # yuvarlak uçlar
        d.ellipse([x - r, y - r, x + r, y + r], fill=renk)
    tile = tile.resize((cell, cell), Image.LANCZOS)
    _SEMBOL_ONBELLEK[anahtar] = tile
    return tile


def draw_chart(grid, knit_id, path, cell=26, est=None, dil="tr"):
    R, C = grid.shape
    pad = 44
    img = Image.new("RGB", (max(pad + C * cell + 10, 600), R * cell + 34), "white")   # dar şemada da açıklama sığsın
    d = ImageDraw.Draw(img)
    f = _font(13)
    for r in range(R):
        d.text((6, r * cell + 5), str(R - r), fill="black", font=f)       # sıra 1 altta
        for c in range(C):
            v = grid[r, c]
            x0, y0 = pad + c * cell, r * cell
            fill = "white" if v == knit_id else ("#fff0f4" if v != UNKNOWN else "#ffe680")
            if est is not None and est[r, c]:                  # tahmin edilen hücre: mavimsi ton
                fill = "#d6ecff" if v == knit_id else "#bcd9f2"
            d.rectangle([x0, y0, x0 + cell, y0 + cell], fill=fill, outline="#f0c4ca")
            if v == UNKNOWN:
                d.text((x0 + 8, y0 + 5), "?", fill="black", font=f)
            else:
                img.paste(_sembol_karo(v == knit_id, cell), (x0, y0), _sembol_karo(v == knit_id, cell))
    d.text((pad, R * cell + 8), ("V = knit, Ω = purl, yellow ? = unreadable, blue = estimated; row 1 at the bottom" if dil == "en" else "V = düz, Ω = ters, sarı ? = belirsiz, mavi = tahmin; sıra 1 altta"), fill="black", font=_font(12))
    img.save(path)


def draw_overlay(foto, centers, classes, sizes, knit_id, path):
    img = Image.open(foto).convert("RGB")
    d = ImageDraw.Draw(img)
    rad = max(3, int(0.2 * float(np.median(np.minimum(sizes[:, 0], sizes[:, 1])))))
    for (x, y), c in zip(centers, classes):
        col = (255, 105, 180) if c == knit_id else (30, 144, 255)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col, outline="white")
    img.save(path)


# ------------------------------ ana akış ------------------------------
def main():
    ap = argparse.ArgumentParser(description="Fotoğraftan örgü tarifi çıkarır")
    ap.add_argument("foto")
    ap.add_argument("--agirlik", default=DEFAULT_WEIGHTS)
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--imgsz", type=int, default=1024, help="model giriş boyutu; ince örgülerde 1280-1536 dene")
    ap.add_argument("--dairesel", action="store_true")
    ap.add_argument("--sira", type=int, default=None, help="parçanın gerçek sıra sayısı (biliniyorsa)")
    ap.add_argument("--sutun", type=int, default=None, help="parçanın gerçek sütun (ilmek) sayısı (biliniyorsa)")
    ap.add_argument("--doldur", action="store_true", help="bilinmeyen hücreleri komşulardan tahmin et (tahminler ayrıca işaretlenir)")
    ap.add_argument("--simetri", action="store_true", help="desen simetrikse bilinmeyen hücreleri aynadan tamamla")
    ap.add_argument("--eski-izgara", action="store_true", help="sayı verilmediğinde kafes uydurma yerine eski histogram yöntemini kullan")
    a = ap.parse_args()
    global LATTICE
    LATTICE = not a.eski_izgara

    from ultralytics import YOLO
    model = YOLO(a.agirlik)
    names = {int(k): v for k, v in model.names.items()}
    knit_id = next(k for k, v in names.items() if v.lower() == "knit")

    r = model.predict(a.foto, imgsz=a.imgsz, conf=a.conf, max_det=1000, verbose=False)[0]
    xywh = r.boxes.xywh.cpu().numpy()
    classes = r.boxes.cls.cpu().numpy().astype(int)
    confs = r.boxes.conf.cpu().numpy()
    print("Tespit edilen kutu:", len(xywh))
    if len(xywh) < 20:
        print("Çok az ilmek bulundu. --conf değerini düşürmeyi veya fotoğrafı yakınlaştırmayı dene.")
        return

    res = build_grid(xywh[:, :2], xywh[:, 2:], classes, confs, a.sira, a.sutun)
    grid, keep = res["grid"], res["kept"]
    n_cells = grid.size
    print(f"Çift kutu elendikten sonra: {len(keep)} | eğim: {res['angle']:.1f}° | "
          f"ızgara: {grid.shape[0]} sıra x {grid.shape[1]} sütun | "
          f"dolu hücre: %{100 * (grid != UNKNOWN).sum() / n_cells:.0f}")

    ip = image_period_x(a.foto)
    W = Image.open(a.foto).size[0]
    if ip and 1.7 < res["w"] / ip < 2.4:
        print(f"UYARI: fotoğraftaki ilmek aralığı ~{ip:.0f} px, tespitlerdeki sütun aralığı {res['w']:.0f} px. "
              f"Sütunlar atlanmış olabilir (beklenen ~{W / ip:.0f} sütun, bulunan {grid.shape[1]}). --imgsz 1536 dene.")
    print(f"Sıra aralığı: {res['h']:.0f} px | sütun aralığı: {res['w']:.0f} px | "
          f"kutu medyanı (en x boy): {np.median(xywh[:, 2]):.0f} x {np.median(xywh[:, 3]):.0f} px")
    print("Satır merkezleri (px, üstten alta):", ", ".join(f"{v:.0f}" for v in res["row_c"]))
    print("Satırlar arası mesafe (px):", ", ".join(f"{v:.0f}" for v in np.diff(res["row_c"])))
    t, b, l, rt = res["trimmed"]
    print(f"Ham ızgara: {res['raw_shape'][0]} sıra x {res['raw_shape'][1]} sütun | "
          f"kenarlardan atılan (üst, alt, sol, sağ): {t}, {b}, {l}, {rt}")
    print("Satır başına tespit (üstten alta):", ", ".join(map(str, res["row_counts"])))
    print("Sütun başına tespit (soldan sağa):", ", ".join(map(str, res["col_counts"])))
    print(f"Hücreye atanamayan tespit: {res['unassigned']} | aynı hücreye düşen (çakışan): {res['collided']}")
    if a.sira and grid.shape[0] != a.sira:
        print(f"UYARI: ızgara {grid.shape[0]} sıra, beklenen {a.sira}. "
              + ("Eksik sıra hiç bulunamamış (kenarda olabilir)." if grid.shape[0] < a.sira else ""))
    if a.sutun and grid.shape[1] != a.sutun:
        print(f"UYARI: ızgara {grid.shape[1]} sütun, beklenen {a.sutun}.")

    est = None
    if a.doldur:
        purl_id = next(k for k in names if k != knit_id)
        grid, est = fill_unknown(grid, knit_id, purl_id)
        print(f"Tahminle doldurulan hücre: {int(est.sum())} (mavi, izgara dosyasında küçük harf)")

    if a.simetri and est is None:
        grid, est, bilgi = complete_symmetry(grid)
        print(f"Simetriyle tamamlanan hücre: {int(est.sum())}" + (f" ({bilgi})" if bilgi else " (simetri bulunamadı)"))

    out = Path("cikti")
    out.mkdir(exist_ok=True)
    stem = Path(a.foto).stem
    with open(out / f"{stem}_tespit.csv", "w", encoding="utf-8") as f:     # ham tespitler (ızgara kodunu çevrimdışı geliştirmek için)
        f.write("x,y,w,h,sinif,guven\n")
        for (x, y, bw, bh), c, cf in zip(xywh, classes, confs):
            f.write(f"{x:.1f},{y:.1f},{bw:.1f},{bh:.1f},{'K' if c == knit_id else 'P'},{cf:.3f}\n")
    draw_chart(grid, knit_id, out / f"{stem}_sema.png", est=est)
    draw_overlay(a.foto, xywh[keep, :2], classes[keep], xywh[keep, 2:], knit_id, out / f"{stem}_overlay.png")
    with open(out / f"{stem}_izgara.txt", "w", encoding="utf-8") as f:     # fotoğraftaki gibi: üst satır en üstte
        for r_i, row in enumerate(grid):
            f.write(" ".join(("?" if v == UNKNOWN else ("K" if v == knit_id else "P"))
                             if est is None or not est[r_i, c_i]
                             else ("k" if v == knit_id else "p")
                             for c_i, v in enumerate(row)) + "\n")
    lines = tarif_satirlari(grid, knit_id, a.dairesel)
    with open(out / f"{stem}_tarif.txt", "w", encoding="utf-8") as f:
        f.write(tarif_metni(grid, knit_id, a.dairesel))
    print("\n".join(lines[:5]), "\n...")
    print("Kaydedildi: cikti/ klasörü (şema, overlay, tarif)")


if __name__ == "__main__":
    main()
