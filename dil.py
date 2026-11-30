"""Loopify dil (TR/EN) ve tema (açık/koyu) tercihleri.

Kullanım:  from dil import t        t("Analiz ayarları")  ->  "Analysis settings" (İngilizce seçiliyse)
Metinler Türkçe yazılır; İngilizce karşılığı aşağıdaki EN sözlüğünden gelir (yoksa Türkçe kalır).
Değişken içeren metinler:  t("{n} hücre düzeltildi", n=5)
"""
import streamlit as st


def baslat():
    """Dil ve temayı adres çubuğundan (?dil=en&tema=koyu) ya da oturumdan okur; ikisini eşitler."""
    qp = st.query_params
    if "dil" not in st.session_state:
        st.session_state["dil"] = qp.get("dil", "tr") if qp.get("dil", "tr") in ("tr", "en") else "tr"
    if "tema" not in st.session_state:
        st.session_state["tema"] = qp.get("tema", "acik") if qp.get("tema", "acik") in ("acik", "koyu") else "acik"
    if qp.get("dil") != st.session_state["dil"]:
        qp["dil"] = st.session_state["dil"]
    if qp.get("tema") != st.session_state["tema"]:
        qp["tema"] = st.session_state["tema"]


def dil():
    return st.session_state.get("dil", "tr")


def tema():
    return st.session_state.get("tema", "acik")


def t(metin, **kw):
    s = EN.get(metin, metin) if dil() == "en" else metin
    return s.format(**kw) if kw else s


EN = {
    # ---- menü / tercihler
    "Ana sayfa": "Home", "Şiş ile örgü": "Knitting", "Tığ ile örgü": "Crochet", "📷 Fotoğraf yükle": "📷 Upload photo",
    "☀️ Açık": "☀️ Light", "🌙 Koyu": "🌙 Dark",
    # ---- ana sayfa
    "Gör. Ör. Yarat.": "See it. Stitch it. Create it.",
    "Örgü yardımcın,<br><span class=\"lp-parla\">yapay zekâ</span> ile": "Your craft companion,<br>powered by <span class=\"lp-parla\">AI</span>",
    "Ördüğün parçanın fotoğrafını yükle; Loopify düz ve ters ilmekleri okuyup kolay takip edilen bir şemaya ve satır satır tarife çevirsin.":
        "Upload a photo of your knitting and Loopify reads every knit and purl stitch, turning it into an easy-to-follow chart and a row-by-row pattern.",
    "Fotoğraf yükle": "Upload a photo", "tarifin anında hazır!": "get your pattern instantly!",
    "düz ilmek": "knit stitch", "ters ilmek": "purl stitch", "Şema hazır": "Chart ready",
    "ne örüyorsun?": "what are you making?", "Tekniğini seç": "Choose your craft",
    "Fotoğraftan şema ve tarif çıkar, kendi desenini çiz.": "Turn photos into charts and patterns, or draw your own.",
    "Tığ şemasını tarife çevir, 3D atölyede ilmek ilmek incele.": "Turn crochet charts into patterns and explore them stitch by stitch in 3D.",
    "Kanaviçe": "Cross-stitch", "Çarpı işi desenlerini şemaya dök.": "Turn cross-stitch designs into charts.",
    "Nakış": "Embroidery", "Nakış motiflerini tanı ve çiz.": "Recognize and draw embroidery motifs.",
    "Başla →": "Start →", "YAKINDA": "SOON", "Çok yakında": "Coming soon",
    "üç adımda": "in three steps", "Nasıl çalışır?": "How it works",
    "Fotoğrafını yükle": "Upload your photo", "Örgünü dik ve net çek, uygulamada kırp ve yönünü ayarla.":
        "Take a straight, sharp photo of your knitting, then crop and rotate it in the app.",
    "İlmekler okunsun": "Let AI read the stitches", "Yapay zekâ her ilmeği bulur ve düz mü ters mi olduğunu ayırır.":
        "The AI finds every stitch and tells knits from purls.",
    "Şemanı al, ör": "Get your chart, start knitting", "Şemayı tıklayarak düzelt, tarifini ve görselini indir.":
        "Fix any cell with a click, then download your chart and pattern.",
    "neden biz?": "why us?", "Neden Loopify?": "Why Loopify?",
    "Yapay zekâ ile tanıma": "AI-powered recognition", "Düz ve ters ilmekleri otomatik bulur.": "Finds knit and purl stitches automatically.",
    "Adım adım tarif": "Step-by-step patterns", "Okunan örgüden satır satır tarif çıkarır.": "Creates row-by-row instructions from your fabric.",
    "Her seviyeye uygun": "For all skill levels", "Yeni başlayan da usta da kolayca kullanır.": "Easy for beginners and experts alike.",
    "Daha çok örgü, az uğraş": "More craft, less effort", "Şema çizmekle değil, örmekle uğraş.": "Spend your time knitting, not drawing charts.",
    "İlhamını örgüye dönüştür.": "Turn inspiration into creation.",
    "Beğendiğin bir örgünün fotoğrafını çek, Loopify ilmek ilmek şemasını çıkarsın. Gerisi senin şişlerinde.":
        "Snap a photo of a piece you love and Loopify maps it stitch by stitch. The rest is up to your needles.",
    "Hemen dene": "Try it now", "Loopify · el örgüsü için yapay zekâ destekli şema ve tarif çıkarma ♥":
        "Loopify · AI-powered charts and patterns for hand knitting ♥",
    # ---- stüdyo
    "Örgü Desen Stüdyosu": "Knitting Pattern Studio",
    "Örgü fotoğrafını yapay zekâ ile ayrıntılı bir şemaya ve tarife dönüştür.": "Turn your knitting photos into detailed patterns with AI.",
    "Yapay zekâ destekli": "AI-powered", "Hazırla ve kırp": "Prepare & crop", "Şema ve tarif": "Chart & pattern",
    "Örgü fotoğrafını yükle": "Upload your knitting photo",
    "Görseli aşağıdaki alana sürükleyip bırak ya da dosyalarından seç.": "Drag and drop your image here or browse files.",
    "Dik çek": "Shoot straight", "Örgüyü düz bir yüzeye ser, telefonu tam üstünden tut.": "Lay the piece flat and hold your phone right above it.",
    "Yakın ve net": "Close and sharp", "İlmekler tek tek seçilebilsin; bulanık fotoğraf hatayı artırır.": "Each stitch should be visible; blur causes errors.",
    "Düz ışık": "Even light", "Gün ışığı en iyisidir; sert gölge ve flaştan kaçın.": "Daylight works best; avoid harsh shadows and flash.",
    "✓ hazırlandı": "✓ ready", "{kb} KB · şema aşağıda": "{kb} KB · chart below",
    "Toplam sıra": "Total rows", "Toplam ilmek": "Total stitches", "Okunan hücre oranı": "Cells read",
    "Okunamayan ilmek": "Unrecognized stitches", "Düz ilmek": "Knit", "Ters ilmek": "Purl", "Düz": "Knit", "Ters": "Purl",
    "Okunamadı (?)": "Unreadable (?)", "Simetriden tahmin": "Filled from symmetry",
    "Desen adı": "Pattern name", "Örme yöntemi": "Method", "Sıra": "Rows", "Sıradaki ilmek": "Stitches per row",
    # ---- tarif görünümü
    "Boyut: {x}": "Size: {x}", "Tarif": "Pattern", "d = düz ilmek": "k = knit", "t = ters ilmek": "p = purl",
    "okunamayan ilmek": "unreadable stitch", "{n} düz": "{n} knit", "{n} ters": "{n} purl", "{n} okunamadı": "{n} unreadable",
    "{n} ilmek": "{n} sts", "ön yüz": "RS", "arka yüz": "WS",
    # ---- tığ
    "Şema okuyucu modeli henüz hazır değil": "The chart reader model is not ready yet",
    "Model dosyası bulunamadı:": "Model file not found:", "Önce": "First run", "ile modeli eğit; eğitim bitince bu sayfa kendiliğinden çalışır.":
        "to train the model; this page will work as soon as training finishes.",
    # ---- app.py: şiş sayfası
    "Analiz ayarları": "Analysis settings", "Varsayılan değerler çoğu fotoğraf için uygundur.": "The defaults work well for most photos.",
    "Algılama hassasiyeti": "Detection sensitivity",
    "Düşük değer daha fazla ilmek bulur ama hata artabilir. Yüksek değer sadece emin olduklarını gösterir.":
        "Lower values find more stitches but may add errors. Higher values show only confident detections.",
    "Deseni simetriden tamamla": "Complete pattern symmetrically",
    "Desen sağ-sol veya üst-alt simetrikse okunamayan hücreleri aynadaki karşılığından doldurur (mavi gösterilir). Simetri yoksa hiçbir şey doldurmaz.":
        "If the pattern is mirrored left-right or top-bottom, unreadable cells are filled from their mirror cell (shown in blue). Nothing is filled if there is no symmetry.",
    "Dairesel örgü": "Circular knitting", "Tüm sıralar sağdan sola yazılır.": "All rows are written right to left.",
    "Gelişmiş ayarlar": "Advanced settings", "Yakın noktaları birleştirme": "Merge nearby points",
    "Birbirine ilmek boyutunun bu oranından daha yakın noktalar tek ilmek sayılır. Aynı ilmeğe birden fazla nokta düşüyorsa (sütun sayısı fazla çıkıyorsa) artır; 0 = kapalı.":
        "Points closer than this fraction of the stitch size count as one stitch. Increase it if one stitch gets several points (too many columns); 0 = off.",
    "Model dosyası (last.pt)": "Model file (last.pt)", "Model giriş boyutu": "Model input size",
    "İlmekler küçükse (ince iplik, uzak çekim) büyük değer dene; sütunlar atlanıyorsa işe yarar.":
        "Try a larger value for small stitches (fine yarn, distant shot); it helps when columns are skipped.",
    "Örgü fotoğrafı": "Knitting photo", "Fotoğrafı hazırla": "Prepare the photo",
    "Örgü dik ve ilk sıra altta olmalı: cetvelle eğimi düzelt, butonlarla çevir/aynala, köşeleri örgünün kenarlarına çek.":
        "The piece should be upright with row 1 at the bottom: straighten it with the ruler, rotate/flip with the buttons and drag the corners to the edges.",
    "✓ Kırp ve işle": "✓ Crop & analyze", "Kırpmadan devam et": "Continue without cropping", "Kırpılamadı: {e}": "Could not crop: {e}",
    "✂️ Kırpmayı ayarla": "✂️ Adjust crop", "🔄 Fotoğrafı değiştir": "🔄 Replace photo",
    "İlmekler tespit ediliyor ve şema oluşturuluyor...": "Detecting stitches and building the chart...", "İşlem başarısız: {e}": "Analysis failed: {e}",
    "Desen simetrik algılandı ({b}); {n} belirsiz hücre tamamlandı.": "Pattern detected as symmetric ({b}); {n} uncertain cells were filled.",
    "Desende güvenilir bir simetri bulunamadı, belirsiz hücreler olduğu gibi bırakıldı.": "No reliable symmetry found; uncertain cells were left as they are.",
    "Sütunlar atlanmış olabilir: fotoğrafta ilmek aralığı yaklaşık {ip} px, tespitlerde ise {w} px. Fotoğrafa göre yaklaşık {bek} sütun beklenirken {c} bulundu. Analiz ayarları > Gelişmiş ayarlar bölümünden model giriş boyutunu 1536'ya çıkarıp tekrar dene.":
        "Columns may have been skipped: the stitch spacing in the photo is about {ip} px but {w} px in the detections. About {bek} columns were expected, {c} were found. Raise the model input size to 1536 under Analysis settings > Advanced settings and try again.",
    "Hücrelerin yarısından fazlası okunamadı; şemanın bu bölgeleri güvenilmez. Daha net, dik ve yakın bir fotoğraf deneyin.":
        "More than half of the cells could not be read, so those areas are unreliable. Try a sharper, straighter, closer photo.",
    "Desen şeması": "Pattern chart",
    "Yanlış hücreye tıkla ya da sürükle. Geri al, başa dön ve yakınlaştırma şemanın üstünde.":
        "Click or drag over wrong cells. Undo, reset and zoom are above the chart.",
    "Fotoğraf analizi": "Photo analysis", "Modelin bulduğu ilmekler fotoğrafın üzerinde işaretlendi.": "Stitches found by the model are marked on the photo.",
    "Tespitler": "Detections", "Orijinal": "Original", "Görünüm": "View",
    "Sıra/sütun sayısı otomatik tahmin edilir; kenarda yarım görünen sıralarda ±1 hata olabilir. Ters ilmekler kaçırılabilir; '?' hücreleri okunamayan yerlerdir. Satır/sütun sayısı hatalıysa şemanın kenarlarındaki + ve − düğmeleriyle düzelt.":
        "Row and column counts are estimated automatically; half-visible edge rows may be off by one. Purl stitches can be missed; '?' cells could not be read. Use the + and − buttons around the chart to fix row/column counts.",
    "Senin örgü tarifin": "Your Knitting Pattern",
    "Düzelttiğin şemadan oluşturuldu. Sıra 1 en alttaki sıradır; metni aşağıdan düzenleyebilirsin. Düzeltilen hücre: {n}":
        "Generated from your corrected chart. Row 1 is the bottom row; you can edit the text below. Corrected cells: {n}",
    "Düz örgü (gidiş-dönüş)": "Flat (back and forth)", "✏️ Tarif metnini düzenle / kopyala": "✏️ Edit / copy pattern text",
    "Dışa aktar": "Export", "Şemanı, desen ızgarasını ve tarifini bilgisayarına indir.": "Download your chart, stitch grid and instructions.",
    "Şema": "Chart", "Simgeli şema görseli (PNG)": "Chart image with symbols (PNG)", "Şemayı indir (PNG)": "Download chart (PNG)",
    "Desen": "Pattern", "K/P ızgarası, düz metin (TXT)": "K/P grid, plain text (TXT)", "Deseni indir (TXT)": "Download pattern (TXT)",
    "Satır satır örme talimatı (TXT)": "Row-by-row instructions (TXT)", "Tarifi indir (TXT)": "Download instructions (TXT)",
    "🎨 Bu şemayı Desen çizimi sekmesinde düzenle": "🎨 Edit this chart in the Pattern drawing tab",
    "Aktarıldı: 'Desen çizimi' sekmesine geçin.": "Sent: switch to the 'Pattern drawing' tab.",
    "Loopify yapay zekâsını geliştirmemize yardım et": "Help Us Improve Loopify AI",
    "Şemayı kontrol ettiysen kaydet: fotoğraf ve düzeltilmiş etiketler modeli yeniden eğitmek için saklanır.":
        "If you checked the chart, save it: the photo and corrected labels are kept to retrain the model.",
    "Şemanın doğru olduğunu kontrol ettim": "I checked that the chart is correct", "Düzeltmeyi gönder": "Submit correction",
    "Kaydedildi: geri_bildirim/images/{kid}.jpg ({e} etiket, {d} hücre düzeltildi, {s} kutu üretildi)":
        "Saved: geri_bildirim/images/{kid}.jpg ({e} labels, {d} cells corrected, {s} boxes generated)",
    "🧶  Fotoğraftan tarif": "🧶  Pattern from photo", "🎨  Desen çizimi": "🎨  Pattern drawing",
    "Çok az ilmek bulundu. Algılama hassasiyetini düşürün veya fotoğrafı yakınlaştırın.":
        "Too few stitches found. Lower the detection sensitivity or use a closer photo.",
    "Seçilen alan çok küçük veya köşeler çaprazlanmış.": "The selected area is too small or the corners are crossed.",
    # ---- app.py: tığ sayfası
    "Tığ Stüdyosu": "Crochet Studio", "Tığ şemasını tarife dönüştür ya da 3 boyutlu atölyede adım adım ör.":
        "Turn crochet charts into patterns, or build step by step in the 3D workshop.",
    "📜  Şemadan tarif": "📜  Pattern from chart", "🧊  3D tığ atölyesi": "🧊  3D crochet workshop",
    "Okuma ayarları": "Reading settings", "Şemanın türünü seç; sıralar ya da turlar buna göre ayrılır.": "Choose the chart type; rows or rounds are split accordingly.",
    "Şema türü": "Chart type", "Düşük değer daha çok sembol bulur ama yanlış bulma artar.": "Lower values find more symbols but may add false detections.",
    "Sıra/tur ayırma": "Row/round spacing",
    "İki sıra/tur arasındaki en küçük uzaklık (sembol boyu cinsinden). Turlar birleşiyorsa düşür, bölünüyorsa artır.":
        "Minimum distance between two rows/rounds (in symbol sizes). Lower it if rounds merge, raise it if they split.",
    "Model dosyası": "Model file", "Tığ şemasını yükle": "Upload your crochet chart",
    "Sembollü bir tığ şeması (diyagram) görseli seç. Örgü fotoğrafı değil, çizilmiş şema olmalı.":
        "Choose a crochet symbol chart (diagram) image. It must be a drawn chart, not a photo of crochet.",
    "Tığ şeması": "Crochet chart", "Semboller okunuyor...": "Reading symbols...", "Şema okunamadı: {e}": "Could not read the chart: {e}",
    "Şemada neredeyse hiç sembol bulunamadı. Algılama hassasiyetini düşür ya da daha net bir şema dene.":
        "Almost no symbols were found. Lower the detection sensitivity or try a sharper chart.",
    "Toplam {tur}": "Total {tur}", "İlmek türü": "Stitch types", "Emin olunamayan": "Low confidence",
    "Okunan semboller": "Detected symbols", "Her sembol türü kendi renginde çerçevelendi.": "Each symbol type is outlined in its own colour.",
    "İlmek sayımı": "Stitch count", "Şemada bulunan ilmeklerin türlerine göre dağılımı.": "Stitches in the chart, grouped by type.",
    "3D örgü önizleme": "3D stitch preview",
    "Şemadan okunan ilmekler iplikten örülmüş gibi gösterilir. Sürükleyerek döndür, tekerlekle yakınlaş, bir ilmeğe tıklayınca türünü ve turunu gör, çift tıklayınca yakından bak.":
        "Stitches read from the chart are shown as if made from yarn. Drag to rotate, scroll to zoom, click a stitch to see its type and round, double-click to look closer.",
    "Şemadan çıkan tarif": "Pattern from the chart",
    "Sıralar/turlar sembollerin konumundan tahmin edildi; şemayla karşılaştırıp gerekirse metni düzenle.":
        "Rows/rounds were estimated from symbol positions; compare with the chart and edit the text if needed.",
    "Tığ tarifi": "Crochet pattern", "İşaretli şemayı, tarifi ve ilmek sayımını indir.": "Download the marked chart, the pattern and the stitch count.",
    "İşaretli şema": "Marked chart", "Renkli çerçeveli görsel (PNG)": "Image with coloured outlines (PNG)", "Görseli indir (PNG)": "Download image (PNG)",
    "Sıra/tur talimatı (TXT)": "Row/round instructions (TXT)", "Türlere göre adetler (CSV)": "Counts by type (CSV)", "Sayımı indir (CSV)": "Download count (CSV)",
    "3D tığ atölyesi": "3D crochet workshop",
    "İlmekleri tek tek ekleyerek 3 boyutlu model ör. Her ilmek modele eklenir, geri alınca silinir.":
        "Build a 3D model stitch by stitch. Each stitch is added to the model and removed when you undo.",
    "Soldan bir model seç: gerçek amigurumi turlarından örülmüş 3D halini döndür, yakınlaştır, tur tur örülüşünü izle ve tarifini oku.":
        "Pick a model on the left: rotate and zoom its 3D version built from real amigurumi rounds, watch it grow round by round and read its pattern.",
    "🧸 Amigurumi stüdyosu": "🧸 Amigurumi studio",
    "Hazır modellerden birini seç ya da 'Kendi modelim' sekmesinde parçaları birleştirerek kendi oyuncağını tasarla. Döndür, yakınlaştır, tur tur örülüşünü izle ve tarifini oku.":
        "Pick a ready-made model, or design your own toy in the 'My design' tab by combining parts. Rotate, zoom, watch it grow round by round and read its pattern.",
    "❤️ Kalp (rehberli)": "❤️ Heart (guided)", "🎨 Kendi modelini yap": "🎨 Make your own",
    "Bu bölümün içeriği şimdilik yalnızca Türkçe.": "This section is currently available in Turkish only.",
    "sıra": "rows", "tur": "rounds",
    # amigurumi ve kanaviçe
    "Amigurumi": "Amigurumi", "🧸  Amigurumi": "🧸  Amigurumi",
    "Tığ şemasını tarife dönüştür ya da amigurumi oyuncakları 3 boyutlu tasarlayıp tur tur incele.":
        "Turn crochet charts into patterns, or design amigurumi toys in 3D and explore them round by round.",
    "Tığ şemasını tarife çevir, amigurumileri 3D tasarla ve incele.": "Turn crochet charts into patterns and design amigurumi in 3D.",
    "Çarpı işi desenini kumaşta çiz ya da hazır desenlerden seç.": "Draw cross-stitch designs on fabric or pick a ready-made pattern.",
    "Kanaviçe Stüdyosu": "Cross-stitch Studio",
    "Aida kumaşı üstünde çarpı işi desenini ilmek ilmek çiz ya da hazır bir deseni seçip kendine göre değiştir.":
        "Draw your cross-stitch design stitch by stitch on Aida fabric, or pick a ready-made pattern and make it your own.",
    "✏️  Çizim": "✏️  Drawing", "🖼️  Hazır desenler": "🖼️  Ready-made patterns",
    "Kanaviçe çizimi": "Cross-stitch drawing", "Hazır desenler": "Ready-made patterns",
    "Renk seç, kumaşa sürükleyerek çarpı at. Ayna ile simetrik desen çiz, şema görünümüne geç ve iplik listesiyle birlikte indir. Çizimin tarayıcında saklanır.":
        "Pick a colour and drag across the fabric to stitch. Use mirror mode for symmetric designs, switch to chart view and download it with the thread list. Your drawing is kept in your browser.",
    "Bir desene tıklayıp büyük hâlini ve şemasını gör. 'Çizimde aç' deyince desen Çizim sekmesindeki kumaşa yerleşir; orada istediğin gibi değiştirebilirsin.":
        "Click a pattern to see it large with its chart. 'Open in editor' places it on the fabric in the Drawing tab, where you can change it as you like.",
    "Nakış": "Embroidery", "Nakış Stüdyosu": "Embroidery Studio", "Nakış çizimi": "Embroidery drawing",
    "Temel nakış iğneleriyle kasnakta çiz ya da hazır desen seç.": "Draw in a hoop with basic embroidery stitches or pick a ready-made pattern.",
    "Kasnaktaki kumaşa sap işi, zincir, papatya, Fransız düğümü ve saten dolgu gibi temel nakış iğneleriyle çiz ya da hazır bir desenden başla.":
        "Draw on hooped fabric with basic stitches such as stem, chain, lazy daisy, French knot and satin, or start from a ready-made pattern.",
    "Bir iğne türü ve iplik rengi seç, kasnağın içine çiz. Çizgi iğnelerinde sürükle, tek iğnelerde tıklayıp sürükleyerek boyut ver, dolgu iğnelerinde alanın çevresini çiz. Her iğnenin nasıl yapıldığı altta yazar.":
        "Pick a stitch and a thread colour and draw inside the hoop. Drag for line stitches, click and drag to size single stitches, and draw around an area for fill stitches. How each stitch is worked is shown below.",
    "Bir desene tıklayıp büyük hâlini, aktarım çizgisini ve iplik listesini gör. 'Kasnakta aç' deyince desen Çizim sekmesindeki kasnağa yerleşir.":
        "Click a pattern to see it large with its transfer lines and thread list. 'Open in hoop' places it in the hoop on the Drawing tab.",
    "📖  İğne rehberi": "📖  Stitch guide",
    '📖  Nasıl örülür?': '📖  How-to',
    '📖  Nasıl işlenir?': '📖  How-to',
    '📷  Fotoğraftan tarif': '📷  Pattern from photo',
    '✏️  Desen çiz': '✏️  Design',
    '🎨  Renkli şema': '🎨  Colour chart',
    'Örgü deseni çiz': 'Design a knitting pattern',
    'Şişte nasıl örülür?': 'How to knit',
    'Tığda nasıl örülür?': 'How to crochet',
    'Kanaviçe nasıl işlenir?': 'How to cross-stitch',
    'Kanaviçe deseni çiz': 'Design a cross-stitch pattern',
    'Nakış nasıl işlenir?': 'How to embroider',
    'Nakış deseni çiz': 'Design an embroidery',
    "'Düzenle' ile deseni Desen çiz sekmesine al, renklerle oyna.": "Use 'Edit' to move it to the Design tab and play with the colours.",
    'Düzenle': 'Edit',
    'Deseni Desen çiz sekmesindeki kasnağa al ve değiştir.': 'Move the design into the hoop on the Design tab and change it.',
    '🧶 Hemen başla': '🧶 Get started',
    'Hemen başla': 'Get started',
    'Şiş Stüdyosu': 'Knitting Studio',
    'Fotoğraftan tarif': 'Pattern from a photo',
    'Örgü fotoğrafını yükle; Loopify ilmekleri tek tek tanıyıp şemasını ve tarifini senin için oluştursun.': 'Upload a photo of your knitting and Loopify will recognise each stitch and build the chart and pattern for you.',
    'Desen çizimi': 'Pattern drawing',
    'Düz ve ters ilmeklerden kendi dokunu kare kare çiz, örgü olarak nasıl duracağını anında gör.': 'Draw your own texture square by square from knits and purls and see instantly how it will look knitted.',
    'Kendi desenin': 'Your own design',
    'Kare kare çiz': 'Draw square by square',
    'Her kareyi düz ya da ters ilmek olarak, istersen renkli işaretle.': 'Mark each square as a knit or purl, in colour if you like.',
    'Yansıt': 'Mirror',
    'Sağı ya da üstü yansıtarak simetrik desen kur.': 'Mirror the right or top half to build symmetric designs.',
    'Tarifini al': 'Get your pattern',
    'Önizlemeyi, şemayı ve tarifi indir.': 'Download the preview, chart and written pattern.',
    'Renkli şema': 'Colour chart',
    'Renkli motifini çiz ya da bir fotoğrafı şemaya dönüştür; örgü olarak nasıl duracağını anında gör.': 'Draw a colourwork motif or turn a photo into a chart and see instantly how it will look knitted.',
    'Anında önizleme': 'Instant preview',
    'Az renkle başla': 'Start with few colours',
    '2–5 renk hem örmesi hem okuması en kolay olanıdır.': '2–5 colours are the easiest to knit and to read.',
    'Fotoğrafı dönüştür': 'Convert a photo',
    'Görsel seç, renk sayısını belirle; şema hazır.': 'Pick an image, choose the number of colours — chart done.',
    'Talimatı indir': 'Download the guide',
    'Her sıranın renk sırası tek bir dosyada.': 'The colour order of every row in one file.',
    'Düz ve ters nasıl örülür?': 'How to knit & purl',
    'İlmek başlatmadan kapatmaya, haraşodan sepet örgüye kadar her tekniği adım adım çizimle öğren.': 'Learn every technique step by step in pictures, from casting on to binding off, from garter to basket weave.',
    'Adım adım': 'Step by step',
    'İpi doğru tut': 'Hold the yarn right',
    'Düz ilmekte ip arkada, ters ilmekte önde durur.': 'The yarn is at the back for knit and in front for purl.',
    'İlmekleri say': 'Count your stitches',
    'Her sıranın sonunda ilmek sayısını kontrol et.': 'Check your stitch count at the end of every row.',
    'Acele etme': 'Take your time',
    'Eşit gerginlik hızdan daha önemlidir.': 'Even tension matters more than speed.',
    'İlmek rehberi': 'Stitch guide',
    'Zincirden çubuğa, sihirli halkadan azaltmaya temel tığ ilmeklerini halkaları sayarak öğren.': 'Learn the basic crochet stitches — chain to double, magic ring to decrease — by counting the loops on your hook.',
    'Tığı rahat tut': 'Hold the hook loosely',
    'Tığı kalem gibi tut, ipi diğer elinle hafifçe ger.': 'Hold the hook like a pencil and tension the yarn gently with the other hand.',
    'Halkaları say': 'Count the loops',
    'Her adımda tığın üzerindeki halka sayısına bak.': 'Check how many loops are on the hook at every step.',
    'Gevşek başla': 'Start loose',
    'Zincirleri sıkı çekme; ilk sıra zorlaşır.': "Don't make the chains tight or the first row gets hard.",
    'Şemadan tarif': 'Pattern from a chart',
    'Sembollü tığ şemasını yükle; Loopify sembolleri okuyup ilmekleri saysın ve tur tur tarif çıkarsın.': 'Upload a symbol crochet chart; Loopify reads the symbols, counts the stitches and writes a round-by-round pattern.',
    'Şema net olsun': 'Use a clear chart',
    'Bütün semboller görünsün, bulanık olmasın.': 'All symbols should be visible and sharp.',
    'Düz çek': 'Shoot straight',
    'Sayfayı tam üstten, eğmeden fotoğrafla.': 'Photograph the page from directly above, without tilting.',
    'Sonucu kontrol et': 'Check the result',
    'Kaçan sembol varsa algılama eşiğini düşür.': 'If symbols are missed, lower the detection threshold.',
    'Renkli motifini çiz; sık iğneyle turla ya da gidiş-dönüş örüldüğünde nasıl görüneceğini anında gör.': 'Draw a colourwork motif and see instantly how it looks in single crochet, in the round or back and forth.',
    'Tur mu, gidiş-dönüş mü?': 'Round or back & forth?',
    'Önizleme türünü değiştirip farkı gör.': 'Switch the preview type to see the difference.',
    'Her turun renk sırası tek bir dosyada.': 'The colour order of every round in one file.',
    'Hazır oyuncaklardan birini seç ya da kendi modelini tasarla; 3 boyutlu döndür, tur tur örülüşünü izle.': 'Pick a ready-made toy or design your own; rotate it in 3D and watch it being crocheted round by round.',
    '3D önizleme': '3D preview',
    'Model seç': 'Pick a model',
    'Soldaki listeden bir oyuncağa tıkla.': 'Click a toy in the list on the left.',
    'Turları izle': 'Watch the rounds',
    'Oynat ile model tur tur örülsün.': 'Press play to build the model round by round.',
    'Kendin tasarla': 'Design your own',
    "'Kendi modelim' ile parçaları birleştir.": "Combine parts in 'My model'.",
    'Şemayı okumaktan tek çarpıya, sıra hâlinde çarpıdan kontura kadar numaralı noktalarla öğren.': 'Learn with numbered points: reading a chart, single crosses, rows of crosses and outlines.',
    '2 kat iplik': '2 strands',
    '14 ct Aida için mulineyi ayırıp 2 kat kullan.': 'Split the floss and stitch with 2 strands on 14 ct Aida.',
    'Ortadan başla': 'Start in the middle',
    'Kumaşı ikiye, sonra dörde katlayıp ortasını bul.': 'Fold the fabric in half twice to find the centre.',
    'Hep aynı yön': 'Same direction',
    'Üstteki iplikler hep aynı yöne baksın.': 'Keep all top stitches facing the same way.',
    'Hazır kanaviçe desenlerinden birini seç, şemasını indir ya da çizimde kendine göre değiştir.': 'Pick a ready-made cross-stitch pattern, download its chart or change it in the editor.',
    '12 hazır desen': '12 patterns',
    'Büyüt ve incele': 'Zoom in',
    'Desene tıklayıp kumaş ve şema hâlini gör.': 'Click a pattern to see it on fabric and as a chart.',
    'Kendine göre değiştir': 'Make it yours',
    "'Çizimde aç' ile renklerle oyna.": "Use 'Open in editor' to play with the colours.",
    'Şemayı indir': 'Download the chart',
    'Şema ve renk listesi PNG olarak iner.': 'The chart and colour key download as a PNG.',
    'Aida kumaşında kare kare çarpı at; şema görünümüne geç ve iplik listesiyle birlikte indir.': 'Stitch crosses square by square on Aida, switch to chart view and download it with the thread list.',
    'Aynayı kullan': 'Use the mirror',
    'Simetrik desenlerin yarısını çiz, gerisi kendiliğinden gelsin.': 'Draw half of a symmetric design and the rest appears automatically.',
    'Şema görünümü': 'Chart view',
    'Her renk bir sembolle gösterilir.': 'Each colour is shown with a symbol.',
    'Kendiliğinden saklanır': 'Saved automatically',
    'Çizimin tarayıcında kalır.': 'Your drawing stays in your browser.',
    'Sap işinden Fransız düğümüne 12 temel nakış iğnesini numaralı noktalarla adım adım öğren.': 'Learn 12 basic embroidery stitches, from stem stitch to French knot, step by step with numbered points.',
    'Kısa iplik kullan': 'Use short lengths',
    'Kol boyundan uzun iplik dolaşır ve yıpranır.': 'Thread longer than your arm tangles and frays.',
    'Kasnağı ger': 'Keep the hoop taut',
    'Kumaş davul gibi gergin olsun.': 'The fabric should be tight as a drum.',
    'Önce deseni aktar': 'Transfer the design first',
    'Deseni silinebilir kalemle kumaşa çiz.': 'Draw the design on the fabric with an erasable pen.',
    'Papatyadan dağ manzarasına hazır desenleri incele, aktarım desenini indir ya da kasnakta değiştir.': 'Browse ready-made designs from daisies to mountains, download the transfer pattern or change it in the hoop.',
    'İncele': 'Explore',
    'Desene tıklayıp aktarım çizgisini gör.': 'Click a design to see its transfer lines.',
    'İplik listesi': 'Thread list',
    'Hangi renkten ne kadar gerektiğini öğren.': 'See how much of each colour you need.',
    'Kasnakta aç': 'Open in hoop',
    'Deseni çizim ekranında değiştir.': 'Change the design in the drawing view.',
    'Kasnaktaki kumaşa temel nakış iğneleriyle çiz; her iğne gerçek iplik gibi görünür.': 'Draw in the hoop with basic embroidery stitches; each one looks like real thread.',
    'Çizgi iğneleri': 'Line stitches',
    'Sap, zincir ve gerisingeri için sürükle.': 'Drag for stem, chain and backstitch.',
    'Tek iğneler': 'Single stitches',
    'Papatya ve düğüm için tıklayıp sürükle.': 'Click and drag for lazy daisies and knots.',
    'Dolgular': 'Fills',
    'Saten ve uzun-kısa için alanın çevresini çiz.': 'Draw around the area for satin and long & short.',
    'Başla': 'Start',
    'Hazır nakış desenleri': 'Ready-made embroidery patterns',
    "🖼️  Renkli şema": "🖼️  Colour chart", "Renkli şema stüdyosu": "Colour chart studio",
    "Renkli bir motifi kare kare çiz, bir fotoğrafı ya da yazıyı şemaya dönüştür. Aynı şemayı örgü, tığla turla ve tığla gidiş-dönüş ilmekleriyle anında önizle; sıra sıra renk talimatını indir. Şema şiş ve tığ sayfalarında ortaktır.":
        "Draw a colourwork motif square by square, or turn a photo or text into a chart. Preview the same chart instantly as knit, crochet in the round and crochet back & forth, and download a row-by-row colour guide. The chart is shared between the knitting and crochet pages.",
    "📖  Düz ve ters nasıl örülür?": "📖  How to knit & purl", "Şişte temel teknikler": "Knitting basics",
    "İlmek başlatmadan düz ve ters ilmeğe, bunlarla yapılan örgü dokularına ve ilmek kapatmaya kadar her adımı çizimle izle.":
        "Follow every step in pictures, from casting on to knit and purl, the textures they make, and binding off.",
    "📖  İlmek rehberi": "📖  Stitch guide", "Tığ ilmekleri nasıl yapılır?": "How to crochet the basic stitches",
    "Zincir, sık iğne, yarım çubuk, çubuk, sihirli halka, artırma ve azaltmayı tığdaki halkaları sayarak adım adım öğren. Her ilmeğin şema sembolü de sağ üstte.":
        "Learn chain, single crochet, half double, double, magic ring, increase and decrease step by step by counting the loops on your hook. Each stitch’s chart symbol is shown top right.",
    "📖  Nasıl yapılır?": "📖  How to", "Kanaviçe nasıl yapılır?": "How to cross-stitch",
    "Şemayı okumaktan tek çarpıya, sıra hâlinde çarpıya, yarım ve ¾ çarpıya ve kontur işlemeye kadar numaralı noktalarla adım adım öğren.":
        "Learn step by step with numbered points: reading a chart, single crosses, rows of crosses, half and ¾ crosses, and backstitch outlines.", "İğne rehberi": "Stitch guide",
    "Soldan bir iğne seç; numaralı noktalarla adım adım nasıl işlendiğini izle. Pembe noktada iğne arkadan öne çıkar, beyaz noktada önden arkaya girer. 'Bu iğneyle çiz' deyince o iğne Çizim sekmesinde seçilir.":
        "Pick a stitch on the left and follow it step by step with numbered points. At a pink point the needle comes up to the front; at a white point it goes down to the back. 'Draw with this stitch' selects it in the Drawing tab.",
}
