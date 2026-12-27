#!/usr/bin/env bash
# MobileNetV2 modelini ve ImageNet etiketlerini bir kez indirir (~14 MB).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p model
KOK=https://media.githubusercontent.com/media/onnx/models/main/validated/vision/classification
[ -s model/mobilenetv2-12.onnx ] || curl -fL -o model/mobilenetv2-12.onnx "$KOK/mobilenet/model/mobilenetv2-12.onnx"
[ -s model/synset.txt ] || curl -fL -o model/synset.txt \
  https://raw.githubusercontent.com/onnx/models/main/validated/vision/classification/synset.txt
ls -l model
