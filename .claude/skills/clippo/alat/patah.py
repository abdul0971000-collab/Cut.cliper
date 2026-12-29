"""Buang gambar kembar. Banyak video mentah aslinya 25 atau 24 gambar per detik lalu dipaksa jadi 30, jadi tiap 6 atau 5 gambar ada satu yang kembar dan geraknya tersendat.
  PYTHON patah.py VIDEO              -> cuma periksa
  PYTHON patah.py VIDEO KELUAR.mov   -> tulis video 25 atau 24 gambar per detik tanpa kembar. Suara tidak disentuh, letak potongan yang baru ditulis di layar
"""
import os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inti import info, pembaca

LONCAT = 25      # beda gambar sebesar ini berarti kamera berganti


def beda(f, i, *waktu):
    d, p = [], None
    for im in pembaca(f, i, *waktu, kecil=480):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); d.append(99. if p is None else float(np.abs(g - p).mean())); p = g
    return np.array(d)


def kembar(d):      # (berapa bagian yang punya pola kembar, satu kembar tiap berapa gambar)
    n = len(d) // 30; L = [d[q * 30:q * 30 + 30] for q in range(n)]
    return max((sum(np.median(x) > .15 and min(np.median(x[a::s]) for a in range(s)) < .2 * np.median(x) for x in L) / max(1, n), s) for s in (6, 5))


def pilih(d, m):       # tiap m gambar buang satu, yaitu kembarnya. Letak kembarnya boleh pindah di potongan, tapi tidak bolak-balik
    n = len(d); lokal = np.array([np.median(d[max(0, k - 45):k + 46]) for k in range(n)]); harga = np.minimum(d / np.maximum(lokal, .05), 3); blok = n // m
    total, jejak = harga[:m].copy(), []
    for q in range(1, blok): pindah = total.min() + 1.; dari = np.where(total <= pindah, np.arange(m), total.argmin()); jejak.append(dari); total = np.minimum(total, pindah) + harga[q * m:q * m + m]
    s = int(total.argmin()); buang = [(blok - 1) * m + s]
    for q in range(blok - 1, 0, -1): s = int(jejak[q - 1][s]); buang.append((q - 1) * m + s)
    ambil = np.setdiff1d(np.arange(n), buang); sela = [k for k in range(1, n) if d[k] > LONCAT or d[k] > 4 * lokal[k] and d[k] > 4.5 and d[k] > 2 * max(d[k - 1], d[min(k + 1, n - 1)])]
    return ambil.tolist(), [(k, int(np.searchsorted(ambil, k))) for k in sela]


def jalan():
    if len(sys.argv) < 2: sys.exit(__doc__)
    f = sys.argv[1]; i = info(f); d = beda(f, i); k, m = kembar(d); print(f'{k:.0%} dari video punya gambar kembar' + (f', satu tiap {m} gambar' if k else ''))
    if len(sys.argv) < 3: return
    if round(float(i['fps'])) != 30 or k < .5: sys.exit('Tidak perlu dibuang' if k < .5 else 'Hanya untuk video 30 gambar per detik')
    ambil, baru = pilih(d, m); T = sys.argv[2]; laju = 30 * (m - 1) // m
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f"{i['w']}x{i['h']}", '-r', str(laju), '-i', '-', '-i', f, '-map', '0:v', '-map', '1:a?', '-c:a', 'pcm_s16le', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', T], stdin=subprocess.PIPE); j = 0
    for q, im in enumerate(pembaca(f, i)):
        while j < len(ambil) and ambil[j] == q: p.stdin.write(im.tobytes()); j += 1
    p.stdin.close()
    if p.wait() or j != len(ambil): sys.exit('Gagal menulis video')
    e = beda(T, info(T)); lok = np.array([np.median(e[max(0, q - 12):q + 13]) for q in range(len(e))]); sisa = [q for q in range(1, len(e)) if lok[q] > .3 and e[q] < .14 * lok[q]]
    print(f'{T}: {len(ambil)} gambar, {len(ambil) / laju:.2f} detik (asalnya {len(d) / 30:.2f}). Gambar kembar yang tersisa: {len(sisa)}' + (f" di detik {', '.join(f'{q / laju:.2f}' for q in sisa[:12])}" if sisa else '')); print('Potongan, lama -> baru: ' + ', '.join(f'{a / 30:.4f} -> {b / laju:.2f}' for a, b in baru))


if __name__ == '__main__': jalan()
