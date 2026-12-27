#!/usr/bin/env bash
# Lab 7, görev 4: benzetici (sahte ESP32) + cikarim.py. Üç hareket, sırayla.
# Kullanım:  ./sensor_dene.sh [hareket başına saniye, varsayılan 5]
set -euo pipefail
SURE=${1:-5}
cd "$(dirname "$0")/sensor"
export PYTHONUNBUFFERED=1
GECICI=$(mktemp)
SIM=
trap '[ -z "$SIM" ] || kill "$SIM" 2>/dev/null || true; rm -f "$GECICI"' EXIT

for hareket in durgun yuruyus sallama; do
  python sim_esp32.py --hareket "$hareket" > "$GECICI" &
  SIM=$!
  until grep -q "Sanal port" "$GECICI"; do sleep 0.1; done
  PORT=$(sed -n 's/^Sanal port: //p' "$GECICI")
  echo "== benzetici: $hareket"
  python cikarim.py --port "$PORT" --sure "$SURE" --tetik sallama \
    --model ornek_model/model.onnx --etiketler ornek_model/etiketler.json
  kill "$SIM"; wait "$SIM" 2>/dev/null || true
  SIM=
done
