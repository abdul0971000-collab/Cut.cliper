"""Periksa video jadi sebelum dikirim.

  PYTHON cek.py VIDEO 1200x720|1080x1920   -> LOLOS/GAGAL + lembar gambar VIDEO-cek.png
                                           + gambar detik 0 VIDEO-awal.png

Keluar dengan kode 1 kalau ada yang GAGAL. Subtitle dan wajah tetap harus dilihat di lembar gambar.
WAJIB: di VIDEO-awal.png mata pembicara harus terbuka. Ini tidak bisa dinilai otomatis.
"""
import json, re, subprocess, sys
import numpy as np

if len(sys.argv) != 3: sys.exit(__doc__)
f, ukuran = sys.argv[1:]; R = 16000; gagal = 0
def lapor(ok, teks):
    global gagal; gagal += not ok; print('LOLOS' if ok else 'GAGAL', teks)

j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True, check=True).stdout)
v = next(s for s in j['streams'] if s['codec_type'] == 'video'); au = [s for s in j['streams'] if s['codec_type'] == 'audio']; T = float(j['format']['duration'])
lapor(f"{v['width']}x{v['height']}" == ukuran, f"ukuran {v['width']}x{v['height']} (harus {ukuran})")
lapor(v['r_frame_rate'] == '30/1', f"kecepatan gambar {v['r_frame_rate']}")
lapor(bool(au), 'ada suara')
TV = float(v.get('duration') or T); lapor(abs(TV - T) <= .15, f'gambar {TV:.1f} detik, seluruh video {T:.1f} detik (harus sama, kalau tidak gambarnya macet)')
if au:
    x = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', x)[-1]); P = float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', x)[-1])
    lapor(-15 <= I <= -13, f'keras suara {I} LUFS (-15 sampai -13)'); lapor(P <= -.9, f'puncak suara {P} dB (di bawah -0.9)')
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    w = int(.05 * R); d = np.array([10 * np.log10((a[i:i + w] ** 2).mean() + 1e-10) for i in range(0, len(a) - w + 1, w)])
    bunyi = np.where(d > np.percentile(d[d > -60], 75) - 15)[0] if (d > -60).any() else np.array([0])   # patokan: suara bicara di video ini sendiri
    awal, akhir = bunyi[0] * .05, T - (bunyi[-1] + 1) * .05; sela = np.diff(bunyi).max() * .05 if len(bunyi) > 1 else T
    lapor(awal <= .6, f'mulai bicara di detik {awal:.2f} (paling lambat 0.6)')
    lapor(sela <= 1.5, f'hening terpanjang di tengah {sela:.2f} detik (paling lama 1.5)')
    lapor(.25 <= akhir <= 1.5, f'hening di akhir {akhir:.2f} detik (0.25 sampai 1.5)')
h = re.findall(r'black_start:([\d.]+)', subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-an', '-vf', 'blackdetect=d=0.1:pix_th=0.03', '-f', 'null', '-'], capture_output=True, text=True).stderr)
lapor(not h, 'tidak ada layar hitam' if not h else f'layar hitam di detik {h}')
print(f'INFO panjang {T:.1f} detik')
n = [0, 30, 58, 61] + [int(x) for x in np.linspace(90, T * 30 - 3, 26)]     # 4 gambar pertama untuk mengecek hook 2 detik
L = 300 if v['width'] < v['height'] else 480
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', "select='" + '+'.join(f'eq(n\\,{i})' for i in n) + f"',scale={L}:-2,tile=6x5", '-fps_mode', 'passthrough', '-frames:v', '1', f.rsplit('.', 1)[0] + '-cek.png'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-frames:v', '1', f.rsplit('.', 1)[0] + '-awal.png'], check=True)
print('WAJIB lihat, mata harus terbuka:', f.rsplit('.', 1)[0] + '-awal.png'); print('Lihat:', f.rsplit('.', 1)[0] + '-cek.png'); sys.exit(1 if gagal else 0)
