"""
Lab 7, görev 3: ön işleme eğitimdekinden farklı olursa ne olur?

Aynı görüntü modele dört biçimde verilir:
  doğru             : / 255, ortalama ve standart sapma, RGB
  normalizasyon yok : yalnızca / 255
  BGR               : kanal sırası ters, normalizasyon var
  ikisi birden      : kanal sırası ters ve normalizasyon yok

Kullanım:  python on_isleme_deneyi.py
"""
import os

import numpy as np
from PIL import Image

from goruntu_siniflandir import ORT, SS, etiketleri_oku, olasiliklar, on_isle, oturum_ac, resimleri_bul


def on_isle_bozuk(resim, normalizasyon: bool, bgr: bool) -> np.ndarray:
    x = np.asarray(resim.convert("RGB").resize((224, 224)), dtype=np.float32) / 255.0
    if bgr:
        x = x[:, :, ::-1]
    if normalizasyon:
        x = (x - ORT) / SS
    return x.transpose(2, 0, 1)[None, :].astype(np.float32)


def main():
    etiketler = etiketleri_oku()
    oturum = oturum_ac()
    for yol in resimleri_bul():
        resim = Image.open(yol)
        denemeler = {
            "doğru": on_isle(resim),
            "normalizasyon yok": on_isle_bozuk(resim, normalizasyon=False, bgr=False),
            "BGR": on_isle_bozuk(resim, normalizasyon=True, bgr=True),
            "ikisi birden": on_isle_bozuk(resim, normalizasyon=False, bgr=True),
        }
        print(f"\n{os.path.basename(yol)}")
        ilk_sinif = None
        for ad, x in denemeler.items():
            p = olasiliklar(oturum, x)
            k = int(p.argmax())
            if ilk_sinif is None:
                ilk_sinif = k                       # doğru ön işlemenin tahmini
            print(f"  {ad:<18} {p[k]:.3f}  {etiketler[k].split(',')[0]:<24} "
                  f"doğru ön işlemedeki sınıfın olasılığı: {p[ilk_sinif]:.3f}{'' if k == ilk_sinif else '   <- sınıf değişti'}")


if __name__ == "__main__":
    main()
