#!/usr/bin/env bash
# Lab 7'nin bütün görevlerini sırayla çalıştırır, çıktıları olcum/ altına yazar.
# Sanal ortam açık olmalı:  source ~/yz/bin/activate
# Kullanım:  ./calistir.sh [çıktı klasörü]
set -euo pipefail
cd "$(dirname "$0")"
CIKTI=${1:-olcum}
mkdir -p "$CIKTI"
./indir.sh

python goruntu_siniflandir.py                   | tee "$CIKTI/g1_siniflandirma.txt"
python sure_olc.py --cikti "$CIKTI/g2_sureler.csv" | tee "$CIKTI/g2_sure.txt"
python on_isleme_deneyi.py                      | tee "$CIKTI/g3_on_isleme.txt"
./sensor_dene.sh                                | tee "$CIKTI/g4_benzetici.txt"
echo "Bitti: $CIKTI"
