#!/usr/bin/env bash
# Studio 3D dan telinga: Blender, tokoh kartun (KayKit, CC0), tokoh orang (Microsoft Rocketbox, MIT). Jalankan pasang.sh dulu. Aman diulang.
set -euo pipefail
A=~/.cache/clippo; I=$(cd "$(dirname "$0")" && pwd); P=$A/v/bin/python; mkdir -p "$A/orang3d/ms/gerak" "$A/orang3d/ms/orang"; cd "$A/orang3d"
[ -x $A/blender/bin/python ] || { python3 -m venv $A/blender; $A/blender/bin/python -m pip -q install --disable-pip-version-check bpy==5.3.1 numpy; }
$P -c 'import onnxruntime' 2>/dev/null || $P -m pip -q install --disable-pip-version-check onnxruntime
[ -d kaykit/addons ] || { git clone -q --depth 1 https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0.git kaykit; rm -rf kaykit/.git kaykit/addons/*/Characters/fbx; }
U=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/HEAD; cd ms
[ -s isi.txt ] || { git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox.git r; git -C r ls-tree -r --name-only HEAD > isi.txt; rm -rf r; }
curl -fsS -o LISENSI-MIT.md $U/LICENSE.md
for n in Military_Male_02 Military_Male_03 Military_Male_05 Military_Female_01; do      # tokoh lain: tambah namanya di sini, daftarnya di isi.txt
  [ -e orang/$n/karangan ] || { mkdir -p orang/$n; grep "^Assets/Avatars/Professions/$n/" isi.txt | grep -vE "/$n.png$|Export/$n.fbx$|knife|specular" | while read -r f; do printf '%s\0%s\0' "$U/$f" "orang/$n/$(basename "$f")"; done; }
done | xargs -0 -r -n 2 -P 8 sh -c '[ -s "$1" ] || curl -fsS --retry 2 -o "$1" "$0"'
for g in m_cell_phone_textmessage m_cell_phone_talk_01 m_cell_phone_listen_01 m_idle_yawn_01 m_sit_chair_idle_yawn m_sit_chair_idle_neutral_01 m_sit_chair_idle_relaxed_01 m_gestic_laugh_loud m_gestic_laugh_extreme m_gestic_talk_angry_01 m_gestic_talk_excited_01 m_gestic_talk_neutral_01 m_gestic_talk_nervous_01 m_gestic_talk_self_assured_01 m_gestic_shrug_01 m_gestic_listen_deny_01 m_gestic_listen_nervous_01 m_gestic_thoughtful_01 m_idle_look_around_01 m_idle_neutral_01 m_idle_waiting_01 m_run_funny_02 m_run_neutral_01 m_walk_neutral_01 m_walk_funny_01 m_cheer_01 m_crouch_idle m_dancing_silly m_take_picture f_gestic_talk_angry_01 f_gestic_talk_excited_01 f_idle_neutral_01 f_cell_phone_textmessage; do
  printf '%s\0%s\0' "$U/$(grep "/$g.max.fbx$" isi.txt | head -1)" "gerak/$g.fbx"
done | xargs -0 -r -n 2 -P 8 sh -c '[ -s "$1" ] || curl -fsS --retry 2 -o "$1" "$0"'
$P - <<'P'
import glob, os
from PIL import Image
for f in glob.glob('orang/*/*.tga'):      # gambar mentah besar jadi kecil
    g = Image.open(f); a = g.mode == 'RGBA' and 'color' in f and g.getchannel('A').getextrema()[0] < 250; g if a else (g := g.convert('RGB')); g.save(f[:-4] + ('.png' if a else '.jpg'), **({} if a else dict(quality=95, subsampling=0))); os.remove(f)
P
$P -B "$I/seragam.py"
echo "Studio 3D siap. Blender: $A/blender/bin/python"
