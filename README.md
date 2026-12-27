# İleri Gömülü Sistemler – Laboratuvar 7

**Öğrenci:** Berkay Derin – 2510140024  
**Ders:** İleri Gömülü Sistemler (Dr. Murat Sürücü)  
**Kart:** Raspberry Pi 4 Model B  
**Araçlar:** Raspberry Pi OS Lite 64-bit, Python 3, ONNX Runtime  

Lab 7'de hazır bir görüntü sınıflandırma modeli (MobileNetV2, ONNX) Raspberry Pi'de çalıştırılır, çıkarım süresi ölçülür ve ön işlemenin sonuca etkisi denenir. Çıktılar `lab7/olcum/` altına yazılır.

| Görev | Dosya | Kayıt |
|---|---|---|
| 1. En az 5 görüntüyü sınıflandırma | `lab7/goruntu_siniflandir.py` | `olcum/g1_siniflandirma.txt` |
| 2. 100 tekrarla süre; 1, 2 ve 4 iş parçacığı | `lab7/sure_olc.py` | `olcum/g2_sure.txt`, `olcum/g2_sureler.csv` |
| 3. Normalizasyonu kaldırma, kanal sırasını ters çevirme | `lab7/on_isleme_deneyi.py` | `olcum/g3_on_isleme.txt` |
| 4. Benzetici ile `cikarim.py` | `lab7/sensor_dene.sh`, `lab7/sensor/` | `olcum/g4_benzetici.txt` |

## Sonuçlar

Raspberry Pi ölçümleri henüz alınmadı; alındığında bu bölüme eklenecek.

## Çalıştırma

Raspberry Pi'de:

```
git clone https://github.com/berkayderin/ileri-gomulu-lab7-2510140024.git
cd ileri-gomulu-lab7-2510140024
python3 -m venv --system-site-packages ~/yz
source ~/yz/bin/activate
pip install -r gereksinimler.txt
./lab7/calistir.sh
```

`calistir.sh` modeli bir kez indirir (~14 MB) ve dört görevi sırayla çalıştırır. Görevler tek tek de çalıştırılabilir, örneğin `python lab7/sure_olc.py`.

## Dosyalar

- `lab7/goruntu_siniflandir.py`: ön işleme, oturum açma, softmax ve ilk 3 sınıf
- `lab7/sure_olc.py`: ısınma ayrı; ortalama, medyan, p95, en büyük; sıcaklık ve `get_throttled`
- `lab7/on_isleme_deneyi.py`: aynı görüntüyü doğru ve bozuk ön işlemeyle karşılaştırır
- `lab7/sensor/`: final şablonundan değiştirilmeden alınan `cikarim.py`, `ozellik.py`, `protokol.py`, `sim_esp32.py` ve örnek model (sentetik veriyle eğitilmiş)

## Görseller

`lab7/resimler/` altındaki fotoğraflar Wikimedia Commons'tan alındı ve 960 piksel genişliğe küçültülmüş sürümleri kullanıldı.

| Dosya | Kaynak | Yazar | Lisans |
|---|---|---|---|
| `cay.jpg` | [Turkish Tea.jpg](https://commons.wikimedia.org/wiki/File:Turkish_Tea.jpg) | Travel-Turkey | CC BY 2.0 |
| `kedi.jpg` | [Cat November 2010-1a.jpg](https://commons.wikimedia.org/wiki/File:Cat_November_2010-1a.jpg) | Alvesgaspar | CC BY-SA 3.0 |
| `klavye.jpg` | [Computer keyboard.jpg](https://commons.wikimedia.org/wiki/File:Computer_keyboard.jpg) | Joe lope | CC BY-SA 4.0 |
| `muz.jpg` | [Bananas on black background 02.jpg](https://commons.wikimedia.org/wiki/File:Bananas_on_black_background_02.jpg) | Krzysztof Golik | CC BY-SA 4.0 |
| `okul_otobusu.jpg` | [Thomas School Bus Bus.jpg](https://commons.wikimedia.org/wiki/File:Thomas_School_Bus_Bus.jpg) | Joedamadman | CC BY-SA 3.0 |
| `samoyed.jpg` | [Samojed00.jpg](https://commons.wikimedia.org/wiki/File:Samojed00.jpg) | Pleple2000 | CC BY-SA 3.0 |

---

Not: Kod yazarken yapay zekâdan yardım alınmıştır.
