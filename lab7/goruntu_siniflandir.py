"""
Lab 7, görev 1: hazır MobileNetV2 modeliyle görüntü sınıflandırma.

Final şablonundaki goruntu_siniflandir.py temel alındı. Ön işleme, oturum açma
ve softmax ayrı fonksiyonlardır; sure_olc.py ve on_isleme_deneyi.py de bunları kullanır.

Kullanım:
  python goruntu_siniflandir.py                      # resimler/ klasöründeki hepsi
  python goruntu_siniflandir.py --resim kopek.jpg
"""
import argparse
import glob
import os

import numpy as np
import onnxruntime as ort
from PIL import Image

KLASOR = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(KLASOR, "model", "mobilenetv2-12.onnx")
ETIKET = os.path.join(KLASOR, "model", "synset.txt")

# ImageNet eğitim kümesinin kanal başına (R, G, B) ortalaması ve standart sapması
ORT = np.array([0.485, 0.456, 0.406], dtype=np.float32)
SS = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def on_isle(resim: Image.Image) -> np.ndarray:
    """RGB görüntü -> (1, 3, 224, 224), eğitimdekiyle aynı normalizasyon"""
    x = np.asarray(resim.convert("RGB").resize((224, 224)), dtype=np.float32) / 255.0
    x = (x - ORT) / SS
    return x.transpose(2, 0, 1)[None, :]            # HWC -> CHW, başa toplu boyutu


def oturum_ac(is_parcacigi: int = 0) -> ort.InferenceSession:
    """is_parcacigi = 0: ONNX Runtime kendi seçer (bütün çekirdekler)"""
    ayar = ort.SessionOptions()
    ayar.intra_op_num_threads = is_parcacigi
    return ort.InferenceSession(MODEL, ayar, providers=["CPUExecutionProvider"])


def olasiliklar(oturum: ort.InferenceSession, x: np.ndarray) -> np.ndarray:
    """Modeli çalıştırır; 1000 ham skoru toplamı 1 olan olasılıklara çevirir (softmax)"""
    skor = oturum.run(None, {oturum.get_inputs()[0].name: x})[0][0]
    p = np.exp(skor - skor.max())                   # max çıkarılır: üstel taşmasın
    return p / p.sum()


def etiketleri_oku() -> list:
    with open(ETIKET, encoding="utf-8") as f:
        return [s.strip().split(" ", 1)[1] for s in f]


def resimleri_bul() -> list:
    return sorted(glob.glob(os.path.join(KLASOR, "resimler", "*.jpg")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resim", nargs="+", help="verilmezse resimler/*.jpg")
    a = ap.parse_args()

    etiketler = etiketleri_oku()
    oturum = oturum_ac()
    g, c = oturum.get_inputs()[0], oturum.get_outputs()[0]
    print(f"giriş: {g.name} {g.shape} {g.type}   çıkış: {c.name} {c.shape}")

    for yol in a.resim or resimleri_bul():
        p = olasiliklar(oturum, on_isle(Image.open(yol)))
        print(f"\n{os.path.basename(yol)}")
        for k in p.argsort()[::-1][:3]:
            print(f"  {p[k]:.3f}  {etiketler[k]}")


if __name__ == "__main__":
    main()
