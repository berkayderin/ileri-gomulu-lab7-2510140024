# İleri Gömülü Sistemler – Laboratuvar 7

**Öğrenci:** Berkay Derin – 2510140024  
**Ders:** İleri Gömülü Sistemler (Dr. Murat Sürücü)  
**Kart:** Raspberry Pi 4 Model B Rev 1.2, 4 GB  
**Araçlar:** Raspberry Pi OS Lite 64-bit (Debian 13 trixie), Python 3.13.5, ONNX Runtime 1.32.0, NumPy 2.5.5  
**Tarih:** 27.12.2026

Lab 7'de hazır bir görüntü sınıflandırma modeli (MobileNetV2, ONNX) Raspberry Pi'de çalıştırılır, çıkarım süresi ölçülür ve ön işlemenin sonuca etkisi denenir. Çıktılar `lab7/olcum/` altına yazılır.

| Görev | Dosya | Kayıt |
|---|---|---|
| 1. En az 5 görüntüyü sınıflandırma | `lab7/goruntu_siniflandir.py` | `olcum/g1_siniflandirma.txt` |
| 2. 100 tekrarla süre; 1, 2 ve 4 iş parçacığı | `lab7/sure_olc.py` | `olcum/g2_sure.txt`, `olcum/g2_sureler.csv` |
| 3. Normalizasyonu kaldırma, kanal sırasını ters çevirme | `lab7/on_isleme_deneyi.py` | `olcum/g3_on_isleme.txt` |
| 4. Benzetici ile `cikarim.py` | `lab7/sensor_dene.sh`, `lab7/sensor/` | `olcum/g4_benzetici.txt` |

## Sonuçlar

### 1. Görüntü sınıflandırma

Model girişi `(1, 3, 224, 224)`, çıkışı 1000 ImageNet sınıfının ham skorudur. Kamera kullanılmadı, görüntüler dosyadan okundu.

| Görüntü | En olası sınıf | Olasılık | İkinci sınıf |
|---|---|---|---|
| `samoyed.jpg` | Samoyed | 0,981 | Arctic fox (0,013) |
| `muz.jpg` | banana | 1,000 | – |
| `okul_otobusu.jpg` | school bus | 0,997 | trolleybus (0,002) |
| `kedi.jpg` | tabby cat | 0,524 | tiger cat (0,383) |
| `klavye.jpg` | computer keyboard | 0,478 | notebook (0,244) |
| `cay.jpg` | beer glass (yanlış) | 0,424 | bottlecap (0,135) |

İlk beş görüntü doğru sınıflandı. Kedi ve klavyede olasılık birbirine yakın sınıflara dağıldı. ImageNet'te çay bardağı sınıfı olmadığı için model onu bildiği en yakın sınıfa koydu; model "bilmiyorum" diyemez.

### 2. Çıkarım süresi

Her satır, ısınma çalıştırmasından sonra 100 tekrardır (ms):

| İş parçacığı | İlk (ısınma) | Ortalama | Medyan | p95 | En büyük | Sıcaklık | `get_throttled` |
|---|---|---|---|---|---|---|---|
| 1 | 129,8 | 117,5 | 117,2 | 118,9 | 120,3 | 45,2 → 46,7 °C | 0x0 |
| 2 | 71,3 | 69,2 | 69,0 | 70,2 | 71,4 | 46,7 → 50,6 °C | 0x0 |
| 4 | 53,5 | 48,3 | 48,2 | 49,0 | 50,4 | 49,6 → 53,5 °C | 0x0 |

- **İş parçacığı:** Medyana göre 2 iş parçacığı 1,70 kat, 4 iş parçacığı 2,43 kat hızlandırdı. Kazanç çekirdek sayısıyla orantılı değil; işin bir kısmı paralel yürümüyor ve çekirdekler aynı belleği paylaşıyor.
- **Isınma:** İlk çalıştırma medyandan %3–11 yavaş. Bu yüzden istatistiğe katılmadı.
- **Ön işleme:** Medyan 17,3 ms. 4 iş parçacığında görüntü başına toplam yaklaşık 65,5 ms, yani saniyede yaklaşık 15 görüntü.
- **Koşullar:** Sıcaklık 53,5 °C'yi geçmedi, kısılma veya düşük gerilim görülmedi.

### 3. Ön işleme deneyi

Hücrelerde en olası sınıf ve olasılığı var; kalın olanlarda sınıf değişti.

| Görüntü | Doğru | Normalizasyon yok | Kanal sırası BGR | İkisi birden |
|---|---|---|---|---|
| `samoyed.jpg` | Samoyed 0,981 | Samoyed 0,776 | Samoyed 0,964 | Samoyed 0,928 |
| `muz.jpg` | banana 1,000 | banana 1,000 | banana 0,985 | banana 0,889 |
| `okul_otobusu.jpg` | school bus 0,997 | school bus 0,987 | **trolleybus 0,710** | **streetcar 0,219** |
| `kedi.jpg` | tabby 0,524 | **Egyptian cat 0,906** | **Egyptian cat 0,369** | **Egyptian cat 0,903** |
| `klavye.jpg` | computer keyboard 0,478 | computer keyboard 0,626 | computer keyboard 0,510 | computer keyboard 0,630 |
| `cay.jpg` | beer glass 0,424 | beer glass 0,905 | beer glass 0,153 | beer glass 0,747 |

- Bozuk ön işlemeyle yapılan 18 denemenin 5'inde sınıf değişti. Model hiçbirinde hata vermedi; yanlışlık yalnızca sonuca bakınca anlaşılıyor.
- Okul otobüsünde BGR sarıyı maviye çevirdiği için renge dayanan sınıf kayboldu. Kedide sınıflar zaten birbirine yakın olduğundan küçük bozulma yetti.
- Yüksek olasılık doğruluk anlamına gelmiyor: normalizasyon kaldırılınca kedi 0,906 ile yanlış sınıfa gitti.

### 4. Benzetici ile canlı çıkarım

`sim_esp32.py` ile üç hareket 5'er saniye çalıştırıldı. 27 çıkarımın 27'si doğru (durgun, yuruyus, sallama; her biri 9/9). İlk çıkarım yaklaşık 0,9 ms, sonrakiler 0,21–0,35 ms sürdü. IMU modeli yalnızca 28 özellik ve karar ağaçları kullandığı için MobileNetV2'den yaklaşık 200 kat hızlı.

Örnek model aynı benzeticinin sentetik verisiyle eğitildiğinden bu sonuç gerçek sensördeki başarıyı göstermez.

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
