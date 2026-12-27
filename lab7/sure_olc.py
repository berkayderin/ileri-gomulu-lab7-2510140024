"""
Lab 7, görev 2: çıkarım süresi. 1, 2 ve 4 iş parçacığıyla 100'er tekrar.

İlk çalıştırma (ısınma) ayrı yazılır, istatistiğe katılmaz. Raspberry Pi'de her
ölçümden önce ve sonra sıcaklık ile vcgencmd get_throttled değeri de kaydedilir.

Kullanım:  python sure_olc.py --cikti olcum/sureler.csv
"""
import argparse
import csv
import os
import platform
import subprocess
import time

import numpy as np
import onnxruntime as ort
from PIL import Image

from goruntu_siniflandir import oturum_ac, on_isle, resimleri_bul


def vcgencmd(*arg) -> str:
    """Raspberry Pi'ye özgü komut; başka bilgisayarda '-' döner"""
    try:
        return subprocess.run(["vcgencmd", *arg], capture_output=True, text=True).stdout.strip().split("=")[-1] or "-"
    except FileNotFoundError:
        return "-"


def dosyadan(yol, varsayilan="-") -> str:
    try:
        with open(yol, encoding="utf-8") as f:
            return f.read().strip("\0\n ")
    except OSError:
        return varsayilan


def kosullari_yaz():
    surum = [s.split("=", 1)[1].strip('"') for s in dosyadan("/etc/os-release").splitlines()
             if s.startswith("PRETTY_NAME=")]
    bellek = dosyadan("/proc/meminfo").splitlines()[0]
    print("kart        :", dosyadan("/proc/device-tree/model", platform.machine()))
    print("bellek      :", bellek)
    print("sistem      :", surum[0] if surum else platform.platform(), "| çekirdek", platform.release())
    print("python      :", platform.python_version(), "| onnxruntime", ort.__version__, "| numpy", np.__version__)


def olc(is_, tekrar) -> np.ndarray:
    """is_ fonksiyonunu tekrar kez çalıştırır, süreleri ms olarak döndürür"""
    s = []
    for _ in range(tekrar):
        t0 = time.perf_counter()
        is_()
        s.append((time.perf_counter() - t0) * 1000)
    return np.array(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tekrar", type=int, default=100)
    ap.add_argument("--is-parcacigi", type=int, nargs="+", default=[1, 2, 4])
    ap.add_argument("--cikti", help="her tekrarın süresi bu CSV'ye yazılır")
    a = ap.parse_args()

    kosullari_yaz()
    yol = resimleri_bul()[0]
    resim = Image.open(yol)
    resim.load()                                    # dosya okuma süreye karışmasın
    print(f"görüntü     : {os.path.basename(yol)} {resim.size} | tekrar: {a.tekrar}\n")

    s = olc(lambda: on_isle(resim), a.tekrar)
    print(f"ön işleme: medyan {np.median(s):.1f} ms, p95 {np.percentile(s, 95):.1f} ms\n")
    x = on_isle(resim)

    satirlar = []
    print("iş parç. |   ilk | ortalama | medyan |   p95 | en büyük | sıcaklık önce -> sonra | throttled")
    for n in a.is_parcacigi:
        oturum = oturum_ac(n)
        giris = oturum.get_inputs()[0].name
        once = vcgencmd("measure_temp")
        ilk = olc(lambda: oturum.run(None, {giris: x}), 1)[0]          # ısınma
        s = olc(lambda: oturum.run(None, {giris: x}), a.tekrar)
        print(f"{n:8d} | {ilk:5.1f} | {s.mean():8.1f} | {np.median(s):6.1f} | {np.percentile(s, 95):5.1f} | "
              f"{s.max():8.1f} | {once:>9} -> {vcgencmd('measure_temp'):<9} | {vcgencmd('get_throttled')}")
        satirlar += [(n, i + 1, f"{v:.3f}") for i, v in enumerate(s)]

    if a.cikti:
        with open(a.cikti, "w", newline="") as f:
            yaz = csv.writer(f)
            yaz.writerow(["is_parcacigi", "tekrar", "sure_ms"])
            yaz.writerows(satirlar)


if __name__ == "__main__":
    main()
