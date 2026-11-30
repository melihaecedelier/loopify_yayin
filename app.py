"""Örgü Tarifi - ön yüz.   Çalıştırma:  streamlit run app.py
Gereken: pip install streamlit   (tarif.py ve last.pt aynı projede olmalı)
İki sekme: 1) Fotoğraftan tarif   2) Desen çizimi
"""
import io
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

import tarif as T
import geri_bildirim as GB
import dil as D
from dil import t
import loopify_ui as UI
import tig_sema as TS

_FAV = Path(__file__).parent / "assets" / "favicon.png"
st.set_page_config(page_title="Loopify", page_icon=Image.open(_FAV) if _FAV.exists() else "🧶", layout="wide")
D.baslat()                      # dil ve tema tercihlerini oku (adres çubuğu / oturum)

STIL = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Nunito', sans-serif; }
.stApp { background: linear-gradient(160deg, #fffaf8 0%, #fdeeed 55%, #fbe3e2 100%); }
.block-container { padding-top: 2rem; max-width: 1150px; }
.hero { background: linear-gradient(120deg, #f4aeb4 0%, #e58a97 55%, #cf6b7d 100%);
        border-radius: 28px; padding: 28px 34px; color: #fff; margin-bottom: 22px;
        box-shadow: 0 12px 30px rgba(217,112,127, .25); }
.hero h1 { margin: 0; font-size: 2.1rem; font-weight: 800; color: #fff; }
.hero p { margin: 6px 0 0; opacity: .92; font-size: 1.02rem; }
.stTabs [data-baseweb="tab-list"] { gap: 10px; background: transparent; border-bottom: none; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stButton > button, .stDownloadButton > button { border-radius: 999px; border: none; padding: .5rem 1.3rem;
        background: #fff; color: #b4506a; font-weight: 700; box-shadow: 0 3px 10px rgba(217,112,127,.18);
        transition: all .15s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { background: #d9707f; color: #fff; transform: translateY(-1px); }
[data-testid="stFileUploader"] section { border: 2px dashed #efa5ad; border-radius: 22px; background: rgba(255,255,255,.7); }
[data-testid="stMetric"] { background: #fff; border-radius: 20px; padding: 14px 18px;
        box-shadow: 0 4px 14px rgba(217,112,127,.14); }
[data-testid="stMetricValue"] { color: #b4506a; font-weight: 800; }
[data-testid="stSidebar"] { background: #fdeeed; }
[data-testid="stImage"] img, [data-testid="stDataFrame"], textarea { border-radius: 18px; }
textarea { background: #fff !important; }
[data-testid="stAlert"] { border-radius: 18px; }

[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.st-key-geribildirim { margin-top: 14px; }
.st-key-ayarlar, .st-key-geribildirim { background: rgba(255,255,255,.78); border: none !important; border-radius: 26px;
        padding: 6px 12px 4px; box-shadow: 0 10px 28px rgba(217,112,127,.16); margin-bottom: 14px; }
.ayar-baslik { font-weight: 800; font-size: 1.05rem; color: #7d3b4d; margin-bottom: 2px; }
.st-key-ayarlar [data-testid="stWidgetLabel"] p, .st-key-ayarlar label p { font-weight: 700; color: #7d3b4d; }
.st-key-ayarlar [data-baseweb="slider"] div[role="slider"] { background: #d9707f; box-shadow: 0 0 0 5px rgba(217,112,127,.25); }
.st-key-ayarlar [data-testid="stSliderThumbValue"] { color: #b4506a; font-weight: 800; }
.st-key-ayarlar [data-baseweb="checkbox"] > div:first-child { background-color: #f8d2d4; }
.st-key-ayarlar input[type="checkbox"]:checked + div, .st-key-ayarlar [data-baseweb="checkbox"] input:checked ~ div:first-of-type { background-color: #d9707f !important; }
.st-key-ayarlar [data-testid="stExpander"] { border: none; background: #fff1ef; border-radius: 16px; }
.st-key-ayarlar [data-testid="stExpander"] summary { font-weight: 700; color: #b4506a; }
.st-key-ayarlar input[type="text"] { border-radius: 12px; }

.hero-buyuk { text-align: center; padding: 56px 30px 48px; border-radius: 36px; color: #fff; margin-bottom: 34px;
        background: radial-gradient(circle at 20% 15%, rgba(255,255,255,.28), transparent 45%),
                    linear-gradient(125deg, #f6b9bd 0%, #e58a97 50%, #c9667a 100%);
        box-shadow: 0 18px 44px rgba(201,102,122,.32); }
.hero-buyuk h1 { margin: 0; font-size: 3.6rem; font-weight: 800; letter-spacing: -.5px; color: #fff; }
.hero-buyuk p { margin: 12px auto 0; max-width: 640px; font-size: 1.2rem; opacity: .95; }
.st-key-kart_sis, .st-key-kart_tig { background: rgba(255,255,255,.85); border: none !important; border-radius: 32px;
        padding: 26px 22px 18px; text-align: center; box-shadow: 0 14px 34px rgba(217,112,127,.2);
        transition: transform .18s ease, box-shadow .18s ease; }
.st-key-kart_sis:hover, .st-key-kart_tig:hover { transform: translateY(-5px); box-shadow: 0 20px 44px rgba(217,112,127,.3); }
.kart-ikon { font-size: 4.2rem; line-height: 1.1; margin-bottom: 4px; }
.kart-baslik { font-size: 1.7rem; font-weight: 800; color: #7d3b4d; margin: 4px 0 2px; }
.kart-alt { font-size: .95rem; font-weight: 700; color: #d9707f; letter-spacing: 1.5px; text-transform: uppercase; }
.kart-metin { color: #8a5a66; margin: 10px 0 14px; min-height: 48px; }
.st-key-kart_sis .stButton > button, .st-key-kart_tig .stButton > button { width: 100%; background: #d9707f; color: #fff;
        font-size: 1.1rem; padding: .75rem 1.2rem; }
.st-key-kart_sis .stButton > button:hover, .st-key-kart_tig .stButton > button:hover { background: #b4506a; }
.yakinda { text-align: center; background: rgba(255,255,255,.85); border-radius: 30px; padding: 46px 28px;
        box-shadow: 0 12px 30px rgba(217,112,127,.18); }
.yakinda h2 { font-size: 2rem; margin: 6px 0; }
h2, h3 { color: #7d3b4d; font-weight: 800; }
header[data-testid="stHeader"] { background: transparent; }
</style>
"""
st.markdown(STIL, unsafe_allow_html=True)
UI.stil_yukle()


def logo_html(boy=120):
    import base64
    p = Path(__file__).parent / "logo.png"
    if not p.exists():
        return "🧶"
    b = base64.b64encode(p.read_bytes()).decode()
    return (f'<img src="data:image/png;base64,{b}" style="height:{boy}px;background:#fff;'
            f'border-radius:50%;padding:12px;box-shadow:0 8px 22px rgba(0,0,0,.12)">')


KNIT, PURL = 0, 1          # çizim sekmesindeki sınıf numaraları (tarif.py'ye knit_id=0 olarak verilir)
UNKNOWN = T.UNKNOWN


@st.cache_resource
def model_yukle(yol):
    from ultralytics import YOLO
    m = YOLO(yol)
    names = {int(k): v for k, v in m.names.items()}
    knit_id = next(k for k, v in names.items() if v.lower() == "knit")
    purl_id = next(k for k in names if k != knit_id)
    return m, knit_id, purl_id


def png_bytes(grid, est=None):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.png"
        T.draw_chart(grid, KNIT, p, est=est, dil=D.dil())
        return p.read_bytes()


def to_internal(grid, knit_id):
    """Model sınıf numaralarını (knit_id) 0=düz, 1=ters, -1=belirsiz biçimine çevirir."""
    out = np.where(grid == UNKNOWN, UNKNOWN, np.where(grid == knit_id, KNIT, PURL))
    return out.astype(int)


def izgara_metni(grid, est=None):
    rows = []
    for r in range(grid.shape[0]):
        rows.append(" ".join(
            "?" if v == UNKNOWN else (("k" if v == KNIT else "p") if est is not None and est[r, c] else ("K" if v == KNIT else "P"))
            for c, v in enumerate(grid[r])))
    return "\n".join(rows) + "\n"


# =============================== SEKME 1 ===============================
def foto_ac(f, donus=0):
    """Yüklenen dosyayı açar: telefonun EXIF yönünü uygular, sonra saat yönünde `donus` derece (0/90/180/270) çevirir."""
    import io
    from PIL import ImageOps
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(f.getvalue()))).convert("RGB")
    return img.rotate(-donus, expand=True) if donus else img


_KIRPMA = None


def kirpma_alani(img, anahtar):
    """Fotoğraf üzerinde 4 köşeyi sürükleme aracı (özel bileşen). Döner: 4 köşe (0-1 arası, sol-üst, sağ-üst, sağ-alt, sol-alt) ya da None."""
    global _KIRPMA
    import base64
    import io
    import streamlit.components.v1 as components
    if _KIRPMA is None:
        _KIRPMA = components.declare_component("kirpma", path=str(Path(__file__).parent / "kirpma_bilesen"))
    onizleme = img.copy()
    onizleme.thumbnail((1100, 1100))
    b = io.BytesIO()
    onizleme.save(b, "JPEG", quality=88)
    url = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    sonuc = _KIRPMA(img=url, anahtar=anahtar, dil=D.dil(), key=anahtar, default=None)
    if isinstance(sonuc, dict) and "c" in sonuc:
        return sonuc["c"], sonuc.get("tf") or {}
    return None, {}


def donustur(img, tf):
    """Kırpma aracındaki dönüşümün birebir aynısı: önce aynala, sonra 90° çevir, sonra ince açı (saat yönünde, derece)."""
    from PIL import ImageOps
    if tf.get("fx"):
        img = ImageOps.mirror(img)
    if tf.get("fy"):
        img = ImageOps.flip(img)
    k = int(tf.get("rot", 0)) % 4
    if k:
        img = img.rotate(-90 * k, expand=True)
    ang = float(tf.get("ang", 0))
    if abs(ang) >= 0.05:
        img = img.rotate(-ang, expand=True, resample=Image.BICUBIC, fillcolor=(128, 128, 128))
    return img


def perspektif_duzelt(img, c):
    """Seçilen 4 köşeyi dikdörtgene açar (CamScanner gibi perspektif düzeltme)."""
    import cv2
    W, H = img.size
    p = np.array(c, dtype=np.float32) * np.array([W, H], dtype=np.float32)
    w = int(round(max(np.linalg.norm(p[0] - p[1]), np.linalg.norm(p[3] - p[2]))))
    h = int(round(max(np.linalg.norm(p[0] - p[3]), np.linalg.norm(p[1] - p[2]))))
    if w < 40 or h < 40 or cv2.contourArea(p) < 0.01 * W * H:
        raise ValueError(t("Seçilen alan çok küçük veya köşeler çaprazlanmış."))
    dst = np.array([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(p, dst)
    out = cv2.warpPerspective(np.array(img), M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(out)


_DET_ONBELLEK = {}


def tespit_ve_izgara(f, agirlik, conf, imgsz, doldur, n_sira=None, n_sutun=None, birlestir=0.45, olcek_x=1.0, olcek_y=1.0, aci=None):
    """Ağır kısım (model + ızgara); yalnızca dosya veya ayar değişince çalışır, düzeltmelerde yeniden çalışmaz."""
    img = f if isinstance(f, Image.Image) else foto_ac(f)
    with tempfile.TemporaryDirectory() as d:
        foto = Path(d) / "foto.jpg"
        img.save(foto)
        model, knit_id, purl_id = model_yukle(agirlik)
        import hashlib
        ok = (hashlib.md5(img.tobytes()).hexdigest(), agirlik, imgsz, conf)      # aralık düğmelerinde modeli yeniden çalıştırma
        if ok not in _DET_ONBELLEK:
            r = model.predict(str(foto), imgsz=imgsz, conf=conf, max_det=1000, verbose=False)[0]
            _DET_ONBELLEK.clear()
            _DET_ONBELLEK[ok] = (r.boxes.xywh.cpu().numpy(), r.boxes.cls.cpu().numpy().astype(int), r.boxes.conf.cpu().numpy())
        xywh, cls, cf = _DET_ONBELLEK[ok]
        if len(xywh) < 20:
            return dict(hata="Çok az ilmek bulundu. Algılama hassasiyetini düşürün veya fotoğrafı yakınlaştırın.")
        res = T.build_grid(xywh[:, :2], xywh[:, 2:], cls, cf, n_sira, n_sutun, birlestir, olcek_x, olcek_y)
        if aci is not None:                                   # açı elle verildi: aralığı otomatik çözümden al, sadece döndür
            res = T.build_grid(xywh[:, :2], xywh[:, 2:], cls, cf, n_sira, n_sutun, birlestir, olcek_x, olcek_y, aci,
                               aralik=(res["w"], res["h"]))
        grid, keep = res["grid"], res["kept"]
        est, bilgi = None, None
        if doldur:
            grid, est, bilgi = T.complete_symmetry(grid)
        ov = Path(d) / "ov.png"
        T.draw_overlay(foto, xywh[keep, :2], cls[keep], xywh[keep, 2:], knit_id, ov)
        ov_img = Image.open(ov).copy()
    g = to_internal(grid, knit_id)
    return dict(img=img, res=res, xywh_kept=xywh[keep], g=g, est=est, bilgi=bilgi, ov=ov_img,
                knit_id=knit_id, purl_id=purl_id, agirlik=agirlik, imgsz=imgsz, conf=conf)


_DUZELTME = None


def est_m_bool(est, g):
    return np.zeros(g.shape, bool) if est is None else est.astype(bool)


def duzeltme_alani(g, est, anahtar):
    """Şemayı doğrudan şema üzerinde boyayarak düzeltme alanı (özel bileşen). Döner: düzeltilmiş ızgara."""
    global _DUZELTME
    import streamlit.components.v1 as components
    if _DUZELTME is None:
        _DUZELTME = components.declare_component("duzeltme", path=str(Path(__file__).parent / "duzeltme_bilesen"))
    R, C = g.shape
    gosterim = g.astype(int).tolist()                             # satır 0 = fotoğrafın en üstü = son sıra
    est_m = (np.zeros(g.shape, bool) if est is None else est).astype(int).tolist()
    sonuc = _DUZELTME(grid=gosterim, est=est_m, anahtar=anahtar, dil=D.dil(), key=anahtar, default=None)
    if not isinstance(sonuc, dict):
        return g.copy(), g.copy(), est_m_bool(est, g), [0, 0, 0, 0]
    return (np.array(sonuc["grid"], dtype=int), np.array(sonuc["orig"], dtype=int),
            np.array(sonuc["est"], dtype=bool), [int(v) for v in sonuc["off"]])


def _kolonlar(spec, **kw):
    """st.columns; eski Streamlit sürümlerinde vertical_alignment yoksa onsuz çalışır."""
    try:
        return st.columns(spec, **kw)
    except TypeError:
        kw.pop("vertical_alignment", None)
        return st.columns(spec, **kw)


def sekme_foto():
    adim_yeri = st.empty()                                         # 1-2-3 adım çubuğu (aşağıda doldurulur)

    # ---- B. analiz ayarları ----
    with st.container(border=True, key="ayarlar"):
        st.markdown(UI.kart_basligi("⚙️", t("Analiz ayarları"), t("Varsayılan değerler çoğu fotoğraf için uygundur.")), unsafe_allow_html=True)
        k1, k2, k3 = st.columns([1.4, 1, 1])
        with k1:
            conf = st.slider(t("Algılama hassasiyeti"), 0.05, 0.9, 0.10, 0.05,
                             help=t("Düşük değer daha fazla ilmek bulur ama hata artabilir. Yüksek değer sadece emin olduklarını gösterir."))
        with k2:
            doldur = st.toggle(t("Deseni simetriden tamamla"), help=t("Desen sağ-sol veya üst-alt simetrikse okunamayan hücreleri aynadaki karşılığından doldurur (mavi gösterilir). Simetri yoksa hiçbir şey doldurmaz."))
        with k3:
            dairesel = st.toggle(t("Dairesel örgü"), help=t("Tüm sıralar sağdan sola yazılır."))
        with st.expander(t("Gelişmiş ayarlar")):
            birlestir = st.slider(t("Yakın noktaları birleştirme"), 0.0, 0.8, 0.45, 0.05,
                                  help=t("Birbirine ilmek boyutunun bu oranından daha yakın noktalar tek ilmek sayılır. Aynı ilmeğe birden fazla nokta düşüyorsa (sütun sayısı fazla çıkıyorsa) artır; 0 = kapalı."))
            agirlik = st.text_input(t("Model dosyası (last.pt)"), T.DEFAULT_WEIGHTS)
            imgsz = st.select_slider(t("Model giriş boyutu"), options=[640, 1024, 1280, 1536, 2048], value=1024,
                                     help=t("İlmekler küçükse (ince iplik, uzak çekim) büyük değer dene; sütunlar atlanıyorsa işe yarar."))

    # ---- C. yükleme alanı ----
    yk = st.session_state.get("yukleyici", 0)
    with st.container(border=True, key="yukleme"):
        st.markdown(UI.yukleme_basligi(), unsafe_allow_html=True)
        f = st.file_uploader(t("Örgü fotoğrafı"), type=["jpg", "jpeg", "png"], key=f"yukle_{yk}", label_visibility="collapsed")
        if not f:
            st.markdown(UI.ipuclari(), unsafe_allow_html=True)
    if not f:
        adim_yeri.markdown(UI.adimlar(1), unsafe_allow_html=True)
        return

    # ---- hazırlık: yönü ayarla, köşelerden kırp, onayla ----
    dosya_id = (f.name, f.size)
    if st.session_state.get("dosya_id") != dosya_id:
        st.session_state.update(dosya_id=dosya_id, yon_onay=False, hazir=None, kirp_c=None)
        st.session_state.pop("foto_anahtar", None)
    if not st.session_state["yon_onay"]:
        adim_yeri.markdown(UI.adimlar(2), unsafe_allow_html=True)
        with st.container(border=True, key="yon_karti"):
            st.markdown(UI.kart_basligi("✂️", t("Fotoğrafı hazırla"),
                                        t("Örgü dik ve ilk sıra altta olmalı: cetvelle eğimi düzelt, butonlarla çevir/aynala, köşeleri örgünün kenarlarına çek.")),
                        unsafe_allow_html=True)
            temel = foto_ac(f)
            kose, tf = kirpma_alani(temel, f"kirp_{f.name}_{f.size}")
            ok1, ok2 = st.columns(2)
            if ok1.button(t("✓ Kırp ve işle"), type="primary", use_container_width=True):
                try:
                    donmus = donustur(temel, tf)
                    st.session_state["hazir"] = perspektif_duzelt(donmus, kose) if kose else donmus
                    st.session_state["kirp_c"] = (None if kose is None else tuple(map(tuple, kose)), tuple(sorted(tf.items())))
                    st.session_state["yon_onay"] = True
                    st.rerun()
                except Exception as e:
                    st.error(t("Kırpılamadı: {e}", e=e))
            if ok2.button(t("Kırpmadan devam et"), use_container_width=True):
                st.session_state["hazir"] = donustur(temel, tf)
                st.session_state["kirp_c"] = (None, tuple(sorted(tf.items())))
                st.session_state["yon_onay"] = True
                st.rerun()
        return
    adim_yeri.markdown(UI.adimlar(3), unsafe_allow_html=True)

    # ---- yüklenen dosya satırı: önizleme + değiştir / kırpmayı ayarla ----
    with st.container(key="dosya_satiri"):
        c0, c1, c2, c3 = _kolonlar([0.55, 3, 1.4, 1.4], vertical_alignment="center")
        c0.image(st.session_state["hazir"], width=64)
        c1.markdown(UI.dosya_bilgisi(f.name, max(1, f.size // 1024)), unsafe_allow_html=True)
        if c2.button(t("✂️ Kırpmayı ayarla"), use_container_width=True):
            st.session_state.update(yon_onay=False)
            st.rerun()
        if c3.button(t("🔄 Fotoğrafı değiştir"), use_container_width=True):
            st.session_state["yukleyici"] = yk + 1                    # yükleme alanını boşaltır
            for k in ("dosya_id", "foto_anahtar", "foto", "hazir", "kirp_c", "kayit_mesaji"):
                st.session_state.pop(k, None)
            st.session_state["yon_onay"] = False
            st.rerun()

    anahtar = (f.name, f.size, conf, imgsz, agirlik, doldur, birlestir, st.session_state.get("kirp_c"))
    if st.session_state.get("foto_anahtar") != anahtar:
        try:
            with st.spinner(t("İlmekler tespit ediliyor ve şema oluşturuluyor...")):
                st.session_state["foto"] = tespit_ve_izgara(st.session_state["hazir"], agirlik, conf, imgsz, doldur, None, None, birlestir)
        except Exception as e:
            st.error(t("İşlem başarısız: {e}", e=e))
            return
        st.session_state["foto_anahtar"] = anahtar
        st.session_state["duz_ver"] = st.session_state.get("duz_ver", 0) + 1
        st.session_state.pop("kayit_mesaji", None)
    S = st.session_state["foto"]
    if "hata" in S:
        st.warning(t(S["hata"]))
        return
    img, res, g0, est0 = S["img"], S["res"], S["g"], S["est"]
    if S["bilgi"]:
        st.success(t("Desen simetrik algılandı ({b}); {n} belirsiz hücre tamamlandı.", b=S["bilgi"], n=int(est0.sum())))
    elif doldur:
        st.info(t("Desende güvenilir bir simetri bulunamadı, belirsiz hücreler olduğu gibi bırakıldı."))

    ip = T.image_period_x(img)
    R0, C0 = g0.shape
    if ip and 1.7 < res["w"] / ip < 2.4:
        st.warning(t("Sütunlar atlanmış olabilir: fotoğrafta ilmek aralığı yaklaşık {ip} px, tespitlerde ise {w} px. Fotoğrafa göre yaklaşık {bek} sütun beklenirken {c} bulundu. Analiz ayarları > Gelişmiş ayarlar bölümünden model giriş boyutunu 1536'ya çıkarıp tekrar dene.",
                     ip=f"{ip:.0f}", w=f"{res['w']:.0f}", bek=f"{img.size[0] / ip:.0f}", c=C0))
    if (g0 != UNKNOWN).mean() < 0.6:
        st.warning(t("Hücrelerin yarısından fazlası okunamadı; şemanın bu bölgeleri güvenilmez. Daha net, dik ve yakın bir fotoğraf deneyin."))

    # ---- D. sonuç kartları (düzeltmeden sonra doldurulur) ----
    ust = st.container()

    # ---- E. fotoğraf analizi ve şema yan yana ----
    a, b = st.columns(2, gap="medium")
    with b.container(border=True, key="sema_karti"):
        st.markdown(UI.kart_basligi("🧶", t("Desen şeması"), t("Yanlış hücreye tıkla ya da sürükle. Geri al, başa dön ve yakınlaştırma şemanın üstünde.")),
                    unsafe_allow_html=True)
        g, g0a, est0a, off = duzeltme_alani(g0, est0, f"duzelt_{st.session_state['duz_ver']}")
        st.markdown(UI.sema_lejant(), unsafe_allow_html=True)
    degisen = int((g != g0a).sum())
    est = None if est0 is None else (est0a & (g == g0a))
    with a.container(border=True, key="foto_karti"):
        st.markdown(UI.kart_basligi("📷", t("Fotoğraf analizi"), t("Modelin bulduğu ilmekler fotoğrafın üzerinde işaretlendi.")), unsafe_allow_html=True)
        gorunum = st.radio(t("Görünüm"), ["tespit", "orijinal"], format_func=lambda x: t("Tespitler") if x == "tespit" else t("Orijinal"),
                           horizontal=True, label_visibility="collapsed", key="foto_gorunum")
        st.image(S["ov"] if gorunum == "tespit" else img, use_container_width=True)
        st.markdown(UI.foto_lejant() + '<div class="st-not">' + t("Sıra/sütun sayısı otomatik tahmin edilir; kenarda yarım görünen sıralarda ±1 hata olabilir. Ters ilmekler kaçırılabilir; '?' hücreleri okunamayan yerlerdir. Satır/sütun sayısı hatalıysa şemanın kenarlarındaki + ve − düğmeleriyle düzelt.")
                    + "</div>", unsafe_allow_html=True)
    with ust:
        st.markdown(UI.istatistikler(g.shape[0], int(g.size), (f"{round(100 * float((g != UNKNOWN).mean()))}%" if D.dil() == "en" else f"%{round(100 * float((g != UNKNOWN).mean()))}"), int((g == UNKNOWN).sum())),
                    unsafe_allow_html=True)

    # ---- F. tarif ----
    png = png_bytes(g, est)
    txt = T.tarif_metni(g, KNIT, dairesel, dil=D.dil())
    with st.container(border=True, key="tarif_karti"):
        st.markdown(UI.kart_basligi("📜", t("Senin örgü tarifin"),
                                    t("Düzelttiğin şemadan oluşturuldu. Sıra 1 en alttaki sıradır; metni aşağıdan düzenleyebilirsin. Düzeltilen hücre: {n}", n=degisen)),
                    unsafe_allow_html=True)
        st.markdown(UI.tarif_cipleri(Path(f.name).stem, t("Dairesel örgü") if dairesel else t("Düz örgü (gidiş-dönüş)"), g.shape[0], g.shape[1]),
                    unsafe_allow_html=True)
        import hashlib
        tarif_yeri = st.empty()                                    # okunaklı görünüm (düzenlenen metinden çizilir)
        with st.expander(t("✏️ Tarif metnini düzenle / kopyala")):
            tarif_son = st.text_area(t("Tarif"), txt, height=300, label_visibility="collapsed",
                                     key="tarif_" + hashlib.md5(txt.encode("utf-8")).hexdigest()[:12])
        tarif_yeri.markdown(UI.tarif_html(tarif_son), unsafe_allow_html=True)

    # ---- G. dışa aktar ----
    with st.container(border=True, key="disa_aktar"):
        st.markdown(UI.kart_basligi("⬇️", t("Dışa aktar"), t("Şemanı, desen ızgarasını ve tarifini bilgisayarına indir.")), unsafe_allow_html=True)
        e1, e2, e3 = st.columns(3)
        with e1.container(key="exp_png"):
            st.markdown(UI.aktar_kutusu("🖼️", t("Şema"), t("Simgeli şema görseli (PNG)")), unsafe_allow_html=True)
            st.download_button(t("Şemayı indir (PNG)"), png, "sema.png", "image/png", key="ind_png")
        with e2.container(key="exp_izgara"):
            st.markdown(UI.aktar_kutusu("🔢", t("Desen"), t("K/P ızgarası, düz metin (TXT)")), unsafe_allow_html=True)
            st.download_button(t("Deseni indir (TXT)"), izgara_metni(g, est), "izgara.txt", key="ind_izgara")
        with e3.container(key="exp_tarif"):
            st.markdown(UI.aktar_kutusu("📝", t("Tarif"), t("Satır satır örme talimatı (TXT)")), unsafe_allow_html=True)
            st.download_button(t("Tarifi indir (TXT)"), tarif_son, "tarif.txt", key="ind_tarif")
        if st.button(t("🎨 Bu şemayı Desen çizimi sekmesinde düzenle")):
            st.session_state["aktar"] = (g == PURL).astype(int).tolist()
            st.success(t("Aktarıldı: 'Desen çizimi' sekmesine geçin."))

    # ---- H. geri bildirim ----
    with st.container(border=True, key="geribildirim"):
        st.markdown(UI.kart_basligi("🌱", t("Loopify yapay zekâsını geliştirmemize yardım et"),
                                    t("Şemayı kontrol ettiysen kaydet: fotoğraf ve düzeltilmiş etiketler modeli yeniden eğitmek için saklanır.")),
                    unsafe_allow_html=True)
        onay = st.checkbox(t("Şemanın doğru olduğunu kontrol ettim"), key=f"onay_{st.session_state['duz_ver']}")
        if st.button(t("Düzeltmeyi gönder"), disabled=not onay):
            labels, sentetik = GB.etiket_uret(res, S["xywh_kept"], g, S["knit_id"], S["purl_id"], off)
            kid = GB.kaydet(img, labels, dict(model=S["agirlik"], imgsz=S["imgsz"], conf=S["conf"], hucre=int(g.size),
                                              duzeltilen=degisen, duzeltme_orani=degisen / g.size,
                                              uretilen_kutu=sentetik, sutun=int(g.shape[1]), sira=int(g.shape[0]),
                                              kaynak_dosya=f.name))
            st.session_state["kayit_mesaji"] = (kid, len(labels), degisen, sentetik)
        km = st.session_state.get("kayit_mesaji")
        if km:
            st.success(t("Kaydedildi: geri_bildirim/images/{kid}.jpg ({e} etiket, {d} hücre düzeltildi, {s} kutu üretildi)",
                         kid=km[0], e=km[1], d=km[2], s=km[3]))


# =============================== SEKME 2 ===============================
def sekme_cizim():
    import json
    import streamlit.components.v1 as components
    if D.dil() == "en":
        st.caption(t("Bu bölümün içeriği şimdilik yalnızca Türkçe."))
    html = (Path(__file__).parent / "desen_editor.html").read_text(encoding="utf-8")
    init = st.session_state.get("aktar")
    components.html(html.replace("__INIT__", json.dumps(init)), height=1080, scrolling=True)


def git(sayfa):
    st.query_params["sayfa"] = sayfa
    st.rerun()


def ana_sayfa():
    UI.ana_sayfa()


def teknik_rehberi(mod, yukseklik=1120):
    import json
    import streamlit.components.v1 as components
    html = (Path(__file__).parent / "teknik_rehberi.html").read_text(encoding="utf-8")
    components.html(html.replace("__AYAR__", json.dumps({"dil": D.dil(), "tema": D.tema(), "mod": mod})), height=yukseklik, scrolling=True)


def renkli_sema(tur):
    import json
    import streamlit.components.v1 as components
    html = (Path(__file__).parent / "renkli_sema.html").read_text(encoding="utf-8")
    components.html(html.replace("__AYAR__", json.dumps({"dil": D.dil(), "tema": D.tema(), "tur": tur})), height=900, scrolling=True)


def sis_sayfasi():
    UI.nav("sis")
    t_rehber, t_foto, t_cizim, t_renkli = st.tabs([t("📖  Nasıl örülür?"), t("📷  Fotoğraftan tarif"), t("✏️  Desen çiz"), t("🎨  Renkli şema")])
    with t_rehber:
        UI.sekme_basligi("sis_rehber")
        teknik_rehberi("sis")
    with t_foto:
        UI.sekme_basligi("sis_foto")
        sekme_foto()
    with t_cizim:
        UI.sekme_basligi("sis_cizim")
        sekme_cizim()
    with t_renkli:
        UI.sekme_basligi("sis_renkli")
        renkli_sema("orgu")


@st.cache_resource
def tig_model_yukle(yol):
    from ultralytics import YOLO
    return YOLO(yol)


def sekme_tig_sema():
    """Tığ şemasından (sembol diyagramı) ilmek sayımı ve tahmini sıra/tur tarifi çıkarır."""
    with st.container(border=True, key="tig_ayar"):
        st.markdown(UI.kart_basligi("⚙️", t("Okuma ayarları"), t("Şemanın türünü seç; sıralar ya da turlar buna göre ayrılır.")), unsafe_allow_html=True)
        k1, k2, k3 = st.columns([1.3, 1, 1])
        duzen = k1.selectbox(t("Şema türü"), list(TS.DUZENLER), format_func=TS.duzenler().get, index=2, key="tig_duzen")
        tconf = k2.slider(t("Algılama hassasiyeti"), 0.05, 0.9, 0.25, 0.05, key="tig_conf",
                          help=t("Düşük değer daha çok sembol bulur ama yanlış bulma artar."))
        ayrim = k3.slider(t("Sıra/tur ayırma"), 0.4, 1.6, 0.8, 0.1, key="tig_ayrim",
                          help=t("İki sıra/tur arasındaki en küçük uzaklık (sembol boyu cinsinden). Turlar birleşiyorsa düşür, bölünüyorsa artır."))
        with st.expander(t("Gelişmiş ayarlar")):
            tyol = st.text_input(t("Model dosyası"), TS.DEFAULT_TIG_WEIGHTS, key="tig_yol")
            timgsz = st.select_slider(t("Model giriş boyutu"), options=[960, 1280, 1536, 2048], value=1280, key="tig_imgsz")
    with st.container(border=True, key="tig_yukle"):
        st.markdown(UI.kart_basligi("☁️", t("Tığ şemasını yükle"), t("Sembollü bir tığ şeması (diyagram) görseli seç. Örgü fotoğrafı değil, çizilmiş şema olmalı."))
                    + '<div class="st-bicim"><span>JPG</span><span>JPEG</span><span>PNG</span></div>', unsafe_allow_html=True)
        tf = st.file_uploader(t("Tığ şeması"), type=["jpg", "jpeg", "png"], key="tig_dosya", label_visibility="collapsed")
    if not Path(tyol).exists():
        st.markdown(UI.tig_model_yok_html(tyol), unsafe_allow_html=True)
        return
    if not tf:
        return
    import io
    from PIL import ImageOps
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(tf.getvalue()))).convert("RGB")
    anahtar = (tf.name, tf.size, tconf, timgsz, tyol)
    if st.session_state.get("tig_anahtar") != anahtar:
        try:
            with st.spinner(t("Semboller okunuyor...")):
                st.session_state["tig_tespit"] = TS.tespit(tig_model_yukle(tyol), img, tconf, timgsz)
        except Exception as e:
            st.error(t("Şema okunamadı: {e}", e=e))
            return
        st.session_state["tig_anahtar"] = anahtar
    tes = st.session_state["tig_tespit"]
    if len(tes) < 3:
        st.warning(t("Şemada neredeyse hiç sembol bulunamadı. Algılama hassasiyetini düşür ya da daha net bir şema dene."))
        return
    sayim = TS.say(tes)
    siralar = TS.sirala(tes, duzen, ayrim)
    tur_ad = t("sıra") if duzen == "duz" else t("tur")
    st.markdown(UI.istatistikler(len(siralar), len(tes), len(sayim), int(sum(1 for q in tes if q["conf"] < 0.4)),
                                 etiketler=[t("Toplam {tur}", tur=tur_ad), t("Toplam ilmek"), t("İlmek türü"), t("Emin olunamayan")]),
                unsafe_allow_html=True)
    ciz = TS.ciz(img, tes, kalinlik=max(2, img.size[0] // 500))
    a, b = st.columns([1.25, 1], gap="medium")
    with a.container(border=True, key="tig_gorsel"):
        st.markdown(UI.kart_basligi("🔍", t("Okunan semboller"), t("Her sembol türü kendi renginde çerçevelendi.")), unsafe_allow_html=True)
        gor = st.radio(t("Görünüm"), ["okunan", "orijinal"], format_func=lambda x: t("Okunan semboller") if x == "okunan" else t("Orijinal"),
                       horizontal=True, label_visibility="collapsed", key="tig_gor")
        st.image(ciz if gor == "okunan" else img, use_container_width=True)
    with b.container(border=True, key="tig_sayim"):
        st.markdown(UI.kart_basligi("🧮", t("İlmek sayımı"), t("Şemada bulunan ilmeklerin türlerine göre dağılımı.")), unsafe_allow_html=True)
        st.markdown(UI.tig_sayim_html(sayim, TS.siniflar()), unsafe_allow_html=True)
    with st.container(border=True, key="tig_3dk"):
        st.markdown(UI.kart_basligi("🧶", t("3D örgü önizleme"),
                                    t("Şemadan okunan ilmekler iplikten örülmüş gibi gösterilir. Sürükleyerek döndür, tekerlekle yakınlaş, bir ilmeğe tıklayınca türünü ve turunu gör, çift tıklayınca yakından bak.")),
                    unsafe_allow_html=True)
        import json
        import streamlit.components.v1 as components
        veri3d = TS.uc_boyut_verisi(tes, duzen, ayrim, img.size[0], img.size[1])
        veri3d.update(dil=D.dil(), tema=D.tema())
        sablon = (Path(__file__).parent / "tig_3d.html").read_text(encoding="utf-8")
        components.html(sablon.replace("__VERI__", json.dumps(veri3d, ensure_ascii=False)), height=700)
    txt = TS.tarif_metni(siralar, duzen, sayim)
    with st.container(border=True, key="tig_tarif"):
        st.markdown(UI.kart_basligi("📜", t("Şemadan çıkan tarif"),
                                    t("Sıralar/turlar sembollerin konumundan tahmin edildi; şemayla karşılaştırıp gerekirse metni düzenle.")),
                    unsafe_allow_html=True)
        import hashlib
        with st.expander(t("✏️ Tarif metnini düzenle / kopyala"), expanded=True):
            tarif_son = st.text_area(t("Tığ tarifi"), txt, height=320, label_visibility="collapsed",
                                     key="tigtarif_" + hashlib.md5(txt.encode("utf-8")).hexdigest()[:12])
    with st.container(border=True, key="tig_aktar"):
        st.markdown(UI.kart_basligi("⬇️", t("Dışa aktar"), t("İşaretli şemayı, tarifi ve ilmek sayımını indir.")), unsafe_allow_html=True)
        e1, e2, e3 = st.columns(3)
        b_png = io.BytesIO()
        ciz.save(b_png, "PNG")
        with e1.container(key="texp_png"):
            st.markdown(UI.aktar_kutusu("🖼️", t("İşaretli şema"), t("Renkli çerçeveli görsel (PNG)")), unsafe_allow_html=True)
            st.download_button(t("Görseli indir (PNG)"), b_png.getvalue(), "tig_sema_okunan.png", "image/png", key="tind_png")
        with e2.container(key="texp_tarif"):
            st.markdown(UI.aktar_kutusu("📝", t("Tarif"), t("Sıra/tur talimatı (TXT)")), unsafe_allow_html=True)
            st.download_button(t("Tarifi indir (TXT)"), tarif_son, "tig_tarif.txt", key="tind_tarif")
        with e3.container(key="texp_csv"):
            st.markdown(UI.aktar_kutusu("🧮", t("İlmek sayımı"), t("Türlere göre adetler (CSV)")), unsafe_allow_html=True)
            st.download_button(t("Sayımı indir (CSV)"), TS.sayim_csv(sayim), "tig_sayim.csv", "text/csv", key="tind_csv")


def sekme_tig_3d():
    import json
    import streamlit.components.v1 as components
    html = (Path(__file__).parent / "tig_amigurumi.html").read_text(encoding="utf-8")
    components.html(html.replace("__AYAR__", json.dumps({"dil": D.dil(), "tema": D.tema()})), height=760)


def tig_sayfasi():
    UI.nav("tig")
    t_rehber, t_sema, t_renkli, t_ami = st.tabs([t("📖  Nasıl örülür?"), t("📜  Şemadan tarif"), t("🎨  Renkli şema"), t("🧸  Amigurumi")])
    with t_rehber:
        UI.sekme_basligi("tig_rehber")
        teknik_rehberi("tig")
    with t_sema:
        UI.sekme_basligi("tig_sema")
        sekme_tig_sema()
    with t_renkli:
        UI.sekme_basligi("tig_renkli")
        renkli_sema("sc_tur")
    with t_ami:
        UI.sekme_basligi("tig_amigurumi")
        sekme_tig_3d()


def kanavice_bileseni(mod, yukseklik):
    import json
    import streamlit.components.v1 as components
    html = (Path(__file__).parent / "kanavice.html").read_text(encoding="utf-8")
    ayar = {"dil": D.dil(), "tema": D.tema(), "mod": mod}
    components.html(html.replace("__AYAR__", json.dumps(ayar)), height=yukseklik, scrolling=True)


def kanavice_sayfasi():
    UI.nav("kanavice")
    t_rehber, t_desen, t_cizim = st.tabs([t("📖  Nasıl işlenir?"), t("🖼️  Hazır desenler"), t("✏️  Desen çiz")])
    with t_rehber:
        UI.sekme_basligi("kv_rehber")
        teknik_rehberi("kanavice")
    with t_desen:
        UI.sekme_basligi("kv_desen")
        kanavice_bileseni("desenler", 1060)
    with t_cizim:
        UI.sekme_basligi("kv_cizim")
        kanavice_bileseni("cizim", 780)


def nakis_bileseni(mod, yukseklik):
    import json
    import streamlit.components.v1 as components
    html = (Path(__file__).parent / "nakis.html").read_text(encoding="utf-8")
    ayar = {"dil": D.dil(), "tema": D.tema(), "mod": mod}
    components.html(html.replace("__AYAR__", json.dumps(ayar)), height=yukseklik, scrolling=True)


def nakis_sayfasi():
    UI.nav("nakis")
    t_rehber, t_desen, t_cizim = st.tabs([t("📖  Nasıl işlenir?"), t("🖼️  Hazır desenler"), t("✏️  Desen çiz")])
    with t_rehber:
        UI.sekme_basligi("nk_rehber")
        nakis_bileseni("rehber", 1080)
    with t_desen:
        UI.sekme_basligi("nk_desen")
        nakis_bileseni("desenler", 1280)
    with t_cizim:
        UI.sekme_basligi("nk_cizim")
        nakis_bileseni("cizim", 820)


sayfa = st.query_params.get("sayfa", "ana")
{"ana": ana_sayfa, "sis": sis_sayfasi, "tig": tig_sayfasi, "kanavice": kanavice_sayfasi,
 "nakis": nakis_sayfasi}.get(sayfa, ana_sayfa)()
