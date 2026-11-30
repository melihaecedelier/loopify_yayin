"""Kullanıcının düzelttiği şemadan YOLO etiketi üretir ve geri_bildirim/ klasörüne kaydeder.

Klasör yapısı (YOLO'ya doğrudan verilebilir):
  geri_bildirim/images/<id>.jpg      fotoğraf
  geri_bildirim/labels/<id>.txt      "sınıf cx cy w h" (0-1 arası normalize)
  geri_bildirim/meta/<id>.json       düzeltme sayısı/oranı, model, ayarlar
  geri_bildirim/kayitlar.csv         her kayıt için özet satırı (modelin gelişimini izlemek için)
"""
import csv
import json
import time
from pathlib import Path

import numpy as np

UNKNOWN = -1


def etiket_uret(res, xywh_kept, g_edit, knit_id, purl_id, off=(0, 0, 0, 0), duzgun=False):
    """g_edit: 0=düz, 1=ters, -1=belirsiz (kullanıcının onayladığı ızgara).
    Hücrede model tespiti varsa onun kutusu, yoksa kafes merkezinden üretilen kutu kullanılır.
    döner: [(sınıf_id, cx, cy, w, h), ...] piksel cinsinden, ve kaç kutunun üretildiği."""
    det = res["det"]
    ri, ci, used, confs = det["ri"], det["ci"], det["used"], det["confs"]
    row_c, col_c, deg = res["row_c"], res["col_c"], res["angle"]
    bw, bh = float(np.median(xywh_kept[:, 2])), float(np.median(xywh_kept[:, 3]))
    best = {}
    for i in np.where(used)[0]:
        key = (int(ri[i]), int(ci[i]))
        if key not in best or confs[i] > confs[best[key]]:
            best[key] = i
    t = np.deg2rad(deg)
    labels, sentetik = [], 0
    R, C = g_edit.shape
    ust, alt, sol, sag = off                                      # kullanıcının kenarlara eklediği/sildiği sıra-sütun
    row_c, col_c = np.asarray(row_c, float), np.asarray(col_c, float)

    def merkez(c, k):                                             # orijinal kafesin dışına taşan indeksleri aralıkla uzat
        n = len(c)
        dp = float(np.mean(np.diff(c))) if n > 1 else 1.0
        return float(c[0] + k * dp) if k < 0 else (float(c[-1] + (k - n + 1) * dp) if k >= n else float(c[k]))
    for r in range(R):
        for c in range(C):
            v = g_edit[r, c]
            if v == UNKNOWN:
                continue
            sinif = knit_id if v == 0 else purl_id
            ro, co = r - ust, c - sol                           # düzenlenmiş hücrenin orijinal ızgaradaki karşılığı
            if (ro, co) in best and not duzgun:
                x, y, w, h = xywh_kept[best[(ro, co)]]
            else:
                xr, yr = merkez(col_c, co), merkez(row_c, ro)                      # döndürülmüş koordinattan orijinale geri
                x = xr * np.cos(t) - yr * np.sin(t)
                y = xr * np.sin(t) + yr * np.cos(t)
                w, h = bw, bh
                if (ro, co) not in best:
                    sentetik += 1
                if duzgun:                                       # tüm kutular kafes hücresi boyunda ve hücre merkezinde: tutarlı etiket
                    lw, lh = 0.94 * float(res["w"]), 0.94 * float(res["h"])
                    w, h = abs(lw * np.cos(t)) + abs(lh * np.sin(t)), abs(lw * np.sin(t)) + abs(lh * np.cos(t))   # eğik kafes hücresini kapsayan YOLO kutusu
            labels.append((sinif, float(x), float(y), float(w), float(h)))
    return labels, sentetik


def kaydet(img, labels, meta, kok="geri_bildirim"):
    kok = Path(kok)
    for alt in ("images", "labels", "meta"):
        (kok / alt).mkdir(parents=True, exist_ok=True)
    kid = time.strftime("%Y%m%d_%H%M%S")
    W, H = img.size
    img.convert("RGB").save(kok / "images" / f"{kid}.jpg", quality=95)
    with open(kok / "labels" / f"{kid}.txt", "w", encoding="utf-8") as f:
        for s, x, y, w, h in labels:
            x0, y0, x1, y1 = max(x - w / 2, 0), max(y - h / 2, 0), min(x + w / 2, W), min(y + h / 2, H)
            if x1 <= x0 or y1 <= y0:
                continue
            f.write(f"{s} {(x0 + x1) / 2 / W:.6f} {(y0 + y1) / 2 / H:.6f} {(x1 - x0) / W:.6f} {(y1 - y0) / H:.6f}\n")
    meta = dict(meta, id=kid, genislik=W, yukseklik=H)
    (kok / "meta" / f"{kid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    yeni = not (kok / "kayitlar.csv").exists()
    with open(kok / "kayitlar.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["id", "model", "hucre", "duzeltilen", "duzeltme_orani", "uretilen_kutu", "imgsz", "conf"])
        w.writerow([kid, meta.get("model", ""), meta["hucre"], meta["duzeltilen"], f"{meta['duzeltme_orani']:.4f}",
                    meta["uretilen_kutu"], meta.get("imgsz", ""), meta.get("conf", "")])
    return kid
