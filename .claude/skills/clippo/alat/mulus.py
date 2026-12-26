"""Naikkan gerakan ke 60 gambar per detik. Gambar tambahannya mengikuti gerak orangnya, tidak digandakan dan tidak melewati potongan.
  PYTHON mulus.py ISIAN.json FOLDER ISIAN60.json    -> video dan b-roll 60 di FOLDER, isian baru siap untuk rakit.py
"""
import json, math, os, shutil, subprocess, sys, tempfile
from fractions import Fraction
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inti import ALAT, H, W, info, pembaca
from rakit import Rakit

RIFE, KE = f'{ALAT}/rife', 60


def rife(*a):
    r = subprocess.run([f'{RIFE}/rife-ncnn-vulkan', *a, '-m', f'{RIFE}/rife-v4.6', '-g', '-1', '-j', f'2:{os.cpu_count() or 2}:2'], capture_output=True, text=True)
    if r.returncode: sys.exit('Alat gerak gagal: ' + r.stderr[-300:])


def ruas(gbr, fps, awal):
    """Gambar satu ruas tanpa potongan, mulai di gambar ke-awal. Hasilnya (nomor gambar 60, gambar)."""
    h0, w0 = gbr[0].shape[:2]; gbr = [cv2.copyMakeBorder(v, 0, -h0 % 32, 0, -w0 % 32, cv2.BORDER_REPLICATE) for v in gbr]      # alat ini merusak gambar kalau lebarnya bukan kelipatan 32
    n, naik = len(gbr), Fraction(KE) / fps; j0, j1 = math.ceil(awal * naik), math.ceil((awal + n) * naik); K = tempfile.mkdtemp(dir=tempfile.gettempdir())
    try:
        a, b = f'{K}/a', f'{K}/b'; os.mkdir(a); os.mkdir(b); saat = [Fraction(j) / naik - awal for j in range(j0, j1)]      # letak tiap gambar baru di antara gambar lama
        p = next((q for q in range(n) if (Fraction(awal + q) * naik).denominator == 1), n); pakai = gbr[p:]; hasil = {}
        for u in [u for u in saat if u < p]:        # sebelum hitungannya pas, satu-satu
            k, s = int(u), float(u - int(u)); x, y = gbr[k], gbr[min(k + 1, n - 1)]
            if s == 0 or k + 1 >= n: hasil[u] = x; continue
            cv2.imwrite(f'{K}/x.png', x); cv2.imwrite(f'{K}/y.png', y); rife('-0', f'{K}/x.png', '-1', f'{K}/y.png', '-s', f'{s:.4f}', '-o', f'{K}/z.png'); hasil[u] = cv2.imread(f'{K}/z.png')
        if pakai:
            m = len(pakai)
            while (m * naik).denominator != 1 or m < 2: m += 1
            for q in range(m): cv2.imwrite(f'{a}/{q:06d}.png', pakai[min(q, len(pakai) - 1)], [cv2.IMWRITE_PNG_COMPRESSION, 1])
            rife('-i', a, '-o', b, '-n', str(int(m * naik)), '-f', '%06d.png')
            for u in [u for u in saat if u >= p]: hasil[u] = cv2.imread(f'{b}/{int((u - p) * naik) + 1:06d}.png')
        for u in saat:          # gambar baru harus mirip kedua tetangganya. Kalau tidak, hasilnya rusak
            k = int(u); x, y = gbr[k], gbr[min(k + 1, n - 1)]; c = lambda v: cv2.resize(v, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
            if hasil[u] is None or cv2.absdiff(c(hasil[u]), c(x)).mean() > 3 + 1.3 * cv2.absdiff(c(x), c(y)).mean(): sys.exit(f'Gambar tambahan rusak di gambar {awal + k}. Jangan dipakai')
        return [hasil[u][:h0, :w0] for u in saat]
    finally: shutil.rmtree(K)


def tulis(f, w, h, suara=None):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(KE), '-i', '-', *(['-i', suara, '-map', '0:v', '-map', '1:a?', '-c:a', 'copy'] if suara else []), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', f], stdin=subprocess.PIPE)


def jalan():
    if len(sys.argv) < 4: sys.exit(__doc__)
    C = json.load(open(sys.argv[1], encoding='utf-8')); D = sys.argv[2]; r = Rakit(sys.argv[1], D); F = r.fps
    if F >= 50: sys.exit('Videonya sudah 50 gambar per detik atau lebih, tidak perlu')
    S = os.path.join(D, C['sumber']); i = info(S); m0 = round(Fraction(r.m0).limit_denominator(100000) * F); dasar = os.path.splitext(C['sumber'])[0]
    potong = sorted({m0 + k for k in r.potong} | {m0 + k for k in r.sambung} | {m0 + r.n0}); jepit = lambda t: math.ceil(round(t * float(F)) * Fraction(KE) / F) / KE      # waktu potongan pindah ke gambar 60 yang pas
    x0, x1 = 0, i['w']
    if all(a[1] == 'utuh' for a in r.adegan):       # yang dihitung hanya bagian yang tampil, supaya cepat
        ar = [a[2].get('area') for a in r.adegan]
        if all(ar): x0, x1 = max(0, int(min(a[0] for a in ar)) - 32) // 2 * 2, min(i['w'], int(max(a[0] + a[2] for a in ar)) + 32) // 2 * 2
    nama = f'{dasar}-60.mov'; p = tulis(os.path.join(D, nama), i['w'], i['h'], S); isi, k, n = [], 0, 0

    def buang(isi, awal):
        nonlocal n
        for q, im in enumerate(ruas([v[:, x0:x1] for v in isi], F, awal)):
            penuh = isi[min(len(isi) - 1, int((math.ceil(awal * Fraction(KE) / F) + q) * F / KE) - awal)].copy(); penuh[:, x0:x1] = im; p.stdin.write(penuh.tobytes()); n += 1
    awal = 0
    for im in pembaca(S, i):
        if isi and (k in potong or len(isi) >= 121 and k % 2 == 0): 
            if k in potong: buang(isi, awal); isi, awal = [], k
            else:           # ruas panjang dibagi, gambar pertama ruas berikutnya ikut dipakai supaya tidak ada yang berhenti
                q = ruas([v[:, x0:x1] for v in isi + [im]], F, awal); banyak = math.ceil(k * Fraction(KE) / F) - math.ceil(awal * Fraction(KE) / F)
                for z in range(banyak): penuh = isi[min(len(isi) - 1, int((math.ceil(awal * Fraction(KE) / F) + z) * F / KE) - awal)].copy(); penuh[:, x0:x1] = q[z]; p.stdin.write(penuh.tobytes()); n += 1
                isi, awal = [], k
        isi.append(im); k += 1
    buang(isi, awal); p.stdin.close(); p.wait() and sys.exit('Gagal menulis video 60')
    for b in C.get('broll', []):
        f = os.path.join(D, b['file'])
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')) or (v := info(f))['fps'] >= 50: continue
        sk = min(1, max(W / v['w'], H / v['h']) * 1.15); w, h = round(v['w'] * sk / 2) * 2, round(v['h'] * sk / 2) * 2; lama = b['sampai'] - b['dari'] + .5; g, lalu = [], None
        for im in pembaca(f, v, b.get('ambil', 0), lama):
            im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); g.append(im)
        baru = f"{os.path.splitext(b['file'])[0]}-60-{b.get('ambil', 0)}.mp4"; p = tulis(os.path.join(D, baru), w, h)
        for im in ruas(g, v['fps'], 0): p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); b['file'] = baru; b['ambil'] = 0
    C['sumber'] = nama; C['mulai'] = jepit(r.m0)
    for a in C.get('adegan', []): a[0] = jepit(a[0])
    C['sambung'] = sorted({math.ceil((m0 + k) * Fraction(KE) / F) / KE for k in r.sambung})
    json.dump(C, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'{nama}: {n} gambar. Lanjut: rakit.py {sys.argv[3]}')


if __name__ == '__main__': jalan()
