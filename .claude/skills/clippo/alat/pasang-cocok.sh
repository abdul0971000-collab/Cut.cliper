#!/usr/bin/env bash
# Alat pilihan: pencari b-roll yang cocok (cocok.py) dan pembaca grafik putar ulang YouTube (ulang.py). Sekitar 1-2 menit, 2 GB. Aman dijalankan ulang.
set -euo pipefail
A=~/.cache/clippo; mkdir -p "$A/mm" "$A/clip"; cd "$A"
[ -x mm/micromamba ] || { curl -fsSL --retry 3 -o mm/x https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64; chmod +x mm/x; mv mm/x mm/micromamba; }
c/bin/python -c 'import torch, open_clip, yt_dlp' 2>/dev/null || { rm -rf c; MAMBA_ROOT_PREFIX="$A/mm" mm/micromamba create -y -q -p "$A/c" -c conda-forge --override-channels python=3.12 'pytorch=*=cpu_generic*' open-clip-torch yt-dlp >/dev/null; rm -rf mm/pkgs; }
M=clip/vit_b_16-laion400m_e32.pt
[ -s $M ] || { curl -fsSL --retry 3 -o $M.x https://github.com/mlfoundations/open_clip/releases/download/v0.2-weights/vit_b_16-laion400m_e32-55e67d44.pt; echo "55e67d44b44d9e39aaf299a5c616aaf10a655879d6bd5854027b4a254aa2e7d5  $M.x" | sha256sum -c --quiet; mv $M.x $M; }
K=13a28b41669a95cbba5c126f279b6c0525d9dea8      # kodenya sudah dibaca di titik ini; jangan naikkan tanpa membaca lagi
[ -s oc/clipping/replay_core.py ] || { mkdir -p oc/clipping; for f in LICENSE clipping/replay_core.py; do curl -fsSL --retry 3 -o "oc/$f" "https://raw.githubusercontent.com/NaufalRizqullah/opensource-clipping/$K/$f"; done; }
echo "Siap. PYTHON=$A/c/bin/python"
