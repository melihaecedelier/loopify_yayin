"""Loopify arayüzü: menü, ana sayfa, stüdyo parçaları, dil (TR/EN) ve tema (açık/koyu).

Görseller assets/ klasöründen okunur. Sayfalar arası geçiş ?sayfa=...&dil=...&tema=... adres parametreleriyle yapılır.
"""
import base64
from pathlib import Path

import streamlit as st

import dil as D
from dil import t

ASSETS = Path(__file__).parent / "assets"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


@st.cache_data(show_spinner=False)
def resim(ad):
    p = ASSETS / ad
    if not p.exists():
        return ""
    return f"data:{MIME.get(p.suffix.lower(), 'image/png')};base64," + base64.b64encode(p.read_bytes()).decode()


def _html(h):
    st.markdown(h, unsafe_allow_html=True)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Pacifico&family=Baloo+2:wght@500;600;700;800&family=Nunito:wght@400;600;700;800&family=Caveat:wght@600;700&display=swap');

:root { --pembe:#e0598b; --pembe2:#f07aa3; --gul:#b4456e; --koyu:#7a2e50; --mor:#a978d6; --lila:#e9dcfa;
        --krem:#fff6f7; --metin:#8a4a63; }
.stApp { background:
    radial-gradient(ellipse 50% 40% at 0% 0%, rgba(255,214,226,.9), transparent 70%),
    radial-gradient(ellipse 45% 40% at 100% 10%, rgba(233,214,250,.75), transparent 70%),
    radial-gradient(ellipse 60% 45% at 50% 100%, rgba(255,205,220,.7), transparent 70%),
    linear-gradient(180deg, #fff5f7 0%, #fdeaf0 100%) !important; background-attachment: fixed !important; }
.block-container { max-width: 1220px !important; padding-top: .8rem !important; }
header[data-testid="stHeader"] { background: transparent; }
a.lp-a, a.lp-a:hover, [data-testid="stMarkdownContainer"] a.lp-a, [data-testid="stMarkdownContainer"] a.lp-a:hover { text-decoration: none !important; }

/* ---------- menü ---------- */
.lp-nav { display:flex; align-items:center; gap:18px; padding:10px 14px 10px 12px; margin:4px 0 26px;
  background: rgba(255,255,255,.62); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
  border:1px solid rgba(255,255,255,.9); border-radius:999px; box-shadow: 0 10px 30px rgba(224,89,139,.13);
  animation: lpInis .7s ease both; }
.lp-marka { display:flex; align-items:center; gap:10px; }
.lp-marka img { width:48px; height:48px; border-radius:14px; box-shadow:0 6px 14px rgba(224,89,139,.25);
  transition: transform .4s cubic-bezier(.3,1.6,.5,1); }
.lp-marka:hover img { transform: rotate(-10deg) scale(1.08); }
.lp-marka span { font-family:'Pacifico', cursive; font-size:1.75rem; line-height:1;
  background: linear-gradient(90deg, #c2386f, #f07aa3, #c2386f); background-size:200% auto;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation: lpKay 5s linear infinite; }
.lp-linkler { display:flex; gap:4px; margin:0 auto; background: rgba(255,240,244,.8); padding:5px; border-radius:999px; }
.lp-linkler a { color:var(--metin) !important; font-weight:700; padding:8px 18px; border-radius:999px; transition: all .25s ease; white-space:nowrap; }
.lp-linkler a:hover { background:#fff; color:var(--pembe) !important; box-shadow:0 4px 12px rgba(224,89,139,.15); }
.lp-linkler a.aktif { background: linear-gradient(135deg, #f8a5c2, #e0598b); color:#fff !important; box-shadow:0 6px 16px rgba(224,89,139,.35); }
.lp-cta { position:relative; overflow:hidden; color:#fff !important; font-weight:800; padding:11px 22px; border-radius:999px; white-space:nowrap;
  background: linear-gradient(135deg, #f07aa3, #d9467c); box-shadow:0 8px 20px rgba(224,89,139,.38); transition: transform .2s ease, box-shadow .2s ease; }
.lp-cta:hover { transform: translateY(-2px); box-shadow:0 12px 26px rgba(224,89,139,.48); }

/* ---------- hero ---------- */
.lp-hero { position:relative; max-width:100%; display:grid; grid-template-columns: 1.02fr 1fr; gap:34px; align-items:center; padding: 6px 0 40px; }
.lp-sol > * { animation: lpYukari .8s cubic-bezier(.2,.8,.2,1) both; }
.lp-sol > *:nth-child(2) { animation-delay:.1s } .lp-sol > *:nth-child(3) { animation-delay:.2s } .lp-sol > *:nth-child(4) { animation-delay:.3s }
.lp-rozet { display:inline-flex; align-items:center; gap:8px; background:#fff; color:var(--gul); font-weight:800; font-size:.95rem;
  padding:7px 16px; border-radius:999px; box-shadow:0 6px 16px rgba(224,89,139,.15); }
.lp-rozet .kalp { color:var(--pembe); animation: lpAtis 1.4s ease-in-out infinite; display:inline-block; }
.lp-baslik { font-family:'Baloo 2', 'Nunito', sans-serif; font-weight:800; font-size:4.1rem; line-height:1.0; color:var(--koyu);
  margin:18px 0 0; letter-spacing:-1px; }
.lp-parla { background: linear-gradient(90deg, #e0598b, #a978d6, #f07aa3, #e0598b); background-size:300% auto;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation: lpKay 6s linear infinite; }
.lp-alt { font-size:1.16rem; line-height:1.6; color:var(--metin); max-width:540px; margin:18px 0 28px; }
.lp-cta-sat { display:flex; align-items:center; gap:22px; flex-wrap:wrap; }
.lp-buton { position:relative; overflow:hidden; display:inline-flex; align-items:center; gap:12px; color:#fff !important;
  font-weight:800; font-size:1.2rem; padding:17px 32px; border-radius:999px;
  background: linear-gradient(135deg, #f58bb0 0%, #e0598b 55%, #c43d74 100%);
  box-shadow: 0 14px 30px rgba(224,89,139,.42), inset 0 -3px 0 rgba(0,0,0,.08); transition: transform .25s ease, box-shadow .25s ease; }
.lp-buton:hover { transform: translateY(-3px) scale(1.02); box-shadow: 0 20px 38px rgba(224,89,139,.5); }
.lp-buton .ok { transition: transform .25s ease; display:inline-block; }
.lp-buton:hover .ok { transform: translateX(5px); }
.lp-buton::after, .lp-cta::after { content:""; position:absolute; top:0; left:-60%; width:40%; height:100%;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,.55), transparent); transform: skewX(-20deg);
  animation: lpIsik 3.2s ease-in-out infinite; }
.lp-not { display:flex; align-items:center; gap:4px; font-family:'Caveat', cursive; font-size:1.65rem; color:var(--pembe);
  transform: rotate(-6deg); }
.lp-not svg { width:54px; height:34px; }

.lp-sag { position:relative; min-height:430px; display:flex; align-items:center; justify-content:center; animation: lpBelir 1s ease both .15s; }
.lp-blob { position:relative; width:100%; max-width:560px; aspect-ratio: 1.3; overflow:hidden;
  border-radius: 62% 38% 46% 54% / 52% 44% 56% 48%; animation: lpMorf 12s ease-in-out infinite;
  box-shadow: 0 30px 60px rgba(196,61,116,.28), 0 0 0 10px rgba(255,255,255,.55); }
.lp-blob img { width:100%; height:100%; object-fit:cover; display:block; transform: scale(1.06); animation: lpZum 14s ease-in-out infinite alternate; }
.lp-hale { position:absolute; inset:6% 4%; border-radius:50%; background: radial-gradient(circle, rgba(240,122,163,.45), transparent 65%);
  filter: blur(30px); z-index:-1; animation: lpNefes 5s ease-in-out infinite; }
.lp-cip { position:absolute; display:flex; align-items:center; gap:8px; background: rgba(255,255,255,.92); backdrop-filter: blur(8px);
  padding:8px 16px 8px 9px; border-radius:999px; font-weight:800; color:var(--koyu); font-size:.95rem;
  box-shadow: 0 12px 26px rgba(122,46,80,.18); animation: lpYuz 5s ease-in-out infinite; }
.lp-cip img { width:30px; height:30px; }
.lp-cip.c1 { top:4%; left:-2%; } .lp-cip.c2 { bottom:9%; left:4%; animation-delay:-1.6s; }
.lp-cip.c3 { top:46%; right:-3%; animation-delay:-3s; background: linear-gradient(135deg,#fff,#ffe8f0); }
.lp-cip.c3 .tik { width:28px; height:28px; border-radius:50%; background: linear-gradient(135deg,#7fd6a8,#3cb57d); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:.9rem; }
.lp-yildiz { position:absolute; color:var(--pembe2); animation: lpParla 2.6s ease-in-out infinite; pointer-events:none; }
.y1 { top:-2%; left:30%; font-size:1.9rem; } .y2 { top:14%; right:1%; font-size:1.3rem; animation-delay:-.8s; color:var(--mor); }
.y3 { bottom:-1%; right:30%; font-size:1.6rem; animation-delay:-1.4s; } .y4 { top:54%; left:-5%; font-size:1.1rem; animation-delay:-2s; color:var(--mor); }
.lp-ip { position:absolute; left:0; width:100%; bottom:-8px; height:90px; pointer-events:none; }
.lp-ip path { fill:none; stroke:#f08db0; stroke-width:3; stroke-linecap:round; stroke-dasharray:9 10; animation: lpIp 30s linear infinite; }

/* ---------- kartlar ---------- */
.lp-bolum { text-align:center; margin: 46px 0 22px; }
.lp-bolum .ust { font-family:'Caveat', cursive; font-size:1.6rem; color:var(--pembe); }
.lp-bolum .bas { font-family:'Baloo 2', sans-serif; font-weight:800; font-size:2.4rem; color:var(--koyu); line-height:1.1; }
.lp-kartlar { display:grid; grid-template-columns: repeat(4, 1fr); gap:20px; }
.lp-kart { position:relative; display:flex; flex-direction:column; align-items:center; text-align:center; gap:10px; padding:22px 18px 22px;
  border-radius:30px; background: rgba(255,255,255,.72); border:1px solid rgba(255,255,255,.95);
  box-shadow: 0 14px 32px rgba(224,89,139,.13); transition: transform .35s cubic-bezier(.3,1.4,.5,1), box-shadow .35s ease;
  animation: lpYukari .8s ease both; color:inherit !important; }
.lp-kart:nth-child(2) { animation-delay:.08s } .lp-kart:nth-child(3) { animation-delay:.16s } .lp-kart:nth-child(4) { animation-delay:.24s }
.lp-kart::before { content:""; position:absolute; inset:0; border-radius:30px; padding:2px; opacity:0; transition: opacity .35s ease;
  background: linear-gradient(135deg, #f8a5c2, #c9a5f0, #f8a5c2); -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude; }
.lp-kart img { width:150px; height:150px; border-radius:30px; box-shadow: 0 12px 24px rgba(196,61,116,.18);
  transition: transform .45s cubic-bezier(.3,1.6,.5,1); }
.lp-kart:hover { transform: translateY(-10px); box-shadow: 0 26px 46px rgba(224,89,139,.25); }
.lp-kart:hover::before { opacity:1; }
.lp-kart:hover img { transform: rotate(-6deg) scale(1.07); }
.lp-kart .kb { font-family:'Baloo 2', sans-serif; font-weight:800; font-size:1.45rem; color:var(--koyu); margin-top:6px; line-height:1.1; }
.lp-kart .km { color:var(--metin); font-size:.95rem; line-height:1.45; min-height:42px; }
.lp-kart .ko { margin-top:6px; display:inline-flex; align-items:center; gap:8px; font-weight:800; color:var(--pembe);
  background:#fff0f5; padding:7px 16px; border-radius:999px; transition: all .25s ease; }
.lp-kart:hover .ko { background: var(--pembe); color:#fff; }
.lp-kart.pasif { opacity:.78; filter: saturate(.85); cursor:default; }
.lp-kart.pasif:hover { transform:none; box-shadow: 0 14px 32px rgba(224,89,139,.13); }
.lp-kart.pasif:hover img { transform:none; }
.lp-kart .yakinda { position:absolute; top:14px; right:14px; background: linear-gradient(135deg,#c9a5f0,#a978d6); color:#fff;
  font-size:.75rem; font-weight:800; padding:4px 10px; border-radius:999px; letter-spacing:.5px; }

/* ---------- nasıl çalışır ---------- */
.lp-adimlar { position:relative; display:grid; grid-template-columns: repeat(3,1fr); gap:24px; }
.lp-adimlar::before { content:""; position:absolute; top:46px; left:16%; right:16%; border-top:3px dashed #f3a9c4; }
.lp-adim { position:relative; text-align:center; padding:0 10px; }
.lp-adim .no { position:relative; z-index:1; width:92px; height:92px; margin:0 auto 14px; border-radius:50%;
  display:flex; align-items:center; justify-content:center; font-size:2.3rem; background:#fff;
  box-shadow: 0 0 0 8px rgba(255,255,255,.6), 0 14px 28px rgba(224,89,139,.2); transition: transform .35s ease; }
.lp-adim:hover .no { transform: translateY(-6px) rotate(-6deg); }
.lp-adim .no span { position:absolute; top:-4px; right:-4px; width:30px; height:30px; border-radius:50%; font-size:.95rem; font-weight:800;
  color:#fff; background: linear-gradient(135deg,#f07aa3,#d9467c); display:flex; align-items:center; justify-content:center; }
.lp-adim .ab { font-family:'Baloo 2', sans-serif; font-weight:800; font-size:1.3rem; color:var(--koyu); }
.lp-adim .am { color:var(--metin); line-height:1.5; }

/* ---------- neden ---------- */
.lp-neden { display:grid; grid-template-columns: repeat(4,1fr); background: rgba(255,255,255,.6); border-radius:32px; padding:28px 10px;
  box-shadow: 0 14px 32px rgba(224,89,139,.1); border:1px solid rgba(255,255,255,.9); }
.lp-oz { text-align:center; padding:6px 18px; border-right: 2px dashed #f6c3d5; }
.lp-oz:last-child { border-right:none; }
.lp-oz svg { width:44px; height:44px; stroke:var(--pembe); fill:none; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round;
  margin-bottom:8px; transition: transform .35s ease; }
.lp-oz:hover svg { transform: scale(1.18) rotate(-8deg); }
.lp-oz .ob { font-weight:800; color:var(--koyu); font-size:1.05rem; }
.lp-oz .om { color:var(--metin); font-size:.92rem; line-height:1.45; margin-top:4px; }

/* ---------- neon alt bant ---------- */
.lp-alt-bant { position:relative; margin:56px 0 10px; border-radius:36px; overflow:hidden;
  background: radial-gradient(ellipse 60% 90% at 25% 50%, #fff3f5 0%, #fdeef0 45%, #fbe0ea 100%);
  border:1px solid rgba(255,255,255,.95); display:grid; grid-template-columns: 1.15fr 1fr; align-items:center; gap:20px; padding:26px 40px;
  box-shadow: 0 24px 50px rgba(224,89,139,.2); }
.lp-alt-bant::after { content:""; position:absolute; inset:0; pointer-events:none; border-radius:36px;
  background: radial-gradient(circle at 85% 20%, rgba(201,165,240,.35), transparent 40%), radial-gradient(circle at 70% 95%, rgba(248,165,194,.35), transparent 40%); }
.lp-alt-bant img { position:relative; z-index:1; width:100%; max-width:560px; display:block; animation: lpYuz 6s ease-in-out infinite;
  -webkit-mask-image: radial-gradient(ellipse 72% 72% at center, #000 70%, transparent 100%); mask-image: radial-gradient(ellipse 72% 72% at center, #000 70%, transparent 100%);
  filter: drop-shadow(0 10px 18px rgba(196,61,116,.18)); }
.lp-alt-bant .yazi { position:relative; z-index:1; color:var(--metin); }
.lp-alt-bant .yazi b { display:block; font-family:'Baloo 2', sans-serif; font-size:2.1rem; line-height:1.1; color:var(--koyu); margin-bottom:10px; }
.lp-alt-bant .yazi p { margin:0 0 20px; line-height:1.6; }
.lp-dipnot { text-align:center; color:var(--metin); opacity:.75; font-size:.9rem; padding:14px 0 30px; }

/* ---------- iç sayfa başlığı ---------- */
.lp-sayfa-bas { position:relative; overflow:hidden; display:flex; align-items:center; gap:22px; padding:24px 30px; margin-bottom:22px; border-radius:30px;
  background: linear-gradient(120deg, #f9b7cd 0%, #ee86ab 50%, #c99ae8 100%); background-size:200% 200%; animation: lpAkis 10s ease infinite;
  box-shadow: 0 16px 36px rgba(224,89,139,.28); color:#fff; }
.lp-sayfa-bas img { width:84px; height:84px; border-radius:22px; box-shadow:0 10px 20px rgba(0,0,0,.15); animation: lpYuz 5s ease-in-out infinite; }
.lp-sayfa-bas .sb { font-family:'Baloo 2', sans-serif; font-weight:800; font-size:2.2rem; line-height:1.05; }
.lp-sayfa-bas .sm { opacity:.95; font-size:1.02rem; margin-top:4px; }
.lp-sayfa-bas .lp-yildiz { color:#fff; }

/* ---------- animasyonlar ---------- */
@keyframes lpKay { to { background-position: 300% center; } }
@keyframes lpInis { from { opacity:0; transform: translateY(-14px); } to { opacity:1; transform:none; } }
@keyframes lpYukari { from { opacity:0; transform: translateY(26px); } to { opacity:1; transform:none; } }
@keyframes lpBelir { from { opacity:0; transform: scale(.92); } to { opacity:1; transform:none; } }
@keyframes lpMorf { 0%,100% { border-radius: 62% 38% 46% 54% / 52% 44% 56% 48%; } 33% { border-radius: 44% 56% 60% 40% / 40% 58% 42% 60%; }
                    66% { border-radius: 55% 45% 38% 62% / 58% 40% 60% 42%; } }
@keyframes lpZum { from { transform: scale(1.06); } to { transform: scale(1.14) translate(-1.5%, 1%); } }
@keyframes lpNefes { 0%,100% { opacity:.7; transform: scale(1); } 50% { opacity:1; transform: scale(1.06); } }
@keyframes lpYuz { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-12px); } }
@keyframes lpParla { 0%,100% { opacity:.35; transform: scale(.75) rotate(0deg); } 50% { opacity:1; transform: scale(1.15) rotate(20deg); } }
@keyframes lpAtis { 0%,100% { transform: scale(1); } 15% { transform: scale(1.3); } 30% { transform: scale(1); } 45% { transform: scale(1.2); } }
@keyframes lpIsik { 0% { left:-60%; } 55%,100% { left:130%; } }
@keyframes lpIp { to { stroke-dashoffset: -600; } }
@keyframes lpAkis { 0%,100% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } }

@media (max-width: 980px) {
  .lp-hero, .lp-alt-bant { grid-template-columns: 1fr; }
  .lp-kartlar, .lp-neden { grid-template-columns: repeat(2,1fr); }
  .lp-oz:nth-child(2) { border-right:none; }
  .lp-linkler { display:none; }
  .lp-baslik { font-size:3rem; }
}
@media (max-width: 560px) {
  .lp-kartlar, .lp-neden, .lp-adimlar { grid-template-columns: 1fr; }
  .lp-adimlar::before { display:none; }
  .lp-oz { border-right:none; border-bottom:2px dashed #f6c3d5; padding:14px; }
  .lp-baslik { font-size:2.5rem; }
  .lp-cta { display:none; }
}
@media (prefers-reduced-motion: reduce) { .stApp * { animation: none !important; transition: none !important; } }
</style>
"""


STUDYO_CSS = """
<style>
/* başlık */
.st-head { display:flex; align-items:center; gap:20px; padding:22px 26px; margin:0 0 18px; border-radius:28px;
  background:#fff; border:1px solid #f8dbe5; box-shadow:0 10px 30px rgba(224,89,139,.10); position:relative; overflow:hidden; }
.st-head::after { content:""; position:absolute; inset:8px; border:1.5px dashed #f6cddc; border-radius:22px; pointer-events:none; }
.st-head img { width:74px; height:74px; border-radius:20px; box-shadow:0 8px 18px rgba(196,61,116,.16); flex:none; }
.st-head .t { font-family:'Baloo 2',sans-serif; font-weight:800; font-size:2rem; line-height:1.05; color:var(--koyu); }
.st-head .s { color:var(--metin); margin-top:4px; }
.st-ai { margin-left:auto; flex:none; display:inline-flex; align-items:center; gap:8px; padding:8px 14px; border-radius:999px;
  background:#fbf6ff; border:1px solid #e6d6f8; color:#7d55b0; font-weight:800; font-size:.88rem; }
.st-ai i { width:8px; height:8px; border-radius:50%; background:#a978d6; box-shadow:0 0 0 0 rgba(169,120,214,.6); animation: stNabiz 2s infinite; }
@keyframes stNabiz { 70% { box-shadow:0 0 0 9px rgba(169,120,214,0); } 100% { box-shadow:0 0 0 0 rgba(169,120,214,0); } }

/* adımlar */
.st-adimlar { display:flex; align-items:center; gap:10px; margin:0 0 18px; flex-wrap:wrap; }
.st-adim { display:flex; align-items:center; gap:10px; padding:8px 16px 8px 8px; border-radius:999px; background:rgba(255,255,255,.6);
  color:#b98a9c; font-weight:700; border:1px solid #f6dbe4; transition: all .3s ease; }
.st-adim b { width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; background:#f7e3ea; color:#c98aa2; font-size:.9rem; }
.st-adim.bitti { color:var(--gul); } .st-adim.bitti b { background:#fde0ea; color:var(--pembe); }
.st-adim.simdi { background:#fff; color:var(--koyu); box-shadow:0 6px 16px rgba(224,89,139,.16); border-color:#f3bfd1; }
.st-adim.simdi b { background:linear-gradient(135deg,#f07aa3,#d9467c); color:#fff; }
.st-cizgi { flex:0 0 28px; border-top:2px dashed #f0bfd0; }

/* kart başlığı (tüm kartlar) */
.st-kb { display:flex; align-items:flex-start; gap:12px; margin:4px 0 12px; }
.st-kb .ik { width:40px; height:40px; flex:none; border-radius:12px; background:#fff0f5; display:flex; align-items:center; justify-content:center; font-size:1.25rem; }
.st-kb .b { font-family:'Baloo 2',sans-serif; font-weight:800; font-size:1.25rem; color:var(--koyu); line-height:1.2; }
.st-kb .m { color:var(--metin); font-size:.92rem; line-height:1.4; }

/* kart kapları */
.st-key-ayarlar, .st-key-yukleme, .st-key-foto_karti, .st-key-sema_karti, .st-key-tarif_karti, .st-key-disa_aktar, .st-key-yon_karti,
.st-key-tig_ayar, .st-key-tig_yukle, .st-key-tig_gorsel, .st-key-tig_sayim, .st-key-tig_tarif, .st-key-tig_aktar, .st-key-tig_3d, .st-key-tig_3dk {
  background:#fff !important; border:1px solid #f8dbe5 !important; border-radius:26px !important; padding:16px 20px 12px !important;
  box-shadow:0 10px 28px rgba(224,89,139,.09) !important; margin-bottom:16px; transition: box-shadow .3s ease; }
.st-key-foto_karti:hover, .st-key-sema_karti:hover { box-shadow:0 16px 36px rgba(224,89,139,.15) !important; }
.st-key-geribildirim { background:#fffafc !important; border:1px dashed #f3c4d4 !important; border-radius:22px !important;
  box-shadow:none !important; padding:12px 18px 8px !important; margin-top:6px; }

/* yükleme alanı */
.st-key-yukleme [data-testid="stFileUploaderDropzone"], .st-key-yukleme [data-testid="stFileUploader"] section,
.st-key-tig_yukle [data-testid="stFileUploaderDropzone"] {
  border:2px dashed #f0a9c2 !important; border-radius:22px !important; background:linear-gradient(180deg,#fff7fa,#fff) !important;
  padding:26px 20px !important; transition: all .25s ease; }
.st-key-yukleme [data-testid="stFileUploaderDropzone"]:hover { border-color:var(--pembe) !important; background:#fff0f5 !important; }
.st-key-yukleme [data-testid="stFileUploaderDropzone"] button { background:var(--pembe) !important; color:#fff !important; border-radius:999px !important; }
.st-bicim { display:flex; gap:8px; flex-wrap:wrap; margin:10px 0 2px; }
.st-bicim span { font-size:.8rem; font-weight:800; color:var(--gul); background:#fff0f5; border:1px solid #f8d6e2; padding:3px 10px; border-radius:999px; }
.st-ipuclari { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:12px 0 6px; }
.st-ipucu { display:flex; gap:10px; align-items:flex-start; padding:12px 14px; border-radius:18px; background:#fffafc; border:1px solid #f9e1ea; }
.st-ipucu .e { font-size:1.3rem; } .st-ipucu b { display:block; color:var(--koyu); font-size:.95rem; } .st-ipucu span { color:var(--metin); font-size:.85rem; line-height:1.35; }
.st-key-dosya_satiri { background:#fff; border:1px solid #f8dbe5; border-radius:20px; padding:8px 14px; margin-bottom:16px; box-shadow:0 6px 16px rgba(224,89,139,.07); }
.st-key-dosya_satiri img { border-radius:12px; }
.st-dosya b { color:var(--koyu); } .st-dosya span { color:var(--metin); font-size:.88rem; }
.st-dosya .ok { display:inline-block; margin-left:6px; color:#2f9e6a; font-weight:800; font-size:.85rem; }

/* istatistik kartları */
.st-sayilar { display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin:2px 0 16px; }
.st-sayi { display:flex; align-items:center; gap:14px; padding:16px 18px; border-radius:22px; background:#fff; border:1px solid #f8dbe5;
  box-shadow:0 8px 22px rgba(224,89,139,.08); transition: transform .25s ease, box-shadow .25s ease; }
.st-sayi:hover { transform: translateY(-3px); box-shadow:0 14px 28px rgba(224,89,139,.14); }
.st-sayi .ik { width:46px; height:46px; flex:none; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:1.35rem; background:#fff0f5; }
.st-sayi.mor .ik { background:#f4ecfd; } .st-sayi.krem .ik { background:#fff6e9; }
.st-sayi .v { font-family:'Baloo 2',sans-serif; font-weight:800; font-size:1.7rem; line-height:1; color:var(--koyu); }
.st-sayi .l { color:var(--metin); font-size:.85rem; margin-top:3px; }

/* lejant */
.st-lejant { display:flex; gap:14px; flex-wrap:wrap; margin:8px 0 2px; font-size:.88rem; color:var(--metin); font-weight:700; }
.st-lejant span { display:inline-flex; align-items:center; gap:6px; }
.st-lejant i { width:12px; height:12px; border-radius:50%; display:inline-block; border:2px solid #fff; box-shadow:0 0 0 1px rgba(0,0,0,.12); }
.st-lejant img { width:20px; height:20px; }
.st-not { font-size:.85rem; color:var(--metin); background:#fffafc; border-radius:14px; padding:8px 12px; margin-top:8px; line-height:1.45; }

/* tarif bilgileri */
.st-cipler { display:flex; gap:10px; flex-wrap:wrap; margin:0 0 12px; }
.st-cip { padding:8px 14px; border-radius:14px; background:#fff7fa; border:1px solid #f8dbe5; }
.st-cip small { display:block; color:#b98a9c; font-weight:700; font-size:.72rem; text-transform:uppercase; letter-spacing:.6px; }
.st-cip b { color:var(--koyu); }
.st-key-tarif_karti textarea { font-family: ui-monospace, 'SFMono-Regular', Consolas, monospace !important; font-size:.92rem !important;
  line-height:1.7 !important; background:#fffcfd !important; border:1px solid #f6d6e1 !important; border-radius:16px !important; color:#5a2e40 !important; }

/* dışa aktar */
.st-key-exp_png, .st-key-exp_izgara, .st-key-exp_tarif, .st-key-texp_png, .st-key-texp_tarif, .st-key-texp_csv { background:#fffafc; border:1px solid #f8dbe5; border-radius:20px; padding:14px 14px 10px;
  transition: transform .25s ease, box-shadow .25s ease; }
.st-key-exp_png:hover, .st-key-exp_izgara:hover, .st-key-exp_tarif:hover { transform: translateY(-3px); box-shadow:0 12px 24px rgba(224,89,139,.13); }
.st-exp { display:flex; align-items:center; gap:12px; margin-bottom:10px; }
.st-exp .ik { width:42px; height:42px; border-radius:12px; background:#fff; border:1px solid #f8dbe5; display:flex; align-items:center; justify-content:center; font-size:1.2rem; }
.st-exp b { display:block; color:var(--koyu); } .st-exp span { color:var(--metin); font-size:.84rem; }
.st-key-exp_png .stDownloadButton button, .st-key-exp_izgara .stDownloadButton button, .st-key-exp_tarif .stDownloadButton button,
.st-key-texp_png .stDownloadButton button, .st-key-texp_tarif .stDownloadButton button, .st-key-texp_csv .stDownloadButton button { width:100%; }
.st-key-exp_png .stDownloadButton button { background:var(--pembe) !important; color:#fff !important; }

@media (max-width: 900px) { .st-sayilar { grid-template-columns:repeat(2,1fr); } .st-ipuclari { grid-template-columns:1fr; } .st-ai { display:none; } }
</style>
"""


TARIF_CSS = """
<style>
.st-key-geribildirim [data-testid="stCheckbox"] p, .st-key-geribildirim [data-testid="stCheckbox"] label,
.st-key-geribildirim [data-testid="stWidgetLabel"] p { color: var(--koyu) !important; font-weight:700 !important; opacity:1 !important; }
.st-key-geribildirim .stButton > button:not(:disabled) { background: var(--pembe) !important; color:#fff !important; }
.st-key-geribildirim .stButton > button:disabled, .st-key-geribildirim .stButton > button[disabled] {
  background:#fbe3ea !important; color:#b4506a !important; opacity:1 !important; border:1.5px dashed #eeaec4 !important;
  box-shadow:none !important; cursor:not-allowed !important; }
.st-key-geribildirim .stButton > button:disabled p, .st-key-geribildirim .stButton > button[disabled] p { color:#b4506a !important; opacity:1 !important; }
.st-key-geribildirim .stButton > button:not(:disabled) p { color:#fff !important; }

.tr-kutu { border:1px solid #f6d6e1; border-radius:20px; background:#fffcfd; overflow:hidden; }
.tr-ust { display:flex; flex-wrap:wrap; gap:10px; align-items:center; padding:14px 16px; background:linear-gradient(180deg,#fff5f9,#fffcfd);
  border-bottom:1px dashed #f3c4d4; }
.tr-ust .bas { font-family:'Baloo 2',sans-serif; font-weight:800; color:var(--koyu); font-size:1.1rem; margin-right:auto; }
.tr-kisa { display:inline-flex; align-items:center; gap:6px; font-size:.85rem; font-weight:700; color:var(--metin);
  background:#fff; border:1px solid #f6dbe4; padding:4px 10px 4px 5px; border-radius:999px; }
.tr-kisa img { width:20px; height:20px; }
.tr-kisa i { font-style:normal; width:20px; height:20px; border-radius:50%; background:#fff2c7; color:#a07a10; font-weight:800;
  display:inline-flex; align-items:center; justify-content:center; font-size:.8rem; }
.tr-yon { margin:12px 16px 4px; padding:10px 14px; border-radius:14px; background:#f8f2ff; border:1px solid #ebdefb; color:#6c4a91;
  font-size:.9rem; line-height:1.5; display:flex; gap:10px; }
.tr-liste { max-height:430px; overflow-y:auto; padding:8px 10px 12px; }
.tr-liste::-webkit-scrollbar { width:8px; } .tr-liste::-webkit-scrollbar-thumb { background:#f3c4d4; border-radius:8px; }
.tr-sira { display:flex; align-items:center; gap:12px; padding:9px 10px; border-radius:14px; transition: background .2s ease; }
.tr-sira:nth-child(even) { background:#fff6f9; }
.tr-sira:hover { background:#ffeef4; }
.tr-no { flex:none; width:34px; height:34px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:800; font-size:.9rem; color:#fff; background:linear-gradient(135deg,#f07aa3,#d9467c); }
.tr-sira.arka .tr-no { background:linear-gradient(135deg,#c9a5f0,#a978d6); }
.tr-taraf { flex:none; width:78px; font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.5px; color:#c2386f; }
.tr-sira.arka .tr-taraf { color:#8a5cc2; }
.tr-adimlar { display:flex; flex-wrap:wrap; gap:6px; flex:1; }
.tr-a { display:inline-flex; align-items:center; gap:4px; padding:3px 10px 3px 4px; border-radius:999px; font-weight:800; font-size:.9rem; }
.tr-a img { width:20px; height:20px; }
.tr-a.d { background:#f4ecfd; color:#7d55b0; } .tr-a.t { background:#fde6ee; color:#c2386f; } .tr-a.q { background:#fff4d1; color:#9a7410; padding-left:10px; }
.tr-say { flex:none; font-size:.82rem; color:#b98a9c; font-weight:700; }
.tr-serbest { padding:4px 14px; color:var(--metin); white-space:pre-wrap; }
</style>
"""


TIG_CSS = """
<style>
.tg-sayim { display:grid; grid-template-columns:repeat(auto-fill, minmax(170px,1fr)); gap:10px; }
.tg-s { display:flex; align-items:center; gap:10px; padding:10px 12px; border-radius:16px; background:#fffafc; border:1px solid #f8dbe5; }
.tg-s i { width:14px; height:14px; border-radius:4px; flex:none; }
.tg-s b { font-family:'Baloo 2',sans-serif; font-size:1.35rem; color:var(--koyu); line-height:1; }
.tg-s span { display:block; color:var(--metin); font-size:.82rem; }
.tg-s small { color:#b98a9c; font-weight:700; }
.tg-bos { text-align:center; padding:26px 16px; border-radius:20px; background:#fffafc; border:1.5px dashed #f3c4d4; color:var(--metin); }
.tg-bos b { display:block; font-family:'Baloo 2',sans-serif; font-size:1.3rem; color:var(--koyu); margin-bottom:6px; }
.tg-bos code { background:#fff0f5; color:#c2386f; padding:2px 8px; border-radius:8px; }
</style>
"""


OK_SVG = ('<svg viewBox="0 0 60 36"><path d="M56 6 C 40 2, 22 10, 8 26" fill="none" stroke="#e0598b" stroke-width="2.4" stroke-linecap="round"/>'
          '<path d="M8 26 L 9 14 M8 26 L 19 24" fill="none" stroke="#e0598b" stroke-width="2.4" stroke-linecap="round"/></svg>')

IP_SVG = ('<svg class="lp-ip" viewBox="0 0 1200 90" preserveAspectRatio="none">'
          '<path d="M0 60 C 180 95, 320 20, 520 55 S 820 90, 960 45 C 1010 28, 1040 10, 1060 26 C 1080 42, 1060 62, 1040 56 '
          'C 1020 50, 1030 20, 1060 26 S 1130 70, 1200 52"/></svg>')

IKONLAR = {
    "yildiz": '<svg viewBox="0 0 24 24"><path d="M12 2 L14.2 9.8 L22 12 L14.2 14.2 L12 22 L9.8 14.2 L2 12 L9.8 9.8 Z"/></svg>',
    "simsek": '<svg viewBox="0 0 24 24"><path d="M13 2 L4 14 H11 L10 22 L20 9 H13 Z"/></svg>',
    "kalp": '<svg viewBox="0 0 24 24"><path d="M12 21 C 5 15, 2 11.5, 2 8 A 5 5 0 0 1 12 6 A 5 5 0 0 1 22 8 C 22 11.5, 19 15, 12 21 Z"/></svg>',
    "filiz": '<svg viewBox="0 0 24 24"><path d="M12 22 V11"/><path d="M12 12 C 12 7, 8 4, 3 4 C 3 9, 7 12, 12 12 Z"/>'
             '<path d="M12 10 C 12 6, 15 3, 21 3 C 21 8, 17 10, 12 10 Z"/></svg>',
}



TERCIH_CSS = """
<style>
.st-key-tercihler { margin:0 0 -6px; }
.st-key-tercihler [data-testid="stHorizontalBlock"] { justify-content:flex-end; gap:8px; }
.st-key-tercihler [data-testid="stColumn"], .st-key-tercihler [data-testid="column"] { flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
.st-key-tercihler [role="radiogroup"] { display:flex !important; flex-wrap:nowrap !important; gap:2px !important; min-height:0 !important; padding:3px; border-radius:999px;
  background:rgba(255,255,255,.75); border:1px solid #f3d3de; box-shadow:0 4px 12px rgba(224,89,139,.10); width:fit-content; }
.st-key-tercihler [role="radiogroup"] label { margin:0 !important; padding:4px 12px !important; border-radius:999px; cursor:pointer; background:transparent; transition:background .2s ease; }
.st-key-tercihler [role="radiogroup"] label > div > div:has(> div:empty) { display:none !important; }
.st-key-tercihler [role="radiogroup"] label p, .st-key-tercihler [role="radiogroup"] label div { font-weight:800 !important; font-size:.82rem !important; margin:0;
  white-space:nowrap; color:#e0598b !important; -webkit-text-fill-color:#e0598b !important; opacity:1 !important; }
.st-key-tercihler [role="radiogroup"] label:hover, .st-key-tercihler [role="radiogroup"] label:has(input:checked) { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; }
.st-key-tercihler [role="radiogroup"] label:hover p, .st-key-tercihler [role="radiogroup"] label:hover div,
.st-key-tercihler [role="radiogroup"] label:has(input:checked) p, .st-key-tercihler [role="radiogroup"] label:has(input:checked) div { color:#fff !important; -webkit-text-fill-color:#fff !important; }
/* ---- sekmeler: normalde pembe yazı; zemin pembe olunca (seçili / üzerine gelince) beyaz yazı ---- */
.stTabs [role="tablist"] { display:flex !important; align-items:center; gap:8px !important; padding:6px !important; background:#fff !important; border:1px solid #f1dde5 !important;
  border-radius:999px !important; width:fit-content; max-width:100%; overflow-x:auto; box-shadow:0 6px 18px rgba(122,46,80,.08) !important; }
.stTabs [role="tab"] { height:auto !important; padding:9px 20px !important; margin:0 !important; border-radius:999px !important; border:none !important;
  background:#fff !important; color:#e0598b !important; -webkit-text-fill-color:#e0598b !important; opacity:1 !important;
  box-shadow:inset 0 0 0 1.5px #f6c3d6 !important; transition:background .15s, color .15s, transform .15s; }
.stTabs [role="tab"] *, .stTabs [role="tab"] p, .stTabs [role="tab"] span, .stTabs [role="tab"] div { color:inherit !important; -webkit-text-fill-color:inherit !important; opacity:1 !important;
  font-weight:800 !important; font-size:.95rem !important; }
.stTabs [role="tab"]:hover, .stTabs [role="tab"][aria-selected="true"] { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important;
  -webkit-text-fill-color:#fff !important; box-shadow:0 6px 14px rgba(224,89,139,.35) !important; }
.stTabs [role="tab"]:hover { transform:translateY(-1px); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none !important; }
</style>
"""

# Koyu tema: açık temanın üstüne yazılan renkler
KOYU_CSS = """
<style>
:root { --koyu:#ffd9e8; --metin:#d8b4c6; --gul:#ff9cc0; --pembe:#f07aa3; --pembe2:#ff8fb6; }
.stApp { background:
    radial-gradient(ellipse 50% 40% at 0% 0%, rgba(150,45,95,.35), transparent 70%),
    radial-gradient(ellipse 45% 40% at 100% 10%, rgba(110,70,160,.30), transparent 70%),
    radial-gradient(ellipse 60% 45% at 50% 100%, rgba(150,45,95,.28), transparent 70%),
    linear-gradient(180deg, #1d1219 0%, #170e14 100%) !important; background-attachment: fixed !important; color:#f3e3ec; }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, [data-testid="stMarkdownContainer"],
[data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] { color:#f0dbe6; }
h2, h3 { color:#ffd9e8 !important; }

/* yüzeyler */
.lp-nav, .lp-cip, .lp-rozet, .lp-kart, .lp-neden, .lp-adim .no, .st-head, .st-adim, .st-sayi, .st-ipucu, .st-cip, .st-key-dosya_satiri,
.st-key-ayarlar, .st-key-yukleme, .st-key-foto_karti, .st-key-sema_karti, .st-key-tarif_karti, .st-key-disa_aktar, .st-key-yon_karti,
.st-key-tig_ayar, .st-key-tig_yukle, .st-key-tig_gorsel, .st-key-tig_sayim, .st-key-tig_tarif, .st-key-tig_aktar, .st-key-tig_3d, .st-key-tig_3dk,
.lp-alt-bant { background:#26171f !important; border-color:#3e2632 !important; box-shadow:0 10px 30px rgba(0,0,0,.35) !important; }
.lp-nav { background:rgba(38,23,31,.82) !important; }
.lp-linkler { background:#311d28 !important; }
.lp-linkler a { color:#e9c9d8 !important; } .lp-linkler a:hover { background:#3d2431 !important; color:#ff9cc0 !important; }
.lp-kart .ko { background:#3a2230; color:#ff9cc0; }
.lp-oz { border-right-color:#4a2c3b !important; } .lp-adimlar::before { border-top-color:#5a3346; }
.lp-kart.pasif { opacity:.7; }
.st-head::after { border-color:#4a2c3b; }
.st-ai { background:#2e2040; border-color:#4b3566; color:#d6b8ff; }
.st-adim { color:#b892a5; } .st-adim b { background:#3a2230; color:#d6a2b9; }
.st-adim.simdi { background:#33202b; color:#ffd9e8; border-color:#6a3a52; }
.st-kb .ik, .st-sayi .ik, .st-sayi.mor .ik, .st-sayi.krem .ik, .st-exp .ik { background:#3a2230 !important; border-color:#4a2c3b !important; }
.st-bicim span { background:#3a2230; border-color:#5a3346; color:#ffb3cf; }
.st-key-geribildirim { background:#211419 !important; border-color:#5a3346 !important; }
.st-key-exp_png, .st-key-exp_izgara, .st-key-exp_tarif, .st-key-texp_png, .st-key-texp_tarif, .st-key-texp_csv { background:#2c1b25 !important; border-color:#4a2c3b !important; }
.st-not, .st-ipucu, .st-cip { background:#2c1b25 !important; }
.lp-alt-bant { background:radial-gradient(ellipse 60% 90% at 25% 50%, #3a2030 0%, #26171f 70%) !important; }
.lp-alt-bant img { filter: drop-shadow(0 0 18px rgba(255,120,170,.35)); }
.lp-blob { box-shadow:0 30px 60px rgba(0,0,0,.45), 0 0 0 10px rgba(255,255,255,.06); }
/* tarif görünümü */
.tr-kutu { background:#211419; border-color:#4a2c3b; } .tr-ust { background:#2a1922; border-bottom-color:#4a2c3b; }
.tr-kisa { background:#2c1b25; border-color:#4a2c3b; color:#e9c9d8; } .tr-yon { background:#2a2238; border-color:#43355c; color:#d9c2ff; }
.tr-sira:nth-child(even) { background:#271820; } .tr-sira:hover { background:#331f2a; }
.tr-a.d { background:#33284a; color:#d6b8ff; } .tr-a.t { background:#43202f; color:#ff9cc0; } .tr-a.q { background:#3d3418; color:#f3d27a; }
.tg-s, .tg-bos { background:#2c1b25 !important; border-color:#4a2c3b !important; }
/* Streamlit bileşenleri */
.stTabs [role="tablist"] { background:#2a1a23 !important; border-color:#4a2c3b !important; box-shadow:0 6px 18px rgba(0,0,0,.3) !important; }
.stTabs [role="tab"] { background:#2a1a23 !important; color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; box-shadow:inset 0 0 0 1.5px #5a3346 !important; }
.stTabs [role="tab"]:hover, .stTabs [role="tab"][aria-selected="true"] { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
.stButton > button, .stDownloadButton > button { background:#33202b !important; color:#ffc2d9 !important; box-shadow:0 3px 10px rgba(0,0,0,.3) !important; }
.stButton > button:hover, .stDownloadButton > button:hover { background:#e0598b !important; color:#fff !important; }
.stButton > button p, .stDownloadButton > button p { color:inherit !important; }
[data-baseweb="input"], [data-baseweb="input"] input, [data-baseweb="select"] > div, textarea, .stTextArea textarea {
  background:#211419 !important; color:#f3e3ec !important; border-color:#4a2c3b !important; }
[data-testid="stExpander"], [data-testid="stExpander"] details, .st-key-ayarlar [data-testid="stExpander"] { background:#2a1922 !important; border-color:#4a2c3b !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p { color:#ffb3cf !important; }
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section { background:#211419 !important; border-color:#7a3f5a !important; }
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploader"] small { color:#e9c9d8 !important; }
[data-testid="stFileUploaderFile"] * { color:#f0dbe6 !important; }
[data-testid="stAlert"] { background:#2c1b25 !important; } [data-testid="stAlert"] * { color:#f3e3ec !important; }
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] { color:#c9a2b4 !important; }
.st-key-tercihler [role="radiogroup"] { background:rgba(38,23,31,.85); border-color:#4a2c3b; }
.st-key-tercihler label[data-baseweb="radio"] p { color:#e9c9d8; }
.st-key-tercihler label[data-baseweb="radio"]:hover { background:#3d2431; }
</style>
"""


SEKME_CSS = """
<style>
.sb { position:relative; display:grid; grid-template-columns:1.2fr 1fr; align-items:center; gap:18px; padding:34px 42px 54px; margin:8px 0 18px;
  border-radius:32px; border:1px solid #f6d6e2; overflow:hidden; box-shadow:0 16px 36px rgba(196,61,116,.10);
  background:radial-gradient(circle at 82% 38%, #ffd9e7 0, rgba(255,217,231,0) 52%), radial-gradient(circle at 8% 0%, #fff 0, rgba(255,255,255,0) 40%), linear-gradient(135deg,#fff8fb,#ffecf3); }
.sb-cip { display:inline-flex; align-items:center; gap:8px; padding:7px 15px; border-radius:999px; background:#fff; color:#b03f6c; font-weight:800; font-size:.86rem;
  box-shadow:0 6px 16px rgba(196,61,116,.13); }
.sb-cip i { font-style:normal; color:#e0598b; font-size:1rem; } .sb-cip svg { width:20px; height:14px; }
.sb-baslik { font-family:'Baloo 2',sans-serif; font-weight:800; font-size:clamp(2.1rem, 4.2vw, 3.3rem); line-height:1.02; margin:16px 0 10px;
  background:linear-gradient(120deg,#8e2453 10%,#e0598b 90%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.sb-alt { color:#7a3a57; font-size:1.03rem; line-height:1.55; max-width:480px; }
.sb-dugme { display:inline-flex; align-items:center; gap:14px; margin-top:24px; padding:13px 30px; border-radius:999px; font-weight:800; font-size:1rem;
  background:linear-gradient(135deg,#f38bb0,#e0598b); color:#fff !important; text-decoration:none !important; box-shadow:0 12px 24px rgba(224,89,139,.35); transition:transform .2s, box-shadow .2s; }
.sb-dugme:hover { transform:translateY(-2px); box-shadow:0 16px 30px rgba(224,89,139,.42); }
.sb-gorsel { position:relative; justify-self:center; width:min(300px, 100%); aspect-ratio:1; }
.sb-halka { position:absolute; inset:0; border-radius:50%; background:radial-gradient(circle at 40% 35%, #fff 0, #ffe0ec 55%, #ffd0e1 100%); }
.sb-gorsel img { position:absolute; inset:7%; width:86%; height:86%; border-radius:50%; object-fit:cover; border:7px solid #fff; box-shadow:0 20px 40px rgba(196,61,116,.25); }
.sb-k { position:absolute; color:#e0598b; font-size:1.5rem; line-height:1; animation:sbSuz 4.5s ease-in-out infinite; text-shadow:0 4px 10px rgba(224,89,139,.25); }
.sb-k.k1 { left:-4%; top:14%; } .sb-k.k2 { right:2%; top:0; font-size:1.9rem; animation-delay:-1.5s; } .sb-k.k3 { left:4%; bottom:4%; font-size:1.1rem; color:#f38bb0; animation-delay:-3s; }
@keyframes sbSuz { 0%,100% { transform:translateY(0) rotate(-8deg); } 50% { transform:translateY(-8px) rotate(8deg); } }
.sb-rozet { position:absolute; right:-10%; bottom:18%; display:flex; align-items:center; gap:7px; padding:9px 15px; border-radius:999px; background:#fff;
  color:#b03f6c; font-weight:800; font-size:.84rem; white-space:nowrap; box-shadow:0 10px 24px rgba(196,61,116,.2); }
.sb-dalga { position:absolute; left:2%; bottom:6px; width:96%; height:40px; pointer-events:none; }
.sb-ipuclari { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin:0 0 20px; }
.sb-ip { position:relative; text-align:center; padding:20px 16px 18px; border-radius:26px; background:#fff; border:1px solid #f6d6e2;
  box-shadow:0 10px 24px rgba(196,61,116,.08); transition:transform .2s, box-shadow .2s; }
.sb-ip:hover { transform:translateY(-3px); box-shadow:0 16px 30px rgba(196,61,116,.14); }
.sb-ip .ik { position:relative; width:86px; height:86px; margin:0 auto 10px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:2.5rem;
  background:radial-gradient(circle at 35% 30%, #fff 0, #ffe6ef 60%, #ffd6e5 100%); box-shadow:inset 0 -6px 14px rgba(224,89,139,.12); }
.sb-ip .ik::after { content:"♥"; position:absolute; right:-4px; top:0; color:#f07aa3; font-size:1rem; }
.sb-ip .ik::before { content:"✦"; position:absolute; left:-6px; bottom:8px; color:#f5b5cb; font-size:.8rem; }
.sb-ip b { display:block; font-family:'Baloo 2',sans-serif; font-weight:800; font-size:1.18rem; color:#7a2e50; }
.sb-ip span { display:block; margin-top:3px; font-size:.86rem; line-height:1.45; color:#8a4a63; }
@media (max-width: 820px) { .sb { grid-template-columns:1fr; padding:26px 22px 54px; text-align:center; } .sb-alt { margin:0 auto; }
  .sb-gorsel { width:min(240px, 80%); } .sb-rozet { right:-4%; } .sb-ipuclari { grid-template-columns:1fr; } }
</style>
"""

SEKME_KOYU_CSS = """
<style>
.sb { background:radial-gradient(circle at 82% 38%, #4a2235 0, rgba(74,34,53,0) 55%), linear-gradient(135deg,#2c1a24,#3a2030); border-color:#4a2c3b; box-shadow:0 16px 36px rgba(0,0,0,.35); }
.sb-cip, .sb-rozet { background:#2a1a23; color:#ffb3cf; box-shadow:0 8px 18px rgba(0,0,0,.35); }
.sb-baslik { background:linear-gradient(120deg,#ffd0e1 10%,#f38bb0 90%); -webkit-background-clip:text; background-clip:text; }
.sb-alt { color:#e8c7d6; } .sb-halka { background:radial-gradient(circle at 40% 35%, #5a2c42 0, #3a2030 70%); } .sb-gorsel img { border-color:#3a2030; }
.sb-ip { background:#2a1a23; border-color:#4a2c3b; } .sb-ip .ik { background:radial-gradient(circle at 35% 30%, #4a2a3a 0, #3a2030 70%); }
.sb-ip b { color:#f6dbe8; } .sb-ip span { color:#d9bccb; }
</style>
"""

# her sekmenin kendi başlığı: (stüdyo, başlık, açıklama, görsel, rozet, [(ikon, başlık, metin) × 3])
SEKMELER = {
    "sis_foto": ("Şiş Stüdyosu", "Fotoğraftan tarif", "Örgü fotoğrafını yükle; Loopify ilmekleri tek tek tanıyıp şemasını ve tarifini senin için oluştursun.",
                 "sis.webp", "Yapay zekâ destekli", None),
    "sis_cizim": ("Şiş Stüdyosu", "Örgü deseni çiz", "Düz ve ters ilmeklerden kendi dokunu kare kare çiz, örgü olarak nasıl duracağını anında gör.",
                  "sis_desen.webp", "Kendi desenin",
                  [("🖌️", "Kare kare çiz", "Her kareyi düz ya da ters ilmek olarak, istersen renkli işaretle."),
                   ("🪞", "Yansıt", "Sağı ya da üstü yansıtarak simetrik desen kur."),
                   ("⬇️", "Tarifini al", "Önizlemeyi, şemayı ve tarifi indir.")]),
    "sis_renkli": ("Şiş Stüdyosu", "Renkli şema", "Renkli motifini çiz ya da bir fotoğrafı şemaya dönüştür; örgü olarak nasıl duracağını anında gör.",
                   "sis_renkli.webp", "Anında önizleme",
                   [("🎨", "Az renkle başla", "2–5 renk hem örmesi hem okuması en kolay olanıdır."),
                    ("📷", "Fotoğrafı dönüştür", "Görsel seç, renk sayısını belirle; şema hazır."),
                    ("📝", "Talimatı indir", "Her sıranın renk sırası tek bir dosyada.")]),
    "sis_rehber": ("Şiş Stüdyosu", "Şişte nasıl örülür?", "İlmek başlatmadan kapatmaya, haraşodan sepet örgüye kadar her tekniği adım adım çizimle öğren.",
                   "sis_rehber.webp", "Adım adım",
                   [("🧶", "İpi doğru tut", "Düz ilmekte ip arkada, ters ilmekte önde durur."),
                    ("🔢", "İlmekleri say", "Her sıranın sonunda ilmek sayısını kontrol et."),
                    ("🐢", "Acele etme", "Eşit gerginlik hızdan daha önemlidir.")]),
    "tig_rehber": ("Tığ Stüdyosu", "Tığda nasıl örülür?", "Zincirden çubuğa, sihirli halkadan azaltmaya temel tığ ilmeklerini halkaları sayarak öğren.",
                   "tig_rehber.webp", "Adım adım",
                   [("🪝", "Tığı rahat tut", "Tığı kalem gibi tut, ipi diğer elinle hafifçe ger."),
                    ("🔢", "Halkaları say", "Her adımda tığın üzerindeki halka sayısına bak."),
                    ("🌀", "Gevşek başla", "Zincirleri sıkı çekme; ilk sıra zorlaşır.")]),
    "tig_sema": ("Tığ Stüdyosu", "Şemadan tarif", "Sembollü tığ şemasını yükle; Loopify sembolleri okuyup ilmekleri saysın ve tur tur tarif çıkarsın.",
                 "tig.webp", "Yapay zekâ destekli",
                 [("📄", "Şema net olsun", "Bütün semboller görünsün, bulanık olmasın."),
                  ("📐", "Düz çek", "Sayfayı tam üstten, eğmeden fotoğrafla."),
                  ("🔍", "Sonucu kontrol et", "Kaçan sembol varsa algılama eşiğini düşür.")]),
    "tig_renkli": ("Tığ Stüdyosu", "Renkli şema", "Renkli motifini çiz; sık iğneyle turla ya da gidiş-dönüş örüldüğünde nasıl görüneceğini anında gör.",
                   "tig_renkli.webp", "Anında önizleme",
                   [("🎨", "Az renkle başla", "2–5 renk hem örmesi hem okuması en kolay olanıdır."),
                    ("🔄", "Tur mu, gidiş-dönüş mü?", "Önizleme türünü değiştirip farkı gör."),
                    ("📝", "Talimatı indir", "Her turun renk sırası tek bir dosyada.")]),
    "tig_amigurumi": ("Tığ Stüdyosu", "Amigurumi", "Hazır oyuncaklardan birini seç ya da kendi modelini tasarla; 3 boyutlu döndür, tur tur örülüşünü izle.",
                      "tig_amigurumi.webp", "3D önizleme",
                      [("🧸", "Model seç", "Soldaki listeden bir oyuncağa tıkla."),
                       ("▶️", "Turları izle", "Oynat ile model tur tur örülsün."),
                       ("🧩", "Kendin tasarla", "'Kendi modelim' ile parçaları birleştir.")]),
    "kv_rehber": ("Kanaviçe Stüdyosu", "Kanaviçe nasıl işlenir?", "Şemayı okumaktan tek çarpıya, sıra hâlinde çarpıdan kontura kadar numaralı noktalarla öğren.",
                  "kanavice_rehber.webp", "Adım adım",
                  [("🧵", "2 kat iplik", "14 ct Aida için mulineyi ayırıp 2 kat kullan."),
                   ("🎯", "Ortadan başla", "Kumaşı ikiye, sonra dörde katlayıp ortasını bul."),
                   ("↘️", "Hep aynı yön", "Üstteki iplikler hep aynı yöne baksın.")]),
    "kv_desen": ("Kanaviçe Stüdyosu", "Hazır desenler", "Hazır kanaviçe desenlerinden birini seç, şemasını indir ya da çizimde kendine göre değiştir.",
                 "kanavice_desen.webp", "12 hazır desen",
                 [("🔍", "Büyüt ve incele", "Desene tıklayıp kumaş ve şema hâlini gör."),
                  ("✏️", "Kendine göre değiştir", "'Düzenle' ile deseni Desen çiz sekmesine al, renklerle oyna."),
                  ("⬇️", "Şemayı indir", "Şema ve renk listesi PNG olarak iner.")]),
    "kv_cizim": ("Kanaviçe Stüdyosu", "Kanaviçe deseni çiz", "Aida kumaşında kare kare çarpı at; şema görünümüne geç ve iplik listesiyle birlikte indir.",
                 "capraz.webp", "Kendi desenin",
                 [("🪞", "Aynayı kullan", "Simetrik desenlerin yarısını çiz, gerisi kendiliğinden gelsin."),
                  ("▦", "Şema görünümü", "Her renk bir sembolle gösterilir."),
                  ("💾", "Kendiliğinden saklanır", "Çizimin tarayıcında kalır.")]),
    "nk_rehber": ("Nakış Stüdyosu", "Nakış nasıl işlenir?", "Sap işinden Fransız düğümüne 12 temel nakış iğnesini numaralı noktalarla adım adım öğren.",
                  "nakis_rehber.webp", "Adım adım",
                  [("🪡", "Kısa iplik kullan", "Kol boyundan uzun iplik dolaşır ve yıpranır."),
                   ("⭕", "Kasnağı ger", "Kumaş davul gibi gergin olsun."),
                   ("✏️", "Önce deseni aktar", "Deseni silinebilir kalemle kumaşa çiz.")]),
    "nk_desen": ("Nakış Stüdyosu", "Hazır desenler", "Papatyadan dağ manzarasına hazır desenleri incele, aktarım desenini indir ya da kasnakta değiştir.",
                 "nakis_desen.webp", "12 hazır desen",
                 [("🔍", "İncele", "Desene tıklayıp aktarım çizgisini gör."),
                  ("🧵", "İplik listesi", "Hangi renkten ne kadar gerektiğini öğren."),
                  ("✏️", "Düzenle", "Deseni Desen çiz sekmesindeki kasnağa al ve değiştir.")]),
    "nk_cizim": ("Nakış Stüdyosu", "Nakış deseni çiz", "Kasnaktaki kumaşa temel nakış iğneleriyle çiz; her iğne gerçek iplik gibi görünür.",
                 "nakis.webp", "Kendi desenin",
                 [("〰️", "Çizgi iğneleri", "Sap, zincir ve gerisingeri için sürükle."),
                  ("🌼", "Tek iğneler", "Papatya ve düğüm için tıklayıp sürükle."),
                  ("🎨", "Dolgular", "Saten ve uzun-kısa için alanın çevresini çiz.")]),
}
_YUMAK = ('<svg viewBox="0 0 40 28"><circle cx="13" cy="15" r="10" fill="#f38bb0"/><path d="M5 12q8 -4 16 2M5 17q8 -4 16 2M8 8q6 -2 11 2" stroke="#fff" '
          'stroke-width="1.6" fill="none" opacity=".7"/><path d="M22 18l15 -14" stroke="#c98b5a" stroke-width="2.4" stroke-linecap="round"/></svg>')


def sekme_basligi(anahtar):
    studyo, baslik, alt, gorsel, rozet, ipuclari = SEKMELER[anahtar]
    hedef = f"sb-{anahtar}"
    h = ('<div class="sb"><div class="sb-yazi">'
         f'<span class="sb-cip"><i>♥</i>{t(studyo)}{_YUMAK}</span>'
         f'<div class="sb-baslik">{t(baslik)}</div><div class="sb-alt">{t(alt)}</div>'
         f'<a class="sb-dugme" href="#{hedef}" target="_self">{t("Başla")} <span>→</span></a></div>'
         f'<div class="sb-gorsel"><div class="sb-halka"></div><img src="{resim(gorsel)}" alt="">'
         '<span class="sb-k k1">♥</span><span class="sb-k k2">♥</span><span class="sb-k k3">♡</span>'
         f'<div class="sb-rozet">💗 {t(rozet)}</div></div>'
         '<svg class="sb-dalga" viewBox="0 0 1000 40" preserveAspectRatio="none"><path d="M0 22 C 90 4, 170 36, 260 20 S 430 4, 520 22 S 700 38, 790 20 S 900 8, 930 18" '
         'stroke="#f0a3bf" stroke-width="2.2" stroke-dasharray="7 8" fill="none"/>'
         '<path d="M962 14c-4-8-16-6-15 3c1 7 15 14 15 14s14-7 15-14c1-9-11-11-15-3z" fill="none" stroke="#e0598b" stroke-width="2"/></svg></div>')
    if ipuclari:
        h += '<div class="sb-ipuclari">' + "".join(
            f'<div class="sb-ip"><div class="ik">{ik}</div><b>{t(b)}</b><span>{t(m)}</span></div>' for ik, b, m in ipuclari) + "</div>"
    _html(h + f'<div id="{hedef}"></div>')



BILESEN_CSS = """
<style>
.stApp { color:#7a2e50; }
.stApp [data-testid="stMarkdownContainer"] { color:#7a2e50; }
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * { color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; opacity:1 !important; font-weight:800 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color:#a0577a !important; -webkit-text-fill-color:#a0577a !important; opacity:1 !important; }
[data-testid="stTooltipIcon"] svg, [data-testid="stTooltipHoverTarget"] svg { stroke:#e0598b !important; color:#e0598b !important; opacity:.8; }
/* radyo düğmeleri */
[data-testid="stRadio"] [role="radiogroup"] label { opacity:1 !important; }
[data-testid="stRadio"] [role="radiogroup"] label p, [data-testid="stRadio"] [role="radiogroup"] label [data-testid="stMarkdownContainer"] {
  color:#c2457a !important; -webkit-text-fill-color:#c2457a !important; opacity:1 !important; font-weight:700 !important; }
[data-testid="stRadio"] [role="radiogroup"] label > div > div:has(> div:empty) { background:#fff !important; border:2px solid #f0a3bf !important; }
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) > div > div:has(> div:empty) { background:#e0598b !important; border-color:#e0598b !important; }
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) > div > div:has(> div:empty) > div { background:#fff !important; }
/* onay kutusu ve anahtar */
[data-testid="stCheckbox"] label p, [data-testid="stCheckbox"] label [data-testid="stMarkdownContainer"] { color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; opacity:1 !important; font-weight:700 !important; }
[data-testid="stCheckbox"] label > div:not(:has(input)):not([data-testid]):not(:has(> div:empty)) { background:#fff !important; border-color:#f0a3bf !important; }
[data-testid="stCheckbox"] label:has(input:checked) > div:not(:has(input)):not([data-testid]):not(:has(> div:empty)) { background:#e0598b !important; border-color:#e0598b !important; }
/* anahtar (toggle): ray + yuvarlak düğme */
[data-testid="stCheckbox"] label > div:has(> div:empty):not(:has(input)) {
  width:40px !important; min-width:40px !important; height:22px !important; padding:0 3px !important; margin-top:0 !important; box-sizing:border-box !important;
  border-radius:999px !important; background:#f6d6e2 !important; border:1.5px solid #f0a3bf !important; display:flex !important; align-items:center !important; }
[data-testid="stCheckbox"] label > div:has(> div:empty):not(:has(input)) > div {
  width:15px !important; min-width:15px !important; height:15px !important; border-radius:50% !important; background:#fff !important;
  box-shadow:0 1px 3px rgba(122,46,80,.35) !important; transform:translateX(0) !important; transition:transform .15s ease !important; }
[data-testid="stCheckbox"] label:has(input:checked) > div:has(> div:empty):not(:has(input)) { background:#e0598b !important; border-color:#e0598b !important; }
[data-testid="stCheckbox"] label:has(input:checked) > div:has(> div:empty):not(:has(input)) > div { transform:translateX(16px) !important; }
/* açılır liste */
[data-baseweb="select"] > div { background:#fff !important; border:1.5px solid #f6c3d6 !important; border-radius:14px !important; box-shadow:0 4px 12px rgba(224,89,139,.08); }
[data-baseweb="select"] > div:hover { border-color:#e0598b !important; }
[data-baseweb="select"] div, [data-baseweb="select"] span, [data-baseweb="select"] input { color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; font-weight:700; }
[data-baseweb="select"] svg { fill:#e0598b !important; color:#e0598b !important; }
[data-baseweb="popover"] ul[role="listbox"], [data-baseweb="popover"] [data-baseweb="menu"] { background:#fff !important; border:1.5px solid #f6c3d6 !important; border-radius:14px !important; padding:6px !important; }
[data-baseweb="popover"] [role="option"] { background:#fff !important; color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; border-radius:10px !important; font-weight:700; }
[data-baseweb="popover"] [role="option"] * { color:inherit !important; -webkit-text-fill-color:inherit !important; }
[data-baseweb="popover"] [role="option"]:hover, [data-baseweb="popover"] [role="option"][aria-selected="true"] {
  background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
/* açılır bölüm (expander) */
[data-testid="stExpander"] details { background:#fff !important; border:1.5px solid #f6c3d6 !important; border-radius:16px !important; overflow:hidden; }
[data-testid="stExpander"] summary { border-radius:14px; transition:background .15s; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color:#c2457a !important; -webkit-text-fill-color:#c2457a !important; font-weight:800 !important; opacity:1 !important; }
[data-testid="stExpander"] summary:hover { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; }
[data-testid="stExpander"] summary:hover, [data-testid="stExpander"] summary:hover * { color:#fff !important; -webkit-text-fill-color:#fff !important; }
[data-testid="stExpander"] summary svg { fill:currentColor !important; }
/* kaydırıcı */
[data-testid="stSliderThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] { color:#c2457a !important; -webkit-text-fill-color:#c2457a !important; font-weight:800 !important; opacity:1 !important; }
[data-baseweb="slider"] [role="slider"] { background:#e0598b !important; box-shadow:0 0 0 5px rgba(224,89,139,.2) !important; }
/* yazı alanları */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"] { background:#fff !important; border-color:#f6c3d6 !important; }
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input, [data-testid="stTextArea"] textarea { background:#fff !important; color:#7a2e50 !important; -webkit-text-fill-color:#7a2e50 !important; }
[data-testid="stNumberInput"] button { background:#fff !important; color:#e0598b !important; }
[data-testid="stNumberInput"] button:hover { background:#e0598b !important; color:#fff !important; }
/* düğmeler */
.stButton > button, .stDownloadButton > button, [data-testid="stFileUploader"] button, [data-testid="stBaseButton-secondary"] {
  background:#fff !important; color:#e0598b !important; -webkit-text-fill-color:#e0598b !important; border:1.5px solid #f6c3d6 !important; }
.stButton > button *, .stDownloadButton > button *, [data-testid="stFileUploader"] button * { color:inherit !important; -webkit-text-fill-color:inherit !important; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFileUploader"] button:hover, [data-testid="stBaseButton-secondary"]:hover,
[data-testid="stBaseButton-primary"], .stButton > button[kind="primary"] {
  background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important; -webkit-text-fill-color:#fff !important; border-color:transparent !important; }
.stButton > button:disabled, .stDownloadButton > button:disabled { background:#f7e6ed !important; color:#c98aa6 !important; -webkit-text-fill-color:#c98aa6 !important; border-color:#f1d3df !important; }
/* dosya yükleme alanı, ölçüler, uyarılar */
[data-testid="stFileUploaderDropzone"] { background:rgba(255,255,255,.85) !important; }
[data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] *, [data-testid="stFileUploaderFile"] * { color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color:#b03f6c !important; -webkit-text-fill-color:#b03f6c !important; }
</style>
"""

BILESEN_KOYU_CSS = """
<style>
.stApp, .stApp [data-testid="stMarkdownContainer"] { color:#f0dbe6; }
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, [data-testid="stCheckbox"] label p { color:#ffc2d8 !important; -webkit-text-fill-color:#ffc2d8 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color:#d9a9bf !important; -webkit-text-fill-color:#d9a9bf !important; }
[data-testid="stCheckbox"] label > div:has(> div:empty):not(:has(input)) { background:#3a2430 !important; border-color:#7a3f5c !important; }
[data-testid="stCheckbox"] label:has(input:checked) > div:has(> div:empty):not(:has(input)) { background:#e0598b !important; border-color:#e0598b !important; }
[data-testid="stCheckbox"] label > div:not(:has(input)):not([data-testid]):not(:has(> div:empty)) { background:#2a1a23 !important; border-color:#7a3f5c !important; }
[data-testid="stCheckbox"] label:has(input:checked) > div:not(:has(input)):not([data-testid]):not(:has(> div:empty)) { background:#e0598b !important; border-color:#e0598b !important; }
[data-testid="stRadio"] [role="radiogroup"] label p { color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; }
[data-testid="stRadio"] [role="radiogroup"] label:not(:has(input:checked)) > div > div:has(> div:empty) { background:#2a1a23 !important; border-color:#7a3f5c !important; }
[data-baseweb="select"] > div { background:#211419 !important; border-color:#5a3346 !important; }
[data-baseweb="select"] div, [data-baseweb="select"] span, [data-baseweb="select"] input { color:#ffc2d8 !important; -webkit-text-fill-color:#ffc2d8 !important; }
[data-baseweb="popover"] ul[role="listbox"], [data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] [role="option"] { background:#2a1a23 !important; border-color:#5a3346 !important; color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; }
[data-baseweb="popover"] [role="option"]:hover, [data-baseweb="popover"] [role="option"][aria-selected="true"] { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
[data-testid="stExpander"] details { background:#2a1922 !important; border-color:#5a3346 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; }
[data-testid="stExpander"] summary:hover, [data-testid="stExpander"] summary:hover * { color:#fff !important; -webkit-text-fill-color:#fff !important; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input, [data-testid="stTextArea"] textarea {
  background:#211419 !important; color:#f0dbe6 !important; -webkit-text-fill-color:#f0dbe6 !important; border-color:#5a3346 !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stFileUploader"] button, [data-testid="stBaseButton-secondary"] { background:#2a1a23 !important; color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; border-color:#5a3346 !important; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFileUploader"] button:hover, [data-testid="stBaseButton-primary"] { background:linear-gradient(135deg,#f38bb0,#e0598b) !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
[data-testid="stFileUploaderDropzone"] { background:#241820 !important; }
[data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] * { color:#ffc2d8 !important; -webkit-text-fill-color:#ffc2d8 !important; }
.st-key-tercihler [role="radiogroup"] { background:rgba(42,26,35,.85) !important; border-color:#5a3346 !important; }
.st-key-tercihler [role="radiogroup"] label p { color:#ff9cc0 !important; -webkit-text-fill-color:#ff9cc0 !important; }
.st-key-tercihler [role="radiogroup"] label:hover p, .st-key-tercihler [role="radiogroup"] label:has(input:checked) p { color:#fff !important; -webkit-text-fill-color:#fff !important; }
</style>
"""


def stil_yukle():
    koyu = D.tema() == "koyu"
    # bileşen renkleri, Streamlit'in kendi teması (açık/koyu) ne olursa olsun Loopify temasına göre zorlanır
    _html(CSS + STUDYO_CSS + TARIF_CSS + TIG_CSS + (BILESEN_KOYU_CSS if koyu else BILESEN_CSS) + TERCIH_CSS + SEKME_CSS
          + (KOYU_CSS + SEKME_KOYU_CSS + BILESEN_KOYU_CSS if koyu else ""))


# ------------------------------------------------------------------ parçalar
def menu():
    return [("ana", t("Ana sayfa")), ("sis", t("Şiş ile örgü")), ("tig", t("Tığ ile örgü")), ("kanavice", t("Kanaviçe")), ("nakis", t("Nakış"))]


def _link(sayfa, sinif, icerik):
    return f'<a class="lp-a {sinif}" href="?sayfa={sayfa}&dil={D.dil()}&tema={D.tema()}" target="_self">{icerik}</a>'


def tercihler():
    """Sağ üstte dil (TR/EN) ve tema (açık/koyu) seçicileri."""
    with st.container(key="tercihler"):
        _, c1, c2 = st.columns([10, 1, 1])
        c1.radio("Dil / Language", ["tr", "en"], format_func=lambda x: "TR" if x == "tr" else "EN",
                 horizontal=True, label_visibility="collapsed", key="dil")
        c2.radio("Tema / Theme", ["acik", "koyu"], format_func=lambda x: t("☀️ Açık") if x == "acik" else t("🌙 Koyu"),
                 horizontal=True, label_visibility="collapsed", key="tema")


def nav(aktif="ana"):
    tercihler()
    linkler = "".join(_link(k, "aktif" if k == aktif else "", ad) for k, ad in menu())
    _html('<div class="lp-nav">'
          + _link("ana", "lp-marka", f'<img src="{resim("ikon.webp")}" alt=""><span>Loopify</span>')
          + f'<div class="lp-linkler">{linkler}</div>'
          + _link("sis", "lp-cta", t("🧶 Hemen başla"))
          + "</div>")


def ana_sayfa():
    nav("ana")
    hero = (
        '<section class="lp-hero"><div class="lp-sol">'
        f'<div class="lp-rozet">{t("Gör. Ör. Yarat.")} <span class="kalp">♥</span></div>'
        f'<div class="lp-baslik">{t("Örgü yardımcın,<br><span class=\"lp-parla\">yapay zekâ</span> ile")}</div>'
        f'<div class="lp-alt">{t("Ördüğün parçanın fotoğrafını yükle; Loopify düz ve ters ilmekleri okuyup kolay takip edilen bir şemaya ve satır satır tarife çevirsin.")}</div>'
        '<div class="lp-cta-sat">' + _link("sis", "lp-buton", f'🧶 {t("Hemen başla")} <span class="ok">→</span>')
        + f'<div class="lp-not">{OK_SVG}{t("tarifin anında hazır!")}</div></div>'
        '</div><div class="lp-sag"><div class="lp-hale"></div>'
        f'<div class="lp-blob"><img src="{resim("hero.webp")}" alt=""></div>'
        f'<div class="lp-cip c1"><img src="{resim("duz.png")}" alt="">{t("düz ilmek")}</div>'
        f'<div class="lp-cip c2"><img src="{resim("ters.png")}" alt="">{t("ters ilmek")}</div>'
        f'<div class="lp-cip c3"><span class="tik">✓</span>{t("Şema hazır")}</div>'
        '<span class="lp-yildiz y1">✦</span><span class="lp-yildiz y2">✦</span><span class="lp-yildiz y3">✦</span><span class="lp-yildiz y4">✦</span>'
        '</div>' + IP_SVG + '</section>')

    def kart(sayfa, img, baslik, metin, aktif=True):
        ic = f'<img src="{resim(img)}" alt=""><div class="kb">{t(baslik)}</div><div class="km">{t(metin)}</div>'
        if aktif:
            return _link(sayfa, "lp-kart", ic + f'<span class="ko">{t("Başla →")}</span>')
        return f'<div class="lp-kart pasif"><span class="yakinda">{t("YAKINDA")}</span>{ic}<span class="ko">{t("Çok yakında")}</span></div>'

    def bolum(ust, bas):
        return f'<div class="lp-bolum"><div class="ust">{t(ust)}</div><div class="bas">{t(bas)}</div></div>'

    kartlar = (bolum("ne örüyorsun?", "Tekniğini seç") + '<div class="lp-kartlar">'
               + kart("sis", "sis.webp", "Şiş ile örgü", "Fotoğraftan şema ve tarif çıkar, kendi desenini çiz.")
               + kart("tig", "tig.webp", "Tığ ile örgü", "Tığ şemasını tarife çevir, amigurumileri 3D tasarla ve incele.")
               + kart("kanavice", "capraz.webp", "Kanaviçe", "Çarpı işi desenini kumaşta çiz ya da hazır desenlerden seç.")
               + kart("nakis", "nakis.webp", "Nakış", "Temel nakış iğneleriyle kasnakta çiz ya da hazır desen seç.")
               + "</div>")

    def adim(ik, no, b, m):
        return f'<div class="lp-adim"><div class="no">{ik}<span>{no}</span></div><div class="ab">{t(b)}</div><div class="am">{t(m)}</div></div>'

    adimlar_ = (bolum("üç adımda", "Nasıl çalışır?") + '<div class="lp-adimlar">'
                + adim("📷", 1, "Fotoğrafını yükle", "Örgünü dik ve net çek, uygulamada kırp ve yönünü ayarla.")
                + adim("✨", 2, "İlmekler okunsun", "Yapay zekâ her ilmeği bulur ve düz mü ters mi olduğunu ayırır.")
                + adim("🧶", 3, "Şemanı al, ör", "Şemayı tıklayarak düzelt, tarifini ve görselini indir.")
                + "</div>")

    def oz(ik, b, m):
        return f'<div class="lp-oz">{IKONLAR[ik]}<div class="ob">{t(b)}</div><div class="om">{t(m)}</div></div>'

    neden = (bolum("neden biz?", "Neden Loopify?") + '<div class="lp-neden">'
             + oz("yildiz", "Yapay zekâ ile tanıma", "Düz ve ters ilmekleri otomatik bulur.")
             + oz("simsek", "Adım adım tarif", "Okunan örgüden satır satır tarif çıkarır.")
             + oz("kalp", "Her seviyeye uygun", "Yeni başlayan da usta da kolayca kullanır.")
             + oz("filiz", "Daha çok örgü, az uğraş", "Şema çizmekle değil, örmekle uğraş.")
             + "</div>")

    bant = ('<div class="lp-alt-bant">'
            f'<img src="{resim("logo_acik.webp")}" alt="Loopify">'
            f'<div class="yazi"><b>{t("İlhamını örgüye dönüştür.")}</b>'
            f'<p>{t("Beğendiğin bir örgünün fotoğrafını çek, Loopify ilmek ilmek şemasını çıkarsın. Gerisi senin şişlerinde.")}</p>'
            + _link("sis", "lp-buton", f'{t("Hemen dene")} <span class="ok">→</span>') + '</div></div>'
            f'<div class="lp-dipnot">{t("Loopify · el örgüsü için yapay zekâ destekli şema ve tarif çıkarma ♥")}</div>')

    for h in (hero, kartlar, adimlar_, neden, bant):
        _html(h)


# ------------------------------------------------------------------ stüdyo parçaları
def studyo_basligi(baslik="Örgü Desen Stüdyosu", alt="Örgü fotoğrafını yapay zekâ ile ayrıntılı bir şemaya ve tarife dönüştür.",
                   gorsel="sis.webp", rozet=True):
    _html('<div class="st-head">'
          f'<img src="{resim(gorsel)}" alt="">'
          f'<div><div class="t">{t(baslik)}</div><div class="s">{t(alt)}</div></div>'
          + (f'<div class="st-ai"><i></i>{t("Yapay zekâ destekli")}</div>' if rozet else "") + '</div>')


def adimlar(aktif):
    adlar = [t("Fotoğraf yükle"), t("Hazırla ve kırp"), t("Şema ve tarif")]
    h = '<div class="st-adimlar">'
    for i, ad in enumerate(adlar, 1):
        durum = "bitti" if i < aktif else ("simdi" if i == aktif else "")
        if i > 1:
            h += '<div class="st-cizgi"></div>'
        h += f'<div class="st-adim {durum}"><b>{"✓" if i < aktif else i}</b>{ad}</div>'
    return h + "</div>"


def kart_basligi(ikon, baslik, metin=""):
    return (f'<div class="st-kb"><div class="ik">{ikon}</div><div><div class="b">{baslik}</div>'
            + (f'<div class="m">{metin}</div>' if metin else "") + "</div></div>")


def yukleme_basligi():
    return (kart_basligi("☁️", t("Örgü fotoğrafını yükle"), t("Görseli aşağıdaki alana sürükleyip bırak ya da dosyalarından seç."))
            + '<div class="st-bicim"><span>JPG</span><span>JPEG</span><span>PNG</span></div>')


def ipuclari():
    def ip(e, b, m):
        return f'<div class="st-ipucu"><div class="e">{e}</div><div><b>{t(b)}</b><span>{t(m)}</span></div></div>'
    return ('<div class="st-ipuclari">'
            + ip("📐", "Dik çek", "Örgüyü düz bir yüzeye ser, telefonu tam üstünden tut.")
            + ip("🔍", "Yakın ve net", "İlmekler tek tek seçilebilsin; bulanık fotoğraf hatayı artırır.")
            + ip("💡", "Düz ışık", "Gün ışığı en iyisidir; sert gölge ve flaştan kaçın.")
            + "</div>")


def dosya_bilgisi(ad, kb):
    return f'<div class="st-dosya"><b>{ad}</b> <span class="ok">{t("✓ hazırlandı")}</span><br><span>{t("{kb} KB · şema aşağıda", kb=kb)}</span></div>'


def istatistikler(sira, ilmek, oran, okunamayan, etiketler=None):
    e = etiketler or [t("Toplam sıra"), t("Toplam ilmek"), t("Okunan hücre oranı"), t("Okunamayan ilmek")]

    def k(sinif, ik, v, l):
        return f'<div class="st-sayi {sinif}"><div class="ik">{ik}</div><div><div class="v">{v}</div><div class="l">{l}</div></div></div>'
    return ('<div class="st-sayilar">' + k("", "↕️", sira, e[0]) + k("mor", "🧶", ilmek, e[1])
            + k("krem", "🎯", oran, e[2]) + k("", "❔", okunamayan, e[3]) + "</div>")


def foto_lejant():
    return (f'<div class="st-lejant"><span><i style="background:#ff69b4"></i>{t("Düz ilmek")}</span>'
            f'<span><i style="background:#1e90ff"></i>{t("Ters ilmek")}</span></div>')


def sema_lejant():
    return (f'<div class="st-lejant"><span><img src="{resim("duz.png")}">{t("Düz")}</span>'
            f'<span><img src="{resim("ters.png")}">{t("Ters")}</span>'
            f'<span><i style="background:#ffe680"></i>{t("Okunamadı (?)")}</span><span><i style="background:#d6ecff"></i>{t("Simetriden tahmin")}</span></div>')


def tarif_cipleri(ad, yontem, sira, sutun):
    def c(k, v):
        return f'<div class="st-cip"><small>{k}</small><b>{v}</b></div>'
    return ('<div class="st-cipler">' + c(t("Desen adı"), ad) + c(t("Örme yöntemi"), yontem) + c(t("Sıra"), sira)
            + c(t("Sıradaki ilmek"), sutun) + "</div>")


def aktar_kutusu(ikon, baslik, metin):
    return f'<div class="st-exp"><div class="ik">{ikon}</div><div><b>{baslik}</b><span>{metin}</span></div></div>'


def tarif_html(metin):
    """tarif.tarif_metni() çıktısını (Türkçe ya da İngilizce, düzenlenmiş olabilir) okunaklı kartlara çevirir."""
    import html as _h
    import re
    d_img, t_img = resim("duz.png"), resim("ters.png")
    satir_tr = re.compile(r"^\s*(\d+)\.\s*sıra\s*\((ön yüz|arka yüz)\)\s*:\s*(.*?)\s*(?:\[(\d+)\s*ilmek\])?\s*$", re.I)
    satir_en = re.compile(r"^\s*(?:Row|Rnd)\s*(\d+)\s*\((RS|WS)\)\s*:\s*(.*?)\s*(?:\[(\d+)\s*sts?\])?\s*$", re.I)
    ust, yon, satirlar, serbest = "", [], [], []
    for ln in metin.splitlines():
        s = ln.strip()
        if (not s or set(s) <= {"="} or s.upper() in ("ÖRGÜ TARİFİ", "KNITTING PATTERN")
                or s.startswith(("Kısaltmalar", "Abbreviations"))):
            continue
        if s.startswith(("Boyut:", "Size:")):
            ust = s.split(":", 1)[1].strip()
            continue
        m = satir_tr.match(ln) or satir_en.match(ln)
        if m:
            no, taraf, govde, say = m.groups()
            arka = taraf.lower() in ("arka yüz", "ws")
            parca = ""
            for p in [x.strip() for x in govde.split(",") if x.strip()]:
                pm = re.match(r"^(\d+)\s*([dtkp?])$", p, re.I)
                if pm:
                    n, k = pm.groups()
                    k = k.lower()
                    if k in ("d", "k"):
                        parca += f'<span class="tr-a d"><img src="{d_img}">{t("{n} düz", n=n)}</span>'
                    elif k in ("t", "p"):
                        parca += f'<span class="tr-a t"><img src="{t_img}">{t("{n} ters", n=n)}</span>'
                    else:
                        parca += f'<span class="tr-a q">{t("{n} okunamadı", n=n)}</span>'
                else:
                    parca += f'<span class="tr-a q">{_h.escape(p)}</span>'
            satirlar.append(f'<div class="tr-sira {"arka" if arka else ""}"><div class="tr-no">{no}</div>'
                            f'<div class="tr-taraf">{t("arka yüz") if arka else t("ön yüz")}</div>'
                            f'<div class="tr-adimlar">{parca}</div>'
                            + (f'<div class="tr-say">{t("{n} ilmek", n=say)}</div>' if say else "") + "</div>")
        elif satirlar:
            serbest.append(_h.escape(s))
        else:
            yon.append(_h.escape(s))
    h = ('<div class="tr-kutu"><div class="tr-ust"><div class="bas">' + (t("Boyut: {x}", x=_h.escape(ust)) if ust else t("Tarif")) + "</div>"
         f'<span class="tr-kisa"><img src="{d_img}">{t("d = düz ilmek")}</span>'
         f'<span class="tr-kisa"><img src="{t_img}">{t("t = ters ilmek")}</span>'
         f'<span class="tr-kisa"><i>?</i>{t("okunamayan ilmek")}</span></div>')
    if yon:
        h += '<div class="tr-yon"><span>🧭</span><div>' + "<br>".join(yon) + "</div></div>"
    h += '<div class="tr-liste">' + "".join(satirlar) + "</div>"
    if serbest:
        h += '<div class="tr-serbest">' + "<br>".join(serbest) + "</div>"
    return h + "</div>"


# ------------------------------------------------------------------ tığ
def tig_sayim_html(sayim, siniflar):
    h = '<div class="tg-sayim">'
    for a, (ad, kis, renk) in siniflar.items():
        if sayim.get(a):
            h += f'<div class="tg-s"><i style="background:{renk}"></i><div><b>{sayim[a]}</b><span>{ad} <small>({kis})</small></span></div></div>'
    return h + "</div>"


def tig_model_yok_html(yol):
    return (f'<div class="tg-bos"><b>{t("Şema okuyucu modeli henüz hazır değil")}</b>'
            f'{t("Model dosyası bulunamadı:")} <code>{yol}</code><br>{t("Önce")} <code>python egit_tig.py</code> '
            f'{t("ile modeli eğit; eğitim bitince bu sayfa kendiliğinden çalışır.")}</div>')
