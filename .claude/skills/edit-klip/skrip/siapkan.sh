#!/usr/bin/env bash
# Pasang alat pengubah suara jadi teks. Cukup sekali per sesi. Pemakaian: bash siapkan.sh
set -euo pipefail
D="${KLIP_ALAT:-$HOME/.cache/klip-alat}"; mkdir -p "$D/baru"
U=https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models
# unduhan langsung dibuka ke folder "baru", lalu dipindah kalau sudah lengkap
ambil() { [ -d "$D/$1" ] || { curl -fsSL "$U/$1.tar.bz2" | tar -xj -C "$D/baru" && mv "$D/baru/$1" "$D/$1"; }; }
( [ -x "$D/v/bin/python" ] || python3 -m venv "$D/v"; "$D/v/bin/python" -c 'import sherpa_onnx, numpy, PIL' 2>/dev/null || "$D/v/bin/python" -m pip -q install sherpa-onnx numpy pillow ) & a=$!
ambil sherpa-onnx-whisper-turbo & b=$!
ambil sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12 & c=$!
wait $a; wait $b; wait $c
echo "Siap: $D/v/bin/python"
