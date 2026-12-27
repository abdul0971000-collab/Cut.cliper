#!/usr/bin/env bash
# Siapkan semua alat. Sekali per sesi, sekitar 2-4 menit. Aman dijalankan ulang.
set -euo pipefail
A=~/.cache/clippo; mkdir -p "$A"; cd "$A"
command -v ffmpeg >/dev/null || { apt-get update -q >/dev/null; apt-get install -y -q ffmpeg >/dev/null; }
ldconfig -p | grep -q libEGL.so.1 || { apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1 || { apt-get update -q >/dev/null; apt-get install -y -q libegl1 libgles2 >/dev/null; }; }
[ -x v/bin/python ] || python3 -m venv v
v/bin/python -c 'import cv2, mediapipe, PIL, sherpa_onnx, numpy, moderngl' 2>/dev/null || v/bin/python -m pip -q install --disable-pip-version-check opencv-python-headless mediapipe pillow sherpa-onnx numpy moderngl==5.12.0
ambil() { [ -s "$1" ] || { curl -fsSL --retry 3 -o "$1.x" "$2"; mv "$1.x" "$1"; }; }
G=https://storage.googleapis.com/mediapipe-models
ambil face_landmarker.task $G/face_landmarker/face_landmarker/float16/1/face_landmarker.task
ambil segmen.tflite $G/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite
ambil PlusJakarta.ttf 'https://raw.githubusercontent.com/google/fonts/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf'
S=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
for n in sherpa-onnx-whisper-turbo sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12; do
  [ -f "$n/lengkap" ] || { curl -fsSL --retry 3 "$S/$n.tar.bz2" | tar xj; touch "$n/lengkap"; }
done
[ -s rife/rife-v4.6/flownet.bin ] || { python3 - <<'P'
import io, os, urllib.request, zipfile
n = 'rife-ncnn-vulkan-20221029-ubuntu'; z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f'https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/{n}.zip').read()))
for f in ('LICENSE', 'rife-ncnn-vulkan', 'rife-v4.6/flownet.param', 'rife-v4.6/flownet.bin'):
    os.makedirs(os.path.dirname('rife/' + f), exist_ok=True); open('rife/' + f, 'wb').write(z.read(f'{n}/{f}'))
os.chmod('rife/rife-ncnn-vulkan', 0o755)
P
}
[ -x hf/node_modules/.bin/hyperframes ] && [ -s hf/node_modules/gsap/dist/gsap.min.js ] || { mkdir -p hf; (cd hf; [ -s package.json ] || npm init -y >/dev/null; npm install --silent --no-audit --no-fund hyperframes@0.10.75 gsap@3 >/dev/null); }      # penggambar kartu
[ -s glt/transitions/BokehDissolve.glsl ] || { mkdir -p glt; curl -fsSL --retry 3 https://registry.npmjs.org/gl-transitions/-/gl-transitions-3.9.0.tgz | tar xz -C glt --strip-components=1 package/transitions package/LICENSE; }      # efek pindah gambar, MIT
echo "Siap. PYTHON=$A/v/bin/python"
