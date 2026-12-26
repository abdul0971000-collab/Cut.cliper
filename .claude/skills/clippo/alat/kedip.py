"""Kedip yang agak lama (0,28 sampai 0,38 detik) dibuat secepat kedip biasa. Yang diubah hanya waktunya, wajahnya tidak digambar ulang.
  PYTHON kedip.py ISIAN60.json FOLDER    -> sesudah mulus.py. Video baru di FOLDER, isiannya langsung memakai video itu
"""
import json, math, os, shutil, sys, tempfile
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from inti import Wajah, info, pembaca
from mulus import rife, tulis
from rakit import Rakit

RENTANG, TUJUAN = .70, .25      # waktu melengkung sepanjang 0,7 detik di sekitar kedip, suara dan bibir bergeser paling banyak 0,04 detik


def cari(S, i, r, F):       # mata tertutup yang terlalu lama dan tidak tertutup b-roll, diukur di setiap gambar
    kasar = [k for k in sorted(r.muka) if r.muka[k]['pejam'] > r.pejam and not any(b['a'] <= k / F < b['z'] for b in r.broll if b['bentuk'] != 'belah')]; ruas = []
    for k in kasar:
        if ruas and k - ruas[-1][1] <= .12 * F: ruas[-1][1] = k
        else: ruas.append([k, k])
    out, w = [], Wajah()
    for a, b in ruas:
        if (b - a) / F < .15: continue
        m = r.m0 + a / F - .15; o = [(m + j / F, max(q, key=lambda v: v['w'])['pejam'] if (q := w(im)) else 0) for j, im in enumerate(pembaca(S, i, m, (b - a) / F + .3, 960))]; t = [x for x, p in o if p > r.pejam]
        if t and t[-1] - t[0] >= .28: out.append((t[0], t[-1]))
    w.tutup(); return out


def jalan():
    if len(sys.argv) < 3: sys.exit(__doc__)
    D = sys.argv[2]; C = json.load(open(sys.argv[1], encoding='utf-8')); r = Rakit(sys.argv[1], D); F = float(r.fps); S = os.path.join(D, C['sumber']); i = info(S); batas = sorted({r.m0 + k / F for k in {*r.potong, *r.sambung, r.n0}}); peta = {}
    if F < 50: sys.exit('Jalankan mulus.py dulu')
    for a, z in cari(S, i, r, F):
        c, lama = (a + z) / 2, z - a; kuat = min(.04, (lama / TUJUAN - 1) * RENTANG / (2 * math.pi)); jadi = lama / (1 + 2 * math.pi * kuat / RENTANG)      # digeser lebih dari 0,04 detik, bibirnya mulai tidak pas
        if jadi > .28: print(f'Mata tertutup {lama:.2f} detik di {a:.2f}: terlalu lama untuk alat ini, tutup dengan b-roll'); continue
        if any(c - RENTANG / 2 - .02 < b < c + RENTANG / 2 + .02 for b in batas): print(f'Kedip di {a:.2f} terlalu dekat potongan, tutup dengan b-roll'); continue
        n = range(math.ceil((c - RENTANG / 2) * F), math.floor((c + RENTANG / 2) * F) + 1)
        if set(n) & set(peta): print(f'Kedip di {a:.2f} terlalu dekat kedip lain, tutup dengan b-roll'); continue
        peta.update({q: (q / F + kuat * math.sin(2 * math.pi * (q / F - c) / RENTANG)) * F for q in n}); print(f'Kedip di {a:.2f}: {lama:.2f} jadi sekitar {jadi:.2f} detik')
    if not peta: print('Tidak ada kedip yang diubah'); return
    perlu = {q + d for s in peta.values() for q in [int(s)] for d in (0, 1)}; g = {k: im.copy() for k, im in enumerate(pembaca(S, i)) if k in perlu}; K = tempfile.mkdtemp()

    def satu(n):
        k = int(peta[n]); u = peta[n] - k; x, y = g[k], g.get(k + 1, g[k])
        if u < .03 or u > .97: return n, x if u < .5 else y
        h, w = x.shape[:2]; f = [f'{K}/{n}{q}.png' for q in 'xyz']
        for v, q in ((x, f[0]), (y, f[1])): cv2.imwrite(q, cv2.copyMakeBorder(v, 0, -h % 32, 0, -w % 32, cv2.BORDER_REPLICATE), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        rife('-0', f[0], '-1', f[1], '-s', f'{u:.4f}', '-o', f[2]); z = cv2.imread(f[2])[:h, :w]
        if cv2.absdiff(z, x).mean() > 3 + 1.3 * cv2.absdiff(x, y).mean(): sys.exit(f'Gambar tambahan rusak di gambar {n}. Jangan dipakai')
        return n, z
    try:
        with ThreadPoolExecutor(2) as e: baru = dict(e.map(satu, peta))
    finally: shutil.rmtree(K)
    nama = os.path.splitext(C['sumber'])[0] + '-kedip.mov'; p = tulis(os.path.join(D, nama), i['w'], i['h'], i['fps'], S)
    for k, im in enumerate(pembaca(S, i)): p.stdin.write(baru.get(k, im).tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('Gagal menulis video')
    C['sumber'] = nama; json.dump(C, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'{nama} siap')


if __name__ == '__main__': jalan()
