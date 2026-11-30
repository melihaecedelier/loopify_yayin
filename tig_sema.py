"""Tığ şeması okuyucu: modelin bulduğu sembollerden sayım, işaretli görsel ve tahmini sıra/tur tarifi üretir."""
import math
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# model sınıf adı -> (Türkçe ad, kısaltma, renk)
SINIFLAR = {
    "ch": ("zincir", "zn", "#f2994a"),
    "sl_st": ("kaydırma", "kay", "#9b51e0"),
    "sc": ("sık iğne", "sı", "#2d9cdb"),
    "hdc": ("yarım çubuk", "yç", "#27ae60"),
    "dc": ("çubuk", "ç", "#e0598b"),
    "tr": ("çift çubuk", "çç", "#eb5757"),
    "dtr": ("üç katlı çubuk", "üç", "#8e44ad"),
    "kabartma": ("kabartma çubuk", "kab", "#16a085"),
    "kume_yelpaze": ("küme / yelpaze", "küm", "#c99a06"),
}
# İngilizce adlar (ABD kısaltmaları)
SINIFLAR_EN = {
    "ch": ("chain", "ch"), "sl_st": ("slip stitch", "sl st"), "sc": ("single crochet", "sc"), "hdc": ("half double crochet", "hdc"),
    "dc": ("double crochet", "dc"), "tr": ("treble crochet", "tr"), "dtr": ("double treble", "dtr"),
    "kabartma": ("post stitch", "FP/BP"), "kume_yelpaze": ("cluster / shell", "cl"),
}
DUZENLER = {"duz": "Düz (sıra sıra)", "yuvarlak": "Yuvarlak motif (tur tur)", "kare": "Kare motif / granny (tur tur)"}
DUZENLER_EN = {"duz": "Flat (row by row)", "yuvarlak": "Round motif (by rounds)", "kare": "Square motif / granny (by rounds)"}


def _dil():
    try:
        import dil as D
        return D.dil()
    except Exception:
        return "tr"


def siniflar():
    """Seçili dile göre {sınıf: (ad, kısaltma, renk)}."""
    if _dil() != "en":
        return SINIFLAR
    return {k: (SINIFLAR_EN[k][0], SINIFLAR_EN[k][1], v[2]) for k, v in SINIFLAR.items()}


def duzenler():
    return DUZENLER_EN if _dil() == "en" else DUZENLER
DEFAULT_TIG_WEIGHTS = "runs/detect/runs/detect/tig/sema_v1/weights/best.pt"


def bilgi(ad):
    return siniflar().get(ad, (ad, ad, "#888888"))


def tespit(model, img, conf=0.25, imgsz=1280):
    """Döner: [{x, y, w, h, ad, conf}, ...] (piksel, merkez koordinatı)."""
    r = model.predict(img, imgsz=imgsz, conf=conf, max_det=2000, verbose=False)[0]
    names = {int(k): v for k, v in r.names.items()}
    xywh = r.boxes.xywh.cpu().numpy()
    cls = r.boxes.cls.cpu().numpy().astype(int)
    cf = r.boxes.conf.cpu().numpy()
    return [dict(x=float(b[0]), y=float(b[1]), w=float(b[2]), h=float(b[3]), ad=names[c], conf=float(p))
            for b, c, p in zip(xywh, cls, cf)]


def say(tespitler):
    return Counter(t["ad"] for t in tespitler)


def ciz(img, tespitler, kalinlik=2):
    """Her sembolün çevresine sınıf renginde kutu çizer."""
    out = img.convert("RGB").copy()
    d = ImageDraw.Draw(out)
    for t in tespitler:
        renk = bilgi(t["ad"])[2]
        x0, y0, x1, y1 = t["x"] - t["w"] / 2, t["y"] - t["h"] / 2, t["x"] + t["w"] / 2, t["y"] + t["h"] / 2
        d.rectangle([x0, y0, x1, y1], outline=renk, width=kalinlik)
    return out


def _tepe_grupla(degerler, boy, ayrim):
    """1B değerlerin (dikey konum ya da merkeze uzaklık) yoğunluk tepelerini bulur, her değeri en yakın tepeye atar.
    ayrim: iki sıra/tur arasındaki en küçük uzaklık (sembol boyu cinsinden). Döner: grup no dizisi (tepeler küçükten büyüğe)."""
    v = np.asarray(degerler, float)
    bw = max(0.5, 0.12 * boy)
    bins = np.arange(v.min() - 3 * bw, v.max() + 4 * bw, bw)
    h, _ = np.histogram(v, bins)
    k = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2)
    hs = np.convolve(h, k / k.sum(), "same")
    tepeler = []
    for i in range(1, len(hs) - 1):
        if hs[i] >= hs[i - 1] and hs[i] > hs[i + 1] and hs[i] > 0.3:
            c = bins[i] + bw / 2
            if tepeler and c - tepeler[-1][0] < ayrim * boy:
                if hs[i] > tepeler[-1][1]:
                    tepeler[-1] = (c, hs[i])
            else:
                tepeler.append((c, hs[i]))
    if not tepeler:
        return np.zeros(len(v), int)
    merk = np.array([c for c, _ in tepeler])
    return np.argmin(np.abs(v[:, None] - merk[None, :]), axis=1)


def _sirali_gruplar(tespitler, duzen="duz", ayrim=0.8):
    """Her sıra/tur için tespit indekslerini örme sırasında döndürür: [[i, j, ...], ...] (1. sıra/tur ilk)."""
    if not tespitler:
        return []
    xs = np.array([t["x"] for t in tespitler])
    ys = np.array([t["y"] for t in tespitler])
    boy = float(np.median([min(t["w"], t["h"]) for t in tespitler]))
    if duzen == "duz":
        grup = _tepe_grupla(ys, boy, ayrim)
        sonuc = []
        for n, g in enumerate(sorted(set(grup), key=lambda k: -ys[grup == k].mean())):     # 1. sıra en altta
            idx = np.where(grup == g)[0]
            idx = idx[np.argsort(xs[idx])]
            if n % 2 == 0:                       # tek sıralar sağdan sola, çift sıralar soldan sağa
                idx = idx[::-1]
            sonuc.append([int(i) for i in idx])
        return sonuc
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    dx, dy = xs - cx, ys - cy
    uzak = np.hypot(dx, dy) if duzen == "yuvarlak" else np.maximum(np.abs(dx), np.abs(dy))
    grup = _tepe_grupla(uzak, boy, ayrim)
    aci = (np.degrees(np.arctan2(-dy, dx)) - 90) % 360           # tepeden başla, saat yönünün tersine
    sonuc = []
    for g in sorted(set(grup), key=lambda k: uzak[grup == k].mean()):                     # içten dışa
        idx = np.where(grup == g)[0]
        idx = idx[np.argsort(aci[idx])]
        sonuc.append([int(i) for i in idx])
    return sonuc


def sirala(tespitler, duzen="duz", ayrim=0.8):
    """Sembolleri sıralara (düz) ya da turlara (yuvarlak/kare) ayırır ve örme sırasına dizer.

    Bu bir tahmindir: sıralar/turlar sembol konumlarından (dikey konum ya da merkeze uzaklık) gruplanır.
    Döner: [[ad, ad, ...], ...]  (1. sıra/tur ilk eleman)
    """
    return [[tespitler[i]["ad"] for i in g] for g in _sirali_gruplar(tespitler, duzen, ayrim)]


def uc_boyut_verisi(tespitler, duzen="duz", ayrim=0.8, W=None, H=None):
    """3D görüntüleyici için JSON'a çevrilebilir veri: her ilmeğin konumu, boyutu, türü, sıra/tur ve sıradaki yeri."""
    gruplar = _sirali_gruplar(tespitler, duzen, ayrim)
    ilmekler = []
    for tur, g in enumerate(gruplar, 1):
        for sira, i in enumerate(g, 1):
            t = tespitler[i]
            ad, kis, renk = bilgi(t["ad"])
            ilmekler.append(dict(x=round(t["x"], 1), y=round(t["y"], 1), w=round(t["w"], 1), h=round(t["h"], 1),
                                 tip=t["ad"], ad=ad, kis=kis, renk=renk, tur=tur, no=sira))
    xs = [t["x"] for t in tespitler] or [0]
    ys = [t["y"] for t in tespitler] or [0]
    return dict(duzen=duzen, tur_sayisi=len(gruplar), ilmekler=ilmekler,
                merkez=[(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2], W=W, H=H,
                tur_adi=("row" if duzen == "duz" else "round") if _dil() == "en" else ("sıra" if duzen == "duz" else "tur"))


def _sikistir(adlar):
    parca, i = [], 0
    while i < len(adlar):
        j = i
        while j < len(adlar) and adlar[j] == adlar[i]:
            j += 1
        parca.append(f"{j - i} {bilgi(adlar[i])[1]}")
        i = j
    return ", ".join(parca)


def tarif_metni(siralar, duzen, sayim):
    en = _dil() == "en"
    if en:
        tur = "Row" if duzen == "duz" else "Rnd"
        out = ["CROCHET PATTERN (generated from the chart)", "=" * 42,
               f"Total: {sum(sayim.values())} stitches, {len(siralar)} {'rows' if duzen == 'duz' else 'rounds'}", "",
               "Abbreviations:  " + "   ".join(f"{bilgi(a)[1]} = {bilgi(a)[0]}" for a in SINIFLAR if sayim.get(a)), ""]
        out.append("Odd rows are read right to left, even rows left to right; row 1 is the bottom of the chart." if duzen == "duz" else
                   "Rounds go from the centre outwards; each round starts at the top and runs counter-clockwise.")
        out += ["Note: rows/rounds are estimated from symbol positions; check them against the chart.", ""]
        for n, s_ in enumerate(siralar, 1):
            out.append(f"{tur} {n:>2}:  {_sikistir(s_)}   [{len(s_)} sts]")
        return "\n".join(out) + "\n"
    tur = "sıra" if duzen == "duz" else "tur"
    out = ["TIĞ TARİFİ (şemadan otomatik çıkarıldı)", "=" * 39,
           f"Toplam: {sum(sayim.values())} ilmek, {len(siralar)} {tur}", "",
           "Kısaltmalar:  " + "   ".join(f"{bilgi(a)[1]} = {bilgi(a)[0]}" for a in SINIFLAR if sayim.get(a)), ""]
    if duzen == "duz":
        out.append("Tek sıralar sağdan sola, çift sıralar soldan sağa okunur; 1. sıra şemanın en altıdır.")
    else:
        out.append("Turlar içten dışa sıralanmıştır; her tur tepeden başlayıp saat yönünün tersine okunur.")
    out += ["Not: Sıra/tur ayrımı sembol konumlarından tahmin edilir; şemayla karşılaştırarak kontrol edin.", ""]
    for n, s_ in enumerate(siralar, 1):
        out.append(f"{n:>2}. {tur}:  {_sikistir(s_)}   [{len(s_)} ilmek]")
    return "\n".join(out) + "\n"


def sayim_csv(sayim):
    satirlar = ["class,name,abbreviation,count" if _dil() == "en" else "sinif,turkce,kisaltma,adet"]
    for a in SINIFLAR:
        if sayim.get(a):
            ad, kis, _ = bilgi(a)
            satirlar.append(f"{a},{ad},{kis},{sayim[a]}")
    return "\n".join(satirlar) + "\n"
