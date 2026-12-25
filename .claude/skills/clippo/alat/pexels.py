"""Unduh b-roll gratis dari Pexels tanpa kunci.

  PYTHON pexels.py FOLDER ID [ID ...]

Cari ID-nya dulu dengan WebSearch, allowed_domains ["pexels.com"], kata kunci bahasa Inggris. ID = angka di ujung alamat halaman video.
Hasil: ID.mp4 dan satu lembar gambar pexels.png untuk dipilih. Sebagian video tidak bisa diambil, itu biasa: coba ID lain.
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inti import info

if len(sys.argv) < 3 or not all(x.isdigit() for x in sys.argv[2:]): sys.exit(__doc__)
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
# tegak dan besar dulu, karena video jadinya tegak 1080x1920
UKURAN = ['uhd_2160_3840', 'hd_1080_1920', 'uhd_3840_2160', 'uhd_2560_1440', 'uhd_1440_2560', 'hd_1920_1080']


def ambil(n):
    alamat = [f'https://videos.pexels.com/video-files/{n}/{n}-{u}_{f}fps.mp4' for u in UKURAN for f in (30, 25, 24, 60, 50)]
    ada = lambda a: subprocess.run(['curl', '-sI', '-m', '10', '-o', '/dev/null', '-w', '%{http_code}', a], capture_output=True, text=True).stdout == '200'
    with ThreadPoolExecutor(6) as e: a = next((x for x, y in zip(alamat, e.map(ada, alamat)) if y), None)
    f = os.path.join(D, f'{n}.mp4')
    if not a or subprocess.run(['curl', '-fsSL', '-m', '90', '-o', f, a]).returncode: return n, None
    i = info(f); c = cv2.VideoCapture(f); g = []
    for p in (.1, .5, .9): c.set(cv2.CAP_PROP_POS_MSEC, 1000 * p * i['lama']); ok, im = c.read(); g.append(cv2.resize(im, (int(240 * i['w'] / i['h']), 240)) if ok else np.zeros((240, 240, 3), np.uint8))
    return n, (i, np.hstack(g))


with ThreadPoolExecutor(3) as e: H = list(e.map(ambil, dict.fromkeys(sys.argv[2:])))
L = []
for n, x in H:
    if not x: print(f'{n}: tidak bisa diambil, coba ID lain'); continue
    i, g = x; print(f"{n}: {i['w']}x{i['h']}, {float(i['fps_asli']):.0f} gambar per detik, {i['lama']:.1f} detik"); cv2.putText(g, n, (8, 30), 0, 1, (0, 0, 0), 6); cv2.putText(g, n, (8, 30), 0, 1, (0, 230, 255), 2); L.append(g)
if L: w = max(g.shape[1] for g in L); f = os.path.join(D, 'pexels.png'); cv2.imwrite(f, np.vstack([np.pad(g, ((0, 6), (0, w - g.shape[1]), (0, 0))) for g in L])); print('Lihat dan pilih:', f)
