#!/bin/bash
# SOIFASOLAÏR AI CREATIVE STUDIO V3.0 — restauration des dépendances dans une nouvelle session Cloud.
# Usage : bash studio/setup_studio.sh   (≈ 3 à 5 min ; ~1,5 Go)
set -e
cd "$(dirname "$0")"
echo "== Bibliothèques système (EGL pour MediaPipe)"
(apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1 || (apt-get update -q >/dev/null && apt-get install -y -q libegl1 libgles2 >/dev/null)) || echo "apt indisponible : MediaPipe ne fonctionnera pas"
echo "== Python (versions figées)"
pip install -q -r requirements-studio.txt
echo "== Modèles MediaPipe (Google Storage)"
mkdir -p modeles_ia && cd modeles_ia
B=https://storage.googleapis.com/mediapipe-models
for u in image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite; do
  [ -f "$(basename $u)" ] || curl -s -f -O "$B/$u"
done
sha256sum -c SHA256SUMS --quiet && echo "modèles vérifiés"
cd ..
echo "== Remotion (npm, versions figées)"
(cd remotion && npm install --no-audit --no-fund --silent)
echo "== Vérification"
python3 -W ignore -c "import bpy, cv2, mediapipe, moviepy, scipy, pydub; print('Blender', bpy.app.version_string, '| OpenCV', cv2.__version__, '| MediaPipe', mediapipe.__version__)"
echo "Studio prêt. Tests : python3 tests/run_tests.py"
