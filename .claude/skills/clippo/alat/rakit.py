"""Mesin edit Gaya Stabilo. Satu isian JSON = satu video 1080x1920.

  PYTHON rakit.py ISIAN.json uji  FOLDER             -> lembar gambar, cepat, untuk dilihat dulu
  PYTHON rakit.py ISIAN.json jadi FOLDER HASIL.mp4   -> video jadi + HASIL-sampul.jpg

Semua waktu memakai detik video mentah. Arti tiap isian ada di gaya.md.
"""
import json, os, re, subprocess, sys, tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inti import ALAT, H, W, batas_pejam, beda, info, pembaca, periksa_mentah, utama
from pindah import SAMPING, Pindah

HOOK, R = 3.0, 48000                                    # hook hilang tepat di detik 3 (samakan dengan kartu.py)
STABILO, HITAM, PUTIH = (214, 255, 58), (13, 16, 10), (255, 255, 255)
# tempat aman tiap aplikasi: hook & subtitle (titik tengah), batas atas-bawah yang tidak tertutup tombol
ZONA = {'tiktok': dict(hook=330, sub=1330, atas=150, bawah=1490), 'shorts': dict(hook=350, sub=1310, atas=170, bawah=1450), 'instagram': dict(hook=390, sub=1140, atas=270, bawah=1240)}
KELUAR, TEPI, LEMBUT, MAJU = .6, 80, .27, .02                      # b-roll keluar dengan zoom halus, tepi gambar memudar, sambungan potongan
LEBAR = 800                                             # lebar tulisan, supaya tidak kena tombol di kanan
halus = lambda u: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(np.clip(u, 0, 1))      # mulai pelan, berhenti pelan
keluar = lambda u: 1 - (1 - np.clip(u, 0, 1)) ** 3


def huruf(uk, tebal=800):
    f = ImageFont.truetype(f'{ALAT}/PlusJakarta.ttf', uk); f.set_variation_by_axes([tebal]); return f


def pra(im):            # gambar Pillow -> BGR yang sudah dikali beningnya
    a = np.asarray(im.convert('RGBA')).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; return a[..., [2, 1, 0, 3]].round().astype(np.uint8)


def coret(w, h, warna=STABILO, benih=0):      # goresan stabilo: sedikit miring, ujung tidak rata
    s, r = 3, np.random.default_rng(benih); im = Image.new('RGBA', (w * s, h * s)); d = ImageDraw.Draw(im); m = h * .10
    n = 5; kiri = [(m * r.uniform(.1, .9), h * (.06 + .88 * j / (n - 1))) for j in range(n)]; kanan = [(w - m * r.uniform(.1, .9), h * (.94 - .88 * j / (n - 1))) for j in range(n)]
    d.polygon([(x * s, y * s) for x, y in kiri + kanan], fill=warna + (255,)); return im.filter(ImageFilter.GaussianBlur(s * .8)).resize((w, h), Image.LANCZOS)


def tulis(teks, uk, warna, bayang=True, tebal=800):      # kotak setinggi 1,5 huruf, tulisan di tengah
    f = huruf(uk, tebal); L = int(f.getlength(teks)) + 1; p = uk // 3; im = Image.new('RGBA', (L + 2 * p, int(uk * 1.5) + 2 * p)); pos = (p, im.height / 2)
    if bayang:
        b = Image.new('RGBA', im.size); ImageDraw.Draw(b).text((pos[0], pos[1] + uk * .04), teks, font=f, fill=(0, 0, 0, 255), anchor='lm', stroke_width=max(2, uk // 22), stroke_fill=(0, 0, 0, 255))
        g = b.filter(ImageFilter.GaussianBlur(uk * .09)); im.alpha_composite(g); im.alpha_composite(b.filter(ImageFilter.GaussianBlur(uk * .03)))
    ImageDraw.Draw(im).text(pos, teks, font=f, fill=warna + (255,), anchor='lm'); return im, L, p


def tempel(im, spr, cx, cy, a=1., s=1.):       # tempel di titik tengah, boleh pecahan titik supaya geraknya tidak patah
    if a <= .003: return
    h, w = spr.shape[:2]; x, y = cx - w * s / 2, cy - h * s / 2; x0, y0, x1, y1 = max(0, int(np.floor(x))), max(0, int(np.floor(y))), min(W, int(np.ceil(x + w * s)) + 1), min(H, int(np.ceil(y + h * s)) + 1)
    if x1 <= x0 or y1 <= y0: return
    if s != 1 or x % 1 or y % 1: spr = cv2.warpAffine(spr, np.float32([[s, 0, x - x0 + (s - 1) / 2], [0, s, y - y0 + (s - 1) / 2]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    else: spr = spr[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    x1, y1 = x0 + spr.shape[1], y0 + spr.shape[0]; r = im[y0:y1, x0:x1].astype(np.float32); r *= 1 - spr[..., 3:].astype(np.float32) * (a / 255); r += spr[..., :3].astype(np.float32) * a
    im[y0:y1, x0:x1] = np.clip(r + .5, 0, 255).astype(np.uint8)


def ambil(src, x, y, w, h, ow, oh):     # potongan pecahan titik -> ukuran jadi. Digeser halus, tidak meloncat satu titik
    while w / ow > 1.9: src = cv2.resize(src, (src.shape[1] // 2, src.shape[0] // 2), interpolation=cv2.INTER_AREA); x, y, w, h = x / 2, y / 2, w / 2, h / 2
    a, b = w / ow, h / oh; return cv2.warpAffine(src, np.float32([[a, 0, x + a / 2 - .5], [0, b, y + b / 2 - .5]]), (ow, oh), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


PETAK = np.stack(np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)), -1)


def menyatu(a, b, u):       # gambar a bergerak menjadi gambar b, jadi wajah tidak terlihat dobel seperti dilebur biasa
    k = lambda x: cv2.cvtColor(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); p, q = k(a), k(b); besar = lambda f: cv2.resize(cv2.GaussianBlur(f, (0, 0), 3), (W, H)) * 4
    alir = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ab, ba = besar(alir.calc(p, q, None)), besar(alir.calc(q, p, None))
    geser = lambda x, f, v: cv2.remap(x, PETAK - f * v, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(geser(a, ab, u), 1 - u, geser(b, ba, 1 - u), u, 0)


def gauss(v, s):
    r = max(1, int(3 * s)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); return np.convolve(np.pad(v, r, mode='reflect', reflect_type='odd') if len(v) > r else np.pad(v, r, mode='edge'), k / k.sum(), 'valid')


def op_lebar(C): return 4 / 3 if C.get('punya_subtitle') else 1.      # perbandingan kotak "utuh": 4:3 supaya subtitle bawaan muat, selain itu 1:1


class Rakit:
    def __init__(s, berkas, folder):
        C = s.C = json.load(open(berkas, encoding='utf-8')); s.D = folder; kenal = {'platform', 'sumber', 'mulai', 'selesai', 'hook', 'hook_y', 'kata', 'penting', 'ganti_kata', 'punya_subtitle', 'adegan', 'wajah', 'zoom', 'broll', 'besar', 'angka', 'transisi', 'warna', 'label', 'ajakan', 'sub_y', 'efek_suara', 'ekor', 'catatan', 'banding', 'tutup', 'sampul', 'sambung', 'orang_min', 'mata_dicek', 'fokus', 'hook_inti', 'kartu', 'susun', 'pancing', 'pindah', 'kalimat_utuh', 'sambung_saja'}
        if set(C) - kenal: sys.exit(f'Isian tidak dikenal: {sorted(set(C) - kenal)}')
        if 'kartu' in C: C.setdefault('sub_y', 1340); C.setdefault('hook_y', 365)      # tulisannya digambar kartu.py
        if C.get('platform') not in ZONA: sys.exit('platform harus tiktok, shorts, atau instagram')
        s.z = ZONA[C['platform']]; s.S = os.path.join(folder, C['sumber']); s.i = i = info(s.S); s.fps = i['fps']; F = float(s.fps)
        s.m0 = C.get('mulai', 0); habis = min(i['lama'], C.get('selesai') or 1e9); s.baca = periksa_mentah(s.S, s.m0, habis - s.m0 if C.get('selesai') else None)
        s.n0 = s.baca['jumlah']; s.tutup = C.get('tutup', 'hitam') == 'hitam'; s.ekor = round(C.get('ekor', .5 if s.tutup else 0) * F); s.N = s.n0 + s.ekor; s.T = s.N / F; s.t = np.arange(s.N) / F
        s._wajah(); s._adegan(); s._zoom(); s._tulisan(); s._sisipan(); s._sambungan(); s._banding()

    def det(s, x, nama='waktu'):        # detik video mentah -> detik video jadi
        t = x - s.m0
        if not -.02 <= t <= s.T + .05: sys.exit(f'{nama} {x} ada di luar video ({s.m0:.2f}-{s.m0 + s.T:.2f})')
        return float(np.clip(t, 0, s.T))

    # --- wajah dan mata ---
    def _wajah(s):
        pil = sorted((s.det(t), p) for t, p in s.C.get('wajah', [])); F = float(s.fps)
        s.muka = utama(s.baca, (lambda k: next((p for t, p in reversed(pil) if t <= k / F + 1e-6), None)) if pil else None); s.pejam = batas_pejam(s.muka)
        s.buka = 0      # kalau mata masih merem di awal, gambar terbuka pertama yang ditampilkan dulu
        if 0 in s.muka and s.muka[0]['pejam'] > s.pejam - .06:
            s.buka = next((k for k in sorted(s.muka) if 0 < k <= 1.2 * F and s.muka[k]['pejam'] <= s.pejam - .06), 0)

    def jejak(s, nilai, a, b, batas):       # garis gerak halus di satu bidikan kamera, tanpa goyang
        ks = [k for k in sorted(s.muka) if a <= k < b]
        if not ks: return None
        v = np.interp(np.arange(a, b), ks, [nilai(s.muka[k]) for k in ks]); L = max(3, int(float(s.fps) * .5) | 1)
        v = np.array([np.median(v[max(0, j - L // 2):j + L // 2 + 1]) for j in range(len(v))])
        return np.full(b - a, np.median(v)) if np.ptp(v) < batas else gauss(v, float(s.fps) * .55)

    # --- bentuk gambar ---
    def _adegan(s):
        W0, H0, F = s.i['w'], s.i['h'], float(s.fps); wide = W0 / H0 > .6; s.cw = min(W0, H0 * W / H); s.ch = s.cw * H / W; s.lebar = float(np.median([f['w'] for f in s.muka.values()])) * W0 / s.cw if s.muka else 0
        daftar = s.C.get('adegan') or [[s.m0, 'utuh' if wide and (s.C.get('punya_subtitle') or s.lebar > .6) else 'penuh']]      # wajah yang sudah sangat dekat jangan dipotong tegak
        s.adegan = [(round(s.det(a[0]) * F), a[1], a[2] if len(a) > 2 else {}) for a in daftar]; s.adegan[0] = (0, *s.adegan[0][1:])
        if any(a[1] not in ('penuh', 'utuh', 'dua') for a in s.adegan) or [a[0] for a in s.adegan] != sorted({a[0] for a in s.adegan}): sys.exit('adegan: [detik, "penuh"|"utuh"|"dua"], urut waktu')
        if s.adegan[0][1] == 'dua' and 'hook' in s.C: sys.exit('Jangan buka dengan "dua": hook akan menutup wajah. Mulai "penuh" pada yang bicara, baru "dua" setelah detik 3')
        if any(a[1] == 'dua' and a[0] < HOOK * F for a in s.adegan) and 'hook' in s.C: sys.exit('"dua" baru boleh setelah detik 3')
        s.potong = sorted(set(s.baca['ganti']) | {a[0] for a in s.adegan if not a[2].get('lama')}); s.utuhkan = min(W0, H0 * op_lebar(s.C))
        s.fx, s.fy, s.ux = np.full(s.n0, W0 / 2.), np.full(s.n0, .36), np.full(s.n0, W0 / 2.)
        for a, b in zip(s.potong, s.potong[1:] + [s.n0]):
            x = s.jejak(lambda f: np.clip(f['x'] * W0, s.cw / 2, W0 - s.cw / 2), a, b, .09 * s.cw); y = s.jejak(lambda f: np.clip((f['mata'] * H0 - (H0 - s.ch) / 2) / s.ch, .12, .7), a, b, 9)
            if x is not None: s.fx[a:b], s.fy[a:b] = x, y
            x = s.jejak(lambda f: np.clip(f['x'] * W0, s.utuhkan / 2, W0 - s.utuhkan / 2), a, b, .12 * s.utuhkan); s.ux[a:b] = W0 / 2 if x is None or s.C.get('punya_subtitle') else x      # subtitle bawaan ada di tengah gambar

    def bidang(s, k):       # bagian mentah yang tampil di bentuk utuh: x, y, lebar, tinggi, titik tengah di layar. Berubah pelan kalau adegannya punya "lama"
        def satu(j, q):
            op = s.adegan[j][2]; W0, H0, u = s.i['w'], s.i['h'], s.utuhkan; ar = op.get('area') or [float(np.clip(s.ux[min(q, s.n0 - 1)] - u / 2, 0, W0 - u)), 0, u, H0]
            oh = min(1300, W * ar[3] / ar[2]); return np.array([*ar, oh, op.get('y', s.z['atas'] + (275 if 'hook' in s.C else 60) + oh / 2)], float)
        j = max(n for n, a in enumerate(s.adegan) if a[0] <= k); kini = satu(j, k); lama = s.adegan[j][2].get('lama', 0) * float(s.fps)
        if j and lama and k < s.adegan[j][0] + lama and s.adegan[j - 1][1] == 'utuh': p = float(halus((k - s.adegan[j][0]) / lama)); kini = satu(j - 1, k) * (1 - p) + kini * p
        return kini

    def bentuk(s, k): return next(a for a in reversed(s.adegan) if a[0] <= k)

    # --- zoom ---
    def _zoom(s):
        C, F = s.C, float(s.fps); s.maks = 1.10 if C.get('punya_subtitle') else 1.32 if s.lebar < .55 else 1.08; kunci = C.get('zoom', 'otomatis')
        if kunci == 'otomatis':         # satu arah: maju pelan 2% per detik. Ulang dari awal hanya saat gambarnya tertutup b-roll
            z = np.ones(s.N); mulai = sorted({0.} | {(s.det(b['dari']) + .24 + s.det(b['sampai']) - KELUAR) / 2 for b in C.get('broll', []) if b.get('bentuk') != 'belah'})
            for a, e in zip(mulai, mulai[1:] + [s.T]): q = (s.t >= a - 1e-6) & (s.t <= e + 1e-6); z[q] = 1 + min(MAJU, (s.maks - 1) / max(e - a, .1)) * (s.t[q] - a)
            s.ulang = [round(a * F) for a in mulai[1:]]; s.zoom = z; return
        s.ulang = []; kunci = [[s.det(t, 'zoom'), z, d] for t, z, d in kunci]
        z = np.ones(s.N); kini, lepas = 1., 0
        for t, ke, d in sorted(kunci):
            if t < lepas - 1e-6: sys.exit(f'Zoom di detik {t + s.m0:.2f} mulai sebelum zoom sebelumnya selesai')
            if not 1 <= ke <= s.maks: sys.exit(f'Zoom {ke} harus antara 1 dan {s.maks}')
            if abs(ke - kini) / max(d, .01) > .08: sys.exit(f'Zoom di detik {t + s.m0:.2f} terlalu cepat, nanti terasa patah. Lamanya minimal {abs(ke - kini) / .079:.2f} detik')
            z = np.where(s.t >= t, kini + (ke - kini) * halus((s.t - t) / d), z); kini, lepas = ke, t + d
        s.zoom = z

    # --- tulisan ---
    def _kata(s):
        if hasattr(s, '_k'): return s._k
        k = s.C.get('kata', []); k = json.load(open(os.path.join(s.D, k), encoding='utf-8')) if isinstance(k, str) else k; g = {a.lower(): b for a, b in s.C.get('ganti_kata', {}).items()}
        s._k = sorted([max(a, s.m0), min(b, s.m0 + s.T), g.get(x.strip('.,!?…"').lower(), x)] for a, b, x in k if s.m0 - .05 <= a < s.m0 + s.T - .1); s._k = [w for w in s._k if w[2]]; return s._k

    def _tulisan(s):
        C = s.C; m = [q[3] for q in (s.muka_jadi(k) for k in range(0, s.n0, 5)) if q]; s.sub_y = C.get('sub_y') or (float(np.clip(np.percentile(m, 97) + 172, s.z['sub'], s.z['bawah'] - 120)) if m else s.z['sub']); s.besar = []; s.frasa = []; UK = 84
        for b in C.get('besar', []) + [dict(a, angka=True) for a in C.get('angka', [])]:
            a, z = s.det(b['dari']), s.det(b['sampai']); teks = b.get('teks') or b.get('awalan', '') + f"{b['ke']:,}".replace(',', '.') + b.get('akhiran', ''); uk = 250
            while huruf(uk).getlength(teks) > 900: uk -= 4
            if z - a < .5: sys.exit(f'Kata besar "{teks}" terlalu sebentar, minimal 0,5 detik')
            s.besar.append(dict(b, a=a, z=z, teks=teks, uk=uk, y=b.get('y', s.sub_y - 40)))
        for b in s.besar:
            if b.get('belakang'):       # butuh ruang kosong di atas rambut, kalau tidak hurufnya hilang tertutup kepala
                q = [v for v in (s.muka_jadi(k) for k in range(round(b['a'] * float(s.fps)), min(s.n0, round(b['z'] * float(s.fps))), 4)) if v]; rambut = min((v[0] - .22 * (v[2] - v[0]) for v in q), default=0); y = rambut - .16 * b['uk']
                if y - b['uk'] * .45 < s.z['atas'] - 50: b['belakang'] = False
                else: b['y'] = float(y)
        s.besar.sort(key=lambda b: b['a'])
        if not C.get('punya_subtitle'):
            P = {str(p).lower() for p in C.get('penting', [])}; kel = []
            for a, b, x in s._kata():
                baru = not kel or a - kel[-1][-1][1] > .38 or re.search(r'[.!?…,]"?$', kel[-1][-1][2]) or len(kel[-1]) >= 5 or sum(len(q[2]) + 1 for q in kel[-1]) + len(x) > 24
                if baru: kel.append([])
                kel[-1].append((a, b, x))
            for j in range(len(kel) - 1, 0, -1):        # kata sendirian yang sangat pendek ikut kelompok sebelumnya
                if len(kel[j]) == 1 and len(kel[j][0][2]) <= 5 and kel[j][0][0] - kel[j - 1][-1][1] < .3 and sum(len(q[2]) + 1 for q in kel[j - 1]) < 24 and not re.search(r'[.!?…]"?$', kel[j - 1][-1][2]): kel[j - 1] += kel.pop(j)
            for j, g in enumerate(kel):
                g = [(s.det(a), s.det(b), x.rstrip('.,…')) for a, b, x in g]; mulai = max(0, g[0][0] - .05); batas = s.det(kel[j + 1][0][0]) - .05 if j + 1 < len(kel) else s.T; selesai = min(batas, g[-1][1] + .4) if batas - g[-1][1] > .45 else batas
                uk, sela = UK, .30; baris = [[]]; f = huruf(uk)
                for w in g:
                    if baris[-1] and sum(f.getlength(q[2]) + sela * uk for q in baris[-1]) + f.getlength(w[2]) > LEBAR: baris.append([])
                    baris[-1].append(w)
                if len(baris) == 2 and len(baris[0]) > 1 and sum(len(q[2]) for q in baris[1]) < 5: baris[1].insert(0, baris[0].pop())
                while max(sum(huruf(uk).getlength(q[2]) + sela * uk for q in b) - sela * uk for b in baris) > LEBAR + 40: uk -= 2
                f = huruf(uk); isi = []; tinggi = uk * 1.32
                for v, b in enumerate(baris):
                    L = sum(f.getlength(q[2]) for q in b) + sela * uk * (len(b) - 1); x = W / 2 - L / 2; y = s.sub_y + (v - (len(baris) - 1) / 2) * tinggi
                    for a, z, teks in b:
                        l = f.getlength(teks); p1 = tulis(teks, uk, PUTIH)[0]; k = coret(int(l + uk * .36), int(uk * 1.18), benih=len(isi) + j); p2 = Image.new('RGBA', k.size); p2.alpha_composite(k); ImageDraw.Draw(p2).text((k.width / 2, k.height / 2), teks, font=f, fill=HITAM + (255,), anchor='mm')
                        isi.append(dict(a=a, x=x + l / 2, y=y, putih=pra(p1), stabilo=pra(p2), penting=teks.strip('!?"').lower() in P)); x += l + sela * uk
                s.frasa.append(dict(a=mulai, z=selesai, kata=isi, teks=' '.join(q[2] for q in g), y1=s.sub_y - len(baris) * tinggi / 2, y2=s.sub_y + len(baris) * tinggi / 2))
        s._hook(); s.pita = {}
        for nama, uk in (('label', 34), ('ajakan', 46)):
            if nama in C:
                f = huruf(uk, 700); w = int(f.getlength(C[nama]) + uk * 1.3); h = int(uk * 1.8); im = coret(w, h) if nama == 'ajakan' else Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
                if w > 960: sys.exit(f'{nama} terlalu panjang')
                if nama == 'label': d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(0, 0, 0, 120))
                d.text((w / 2, h / 2), C[nama], font=f, fill=(HITAM if nama == 'ajakan' else PUTIH) + (255,), anchor='mm'); s.pita[nama] = pra(im)

    def muka_jadi(s, k):        # letak wajah di layar jadi: atas, mata, dagu, mulut
        dekat = [q for q in s.muka if abs(q - k) <= 6]
        if not dekat or s.bentuk(k)[1] != 'penuh': return None
        f = s.muka[min(dekat, key=lambda q: abs(q - k))]; x, y, w, h = s.kotak(k); g = lambda v: (v * s.i['h'] - y) / h * H; return g(f['atas']), g(f['mata']), g(f['bawah']), g(f['mulut'])

    def muka_kotak(s, k):       # sama seperti muka_jadi, untuk bentuk utuh: wajahnya ada di dalam kotak, bukan selayar penuh
        dekat = [q for q in s.muka if abs(q - k) <= 6]
        if not dekat or s.bentuk(k)[1] != 'utuh': return s.muka_jadi(k)
        f = s.muka[min(dekat, key=lambda q: abs(q - k))]; _, y, _, h, oh, tengah = s.bidang(k); g = lambda v: tengah - oh / 2 + (v * s.i['h'] - y) / h * oh; return g(f['atas']), g(f['mata']), g(f['bawah']), g(f['mulut'])

    def _hook(s):
        s.hook = None
        if 'hook' not in s.C: return
        *a, b = s.C['hook']; L = 900; u1, u2 = 74 if a else 0, 104       # baris terakhir distabilo, yang lain polos. Empat baris: baris 2 kuning
        while a and max(huruf(u1).getlength(x) for x in a) > L: u1 -= 2
        while huruf(u2).getlength(b) > L - u2 * .5: u2 -= 2
        s.hook_h = u1 * 1.35 * len(a) + u2 * 1.45; m = [q for q in (s.muka_jadi(k) for k in range(0, min(s.n0, round(HOOK * float(s.fps))), 6)) if q]; y = s.C.get('hook_y')
        if y is None:           # di atas rambut kalau muat, kalau tidak di dahi. Tidak pernah menutup mata
            y = s.z['hook']
            if s.bentuk(0)[1] == 'utuh': y = s.z['atas'] + s.hook_h / 2      # tepat di atas kotak video
            elif m:
                rambut, mata = min(q[0] for q in m) - 50, min(q[1] for q in m) - 75; t0, h2 = s.z['atas'], s.hook_h / 2
                y = min(y, rambut - h2) if rambut - t0 >= s.hook_h else mata - h2 if mata - t0 >= s.hook_h - 40 else s.sub_y - 170 - h2
        s.hook_y = float(y); P = [tulis(x, u1, STABILO if len(a) == 3 and n == 1 else PUTIH)[0] for n, x in enumerate(a)]; j = round(u1 * 1.35); p1 = P[0] if len(P) == 1 else Image.new('RGBA', (max([x.width for x in P] or [2]), max([x.height for x in P] or [2]) + j * max(0, len(P) - 1))); [p1.alpha_composite(x, ((p1.width - x.width) // 2, n * j)) for n, x in enumerate(P) if len(P) > 1]; f = huruf(u2); w = int(f.getlength(b) + u2 * .5); p2 = coret(w, int(u2 * 1.32), benih=3); ImageDraw.Draw(p2).text((w / 2, p2.height / 2), b, font=f, fill=HITAM + (255,), anchor='mm')
        s.hook = (pra(p1), s.hook_y - s.hook_h / 2 + u1 * .68 + j * max(0, len(a) - 1) / 2, pra(p2), s.hook_y + s.hook_h / 2 - u2 * .72)

    # --- b-roll dan transisi ---
    def _sisipan(s):
        q = s.C.get('pindah')
        if q:
            salah = [x for x in (q['masuk'], q['keluar']) if SAMPING.search(x)]; s._pindah, s._utas = None, ThreadPoolExecutor(1)
            if salah: sys.exit(f"pindah: {', '.join(salah)} menggeser gambar ke samping, pilih yang lain")
        s.broll = []; F = float(s.fps); s.tr = [(round(s.det(t['saat']) * F), t.get('jenis', 'kilat')) for t in s.C.get('transisi', [])]
        if any(j not in ('kilat', 'sapu') for _, j in s.tr): sys.exit('transisi: kilat atau sapu')
        for b in s.C.get('broll', []):
            a, z = (round(s.det(b[q]) * F) / F for q in ('dari', 'sampai')); f = os.path.join(s.D, b['file']); bt = b.get('bentuk', 'penuh')
            if bt not in ('penuh', 'jauh', 'belah'): sys.exit('bentuk b-roll: penuh, jauh, atau belah')
            if z - a < (.6 if bt == 'belah' else 1.2) - .02: sys.exit('b-roll minimal 1,2 detik (belah 0,6), kurang dari itu terasa kedip')      # .02: selisih pembulatan ke 60 gambar
            if bt == 'belah':       # tinggi panel mengikuti wajah, supaya mulut tidak tertutup subtitle. Kalau tidak muat jadi penuh
                q = [v for v in (s.muka_kotak(k) for k in range(round(a * F), min(s.n0, round(z * F)), 4)) if v]; bt = 'penuh'
                if q: rambut, mulut = min(v[0] - .22 * (v[2] - v[0]) for v in q), max(v[3] for v in q); panel = int(min(780, s.sub_y - 175 - (mulut - rambut))); geser = panel - rambut + 10; bt = 'belah' if panel >= 460 and 0 <= geser <= panel else 'penuh'
            n = round((z - a) * F) + 1; ow, oh = (W, H) if bt == 'penuh' else (W, 1166) if bt == 'jauh' else (W, panel)
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): g = [cv2.imread(f)]; asli = g[0].shape[1::-1]
            else:               # setiap gambar b-roll dipakai sekali, jadi tidak ada gambar dobel walau fps-nya beda
                i = info(f); asli = (i['w'], i['h']); w1 = min(i['w'], round(i['h'] * ow / oh)) if bt == 'penuh' else i['w']; x1 = round((i['w'] - w1) * b.get('x', .5)); lompat = max(1, round(float(i['fps']) / F)); g = []
                k, lalu, beda_ = -1, None, []
                for im in pembaca(f, i, b.get('ambil', 0), (n + 2) * lompat / float(i['fps']) * 1.3 + .3):
                    kc = cv2.cvtColor(cv2.resize(im, (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); q = beda(kc, lalu) if lalu is not None else None
                    if q is not None and beda_ and q < .2 * np.median(beda_[-8:]): continue      # stok kadang punya gambar dobel, dibuang
                    if q is not None: beda_.append(q)
                    lalu = kc; k += 1; im = im[:, x1:x1 + w1]      # hanya bagian yang terlihat yang disimpan, supaya hemat memori
                    if k % lompat == 0: sk = max(ow / w1, oh / i['h']) * 1.1; g.append(cv2.resize(im, None, fx=sk, fy=sk, interpolation=cv2.INTER_AREA) if sk < 1 else im.copy())
                    if len(g) >= n: break
                if len(g) < n - 1: sys.exit(f"b-roll {b['file']} kurang panjang: butuh {n} gambar, ada {len(g)}. Pilih \"ambil\" lebih awal atau video lain")
            s.broll.append(dict(b, a=a, z=z, k0=round(a * F), g=g, bentuk=bt, geser=geser if bt == 'belah' else 0, ow=ow, oh=oh, tajam=min(asli[0] / ow, asli[1] / oh)))

    # --- satu gambar ---
    def kotak(s, k):
        k0 = min(k, s.n0 - 1); w, h = s.cw / s.zoom[k], s.ch / s.zoom[k]; x = s.fx[k0] - w / 2; y = (s.i['h'] - s.ch) / 2 + (s.ch - h) * s.fy[k0]; return float(np.clip(x, 0, s.i['w'] - w)), float(y), w, h

    def buram(s, src):      # latar buram dari gambar yang sama
        src = src[:int(src.shape[0] * .55)] if s.C.get('punya_subtitle') and src.shape[1] == s.i['w'] and src.shape[0] == s.i['h'] else src       # tanpa bagian subtitle, supaya latarnya bersih
        h0, w0 = src.shape[:2]; kecil = cv2.resize(src, (108, 192) if h0 > w0 else (round(108 * w0 / h0), 108), interpolation=cv2.INTER_AREA); hh, ww = kecil.shape[:2]; cw = min(ww, hh * 9 / 16)
        im = cv2.resize(cv2.GaussianBlur(ambil(kecil, (ww - cw) / 2, (hh - cw * 16 / 9) / 2, cw, cw * 16 / 9, 270, 480), (0, 0), 14), (W, H), interpolation=cv2.INTER_CUBIC); return (im * np.linspace(.34, .16, H, dtype=np.float32)[:, None, None]).astype(np.uint8)      # makin ke bawah makin gelap

    def jendela(s, gbr, yc, latar):      # gambar di tengah latar buram. Tepi atas-bawah memudar, tidak ada garis
        oh = gbr.shape[0]; y = yc - oh / 2; y0 = int(np.floor(y)); r = np.arange(oh, dtype=np.float32); m = halus(np.minimum(r + .5, oh - r - .5) / TEPI).astype(np.float32)[:, None, None]
        if y - y0 > .01: gbr = cv2.warpAffine(gbr, np.float32([[1, 0, 0], [0, 1, y - y0]]), (W, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        latar[y0:y0 + oh] = (latar[y0:y0 + oh] * (1 - m) + gbr * m + .5).astype(np.uint8); return latar

    def dasar(s, k, src):
        jenis, op = s.bentuk(k)[1:]; W0, H0 = s.i['w'], s.i['h']; z = float(s.zoom[k])
        if jenis == 'penuh': x, y, w, h = s.kotak(k); im = ambil(src, x, y, w, h, W, H); naik = W / w
        elif jenis == 'dua':
            cw = min(W0 / 2, H0 * 9 / 8); ch = cw * 8 / 9; im = np.empty((H, W, 3), np.uint8); naik = W / cw
            for j, p in enumerate(op.get('tengah', [.25, .75])): im[j * 960:(j + 1) * 960] = ambil(src, float(np.clip(p * W0 - cw / 2, 0, W0 - cw)), float(np.clip(op.get('y', .5) * H0 - ch / 2, 0, H0 - ch)), cw, ch, W, 960)
        else:           # utuh: gambar lebar tetap utuh, latarnya buram. Subtitle bawaan tidak terpotong
            ax, ay, aw, ah, oh, yc = s.bidang(k); w, h = aw / z, ah / z; naik = W / w; oh = round(oh)
            im = s.jendela(ambil(src, ax + (aw - w) / 2, ay + (ah - h) * op.get('jangkar', .8), w, h, W, oh), yc, s.buram(src))
        if naik > 1.25: b = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.35, b, -.35, 0)      # gambar yang diperbesar dipertajam sedikit
        return im

    def warna(s):
        if hasattr(s, '_lut'): return s._lut
        n = s.C.get('warna', 'bersih'); x = np.linspace(0, 1, 256); S = lambda k: x + k * (3 * x ** 2 - 2 * x ** 3 - x)
        if n == 'asli': s._lut = None; return None
        if n not in ('bersih', 'hangat', 'sinema'): sys.exit('warna: bersih, hangat, sinema, atau asli')
        kuat, jenuh, (b, g, r) = {'bersih': (.20, 1.05, (1, 1, 1)), 'hangat': (.26, 1.04, (.94, 1, 1.04)), 'sinema': (.55, .96, (1.03, 1, .99))}[n]
        lut = np.stack([np.clip(S(kuat) * m, 0, 1) for m in (b, g, r)], 1); lut[:, 0] += .03 * (1 - x) ** 3 if n == 'sinema' else 0; abu = np.float32([.114, .587, .299]); s._lut = ((lut * 255).clip(0, 255).round().astype(np.uint8)[None], np.float32(jenuh * np.eye(3) + (1 - jenuh) * np.tile(abu, (3, 1)))); return s._lut

    def dagu(s, k):     # tinggi dagu di layar jadi, satu angka per adegan supaya tidak goyang
        if not hasattr(s, '_dagu'): s._dagu = {}
        a = s.bentuk(k); j = a[0]
        if j not in s._dagu:
            z = next((b[0] for b in s.adegan if b[0] > j), s.n0); v = []
            for q in s.muka:
                if not j <= q < z: continue
                if a[1] == 'penuh': y, h, y0, oh = s.kotak(q)[1], s.kotak(q)[3], 0, H
                elif a[1] == 'utuh': _, ay, _, ah, oh, yc = s.bidang(q); h = ah / float(s.zoom[q]); y = ay + (ah - h) * a[2].get('jangkar', .8); y0 = yc - oh / 2
                else: continue
                v.append(y0 + (s.muka[q]['bawah'] * s.i['h'] - y) / h * oh)
            s._dagu[j] = float(np.median(v)) if v else 0.
        return s._dagu[j]

    def fokuskan(s, im, topeng, k):     # orangnya sedikit lebih terang, latarnya sedikit lebih gelap dan lembut. Mic di depan orangnya tetap tajam
        f = float(s.C['fokus']); w, h = W // 2, H // 2; q = cv2.resize(topeng, (w, h), interpolation=cv2.INTER_AREA); l = 1 - np.clip((cv2.GaussianBlur(q, (0, 0), 1.2) - .3) / .65, 0, 1); e = .4 + 2.2 * f; kc = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
        latar = cv2.GaussianBlur(kc * l[..., None], (0, 0), e) / (cv2.GaussianBlur(l, (0, 0), e)[..., None] + 1e-3); latar = cv2.resize(latar, (W, H), interpolation=cv2.INTER_LINEAR)      # warna orangnya tidak ikut bocor ke latar
        l = cv2.resize(l, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; d = s.dagu(k); y = np.arange(H, dtype=np.float32); b = l * np.clip((d + 10 - y) / 150, 0, 1).astype(np.float32)[:, None, None]
        x = im.astype(np.float32); terang = x * (1 + .22 * f * (1 - x / 255)); return np.clip((x * (1 - b) + latar * b) * l * (1 - .32 * f) + terang * (1 - l) + .5, 0, 255).astype(np.uint8)

    def besarkan(s, im, b, t):
        u, sisa = t - b['a'], b['z'] - t; a = float(np.clip(sisa / .12, 0, 1)); uk = b['uk']; y = b['y']
        if b.get('angka'): p = float(keluar(u / .9)); teks = b.get('awalan', '') + f"{round(b['ke'] * p):,}".replace(',', '.') + b.get('akhiran', '')
        else: teks = b['teks']
        f = huruf(uk); w = int(f.getlength(b['teks']) + uk * .4); h = int(uk * 1.24); kunci = (teks, uk)
        if kunci not in s.simpan: im2 = coret(w, h, benih=7); ImageDraw.Draw(im2).text((w / 2, h / 2), teks, font=f, fill=HITAM + (255,), anchor='mm'); s.simpan[kunci] = pra(im2)
        spr = s.simpan[kunci]; g = float(halus(u / .28)); L = max(1, int(np.ceil(w * g))); spr = spr[:, :L]; tempel(im, spr, W / 2 - w / 2 + L / 2, y, a, 1.); return

    def dibelakang(s, im, b, t, topeng, k):     # kata besar di belakang orangnya
        asli = im.copy(); y = b['y']; u = t - b['a']; a = float(min(halus(u / .25), np.clip((b['z'] - t) / .15, 0, 1))); kunci = ('blk', b['teks'])
        if kunci not in s.simpan: s.simpan[kunci] = pra(tulis(b['teks'], b['uk'], STABILO, True)[0])
        tempel(im, s.simpan[kunci], W / 2, y, a, 1 + .05 * float(1 - keluar(u / .5))); q = topeng[..., None]; im[:] = (im * (1 - q) + asli * q + .5).astype(np.uint8)

    simpan = {}

    def susun(s, k, src):       # gambar orangnya, sesudah potongan dilebur
        im = s.dasar(k, src)
        for m in s.sambung:     # potongan bicara dilebur, tidak meloncat
            if m <= k < m + s.nlembut and m in s.tahan: 
                a = float(halus((k - m + 1) / (s.nlembut + 1))); lama = s.dasar(k, s.tahan[m]); q = H
                if s.C.get('punya_subtitle') and s.bentuk(k)[1] == 'utuh':      # bagian subtitle bawaan tidak ikut dilebur, supaya tulisannya tidak bertumpuk
                    _, ay, _, ah, oh, yc = s.bidang(k); h = ah / float(s.zoom[k]); q = int(np.clip(yc - oh / 2 + (.56 * s.i['h'] - ay - (ah - h) * s.bentuk(k)[2].get('jangkar', .8)) * oh / h, 80, H))
                if q == H: im = menyatu(lama, im, (k - m + 1) / (s.nlembut + 1)); continue      # geraknya rata, jadi tidak ada gambar yang terasa berhenti
                b = np.full((q, 1, 1), 1 - a, np.float32); b[-70:, 0, 0] *= np.linspace(1, 0, 70); im[:q] = (im[:q] * (1 - b) + lama[:q] * b + .5).astype(np.uint8)
        return im

    def efek(s, nama, dari, ke, maju):      # kartu gambarnya cuma boleh dipegang satu utas, padahal gambar() jalan di banyak utas
        def kerja():
            if s._pindah is None: s._pindah = Pindah(W, H)
            return s._pindah(nama, dari, ke, maju, **s.C['pindah'].get('atur', {}))
        return s._utas.submit(kerja).result()

    def gambar(s, k, src, topeng=None):
        t = k / float(s.fps); im = s.susun(k, src)
        if s.C.get('fokus') and topeng is not None and k < s.n0: im = s.fokuskan(im, topeng, k)
        im = s.turunkan(im, t); lut = s.warna(); warnai = lambda v: cv2.LUT(cv2.transform(v, lut[1]), lut[0]) if lut else v; im = warnai(im)
        for b in s.besar:
            if b.get('belakang') and b['a'] <= t < b['z'] and topeng is not None: s.dibelakang(im, b, t, topeng, k)
        for b in s.broll:
            if not b['a'] - 1e-6 <= t < b['z'] - 1e-6: continue
            u, sisa = t - b['a'], b['z'] - t; g = b['g'][min(len(b['g']) - 1, k - b['k0'])]; e = float(np.clip(1 - sisa / KELUAR, 0, 1)) if b['bentuk'] != 'belah' else 0.
            z = (1.01 + b.get('kuat', .05) * u / max(1, b['z'] - b['a'])) * (1 + .07 * e ** 2); h0, w0 = g.shape[:2]; r = b['ow'] / b['oh']; w = min(w0, h0 * r) / z; p = ambil(g, (w0 - w) * b.get('x', .5), (h0 - w / r) * b.get('y', .5), w, w / r, b['ow'], b['oh'])
            if b['bentuk'] == 'jauh': p = s.jendela(p, b.get('tengah', 848), s.buram(g))
            p = warnai(p) if b.get('warnai', True) else p
            buka = b['a'] < .05      # b-roll pembuka langsung penuh dari gambar pertama
            if b['bentuk'] != 'belah' and s.C.get('pindah'):      # efek pindah dari GL Transitions, lihat pindah.py
                q = s.C['pindah']; L = q.get('lama', .4); st = .5 / float(s.fps)
                if u + st < L and not buka: im = s.efek(q['masuk'], im, p, (u + st) / L)
                elif sisa - st < L: im = s.efek(q['keluar'], p, im, 1 - (sisa - st) / L)
                else: im = p.copy()
            elif b['bentuk'] != 'belah': a = float(min(1. if buka else halus((u + .5 / float(s.fps)) / .24), 1 - halus((e - .12) / .88))); cv2.addWeighted(p, a, im, 1 - a, 0, dst=im)
            else:
                a = float(min(halus((u + .5 / float(s.fps)) / .36), halus((sisa + .5 / float(s.fps)) / .3))); im = cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, b['geser'] * a]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); n = b['oh'] * a; q = cv2.warpAffine(p, np.float32([[1, 0, 0], [0, 1, n - b['oh']]]), (W, b['oh']), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im[:int(n)] = q[:int(n)]
        for m, jenis in s.tr:
            d = k - m; n = max(3, round(float(s.fps) * .1))
            if abs(d) > n: continue
            if jenis == 'kilat': a = .8 * (1 - abs(d) / (n + 1)) ** 1.6; im = cv2.addWeighted(im, 1 - a, np.full_like(im, (235, 252, 246)), a, 0)
            else: q = (1 - abs(d) / (n + 1)) ** 2; L = max(1, int(260 * q)) | 1; M = np.float32([[1, 0, (-1 if d < 0 else 1) * 240 * q], [0, 1, 0]]); im = cv2.blur(cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT), (L, 1))
        ada_besar = False
        for b in s.besar:
            if b['a'] <= t < b['z']: ada_besar = True; None if b.get('belakang') else s.besarkan(im, b, t)
        if not ada_besar:
            for f in s.frasa:
                if not f['a'] <= t < f['z']: continue
                if any(b['z'] <= t and f['a'] >= b['a'] - .3 and f['kata'][-1]['a'] < b['z'] for b in s.besar): continue      # sudah tampil sebagai kata besar
                turun = 960 - s.sub_y if s.bentuk(k)[1] == 'dua' else 0      # dua orang: subtitle di garis tengah
                p = float(keluar((t - f['a'] + .02) / .14)); a = float(min(p, np.clip((f['z'] - t) / .06, .0, 1))); sk = .95 + .05 * p; aktif = max((j for j, w in enumerate(f['kata']) if w['a'] - .03 <= t), default=-1)
                for j, w in enumerate(f['kata']):
                    x, y = W / 2 + (w['x'] - W / 2) * sk, turun + s.sub_y + (w['y'] - s.sub_y) * sk; g = float(halus((t - w['a'] + .06) / .13)) if j <= aktif else 0.; lepas = 0. if j == aktif or w['penting'] or j > aktif else float(np.clip((t - f['kata'][j + 1]['a'] + .05) / .05, 0, 1)); nyala = a * (1 - lepas)
                    tempel(im, w['putih'], x, y, a * (1 - g * (1 - lepas)), sk)
                    if g > 0 and nyala > 0: spr = w['stabilo']; full = spr.shape[1]; L = max(1, int(np.ceil(full * g))); tempel(im, spr[:, :L], x - (full - L) / 2 * sk, y, nyala, sk)
        if s.hook and k < round(HOOK * float(s.fps)):
            h1, y1, h2, y2 = s.hook; m = 1 + .07 * float(1 - keluar(t / .3)); tempel(im, h1, W / 2, y1); tempel(im, h2, W / 2, y2, 1., m)
        elif 'label' in s.pita: tempel(im, s.pita['label'], W / 2, s.z['atas'] + 30, float(np.clip((t - HOOK) / .25, 0, 1)))
        s.bandingkan(im, t)
        if 'ajakan' in s.pita and t > s.T - 2.6: tempel(im, s.pita['ajakan'], W / 2, s.z['bawah'] - 40, float(halus((t - s.T + 2.6) / .25)))
        if s.tutup and t > s.n0 / float(s.fps) - .07: im = (im * (1 - float(halus((t - s.n0 / float(s.fps) + .07) / .32)))).astype(np.uint8)
        return im

    # --- potongan bicara, perbandingan ---
    def _sambungan(s):          # loncatan kecil di kamera yang sama (bekas potongan mentah) dilebur. Ganti kamera sungguhan dibiarkan
        s.nlembut = max(4, round(LEMBUT * float(s.fps))); s.tahan = {}; s.sambung = []; X = [np.array(s.baca[n]) for n in (('beda', 'beda_atas') if s.C.get('punya_subtitle') else ('beda',))]
        def loncat(x, k): q = np.concatenate([x[max(1, k - 6):k], x[k + 1:k + 7]]); return x[k] > 1.5 and x[k] > 3.5 * float(np.median(q))
        pasti = {round(s.det(t, 'sambung') * float(s.fps)) for t in s.C.get('sambung', []) if s.m0 < t < s.m0 + s.n0 / float(s.fps)}      # sambungan dari rapat.py
        for k in range(2, s.n0 - 1):
            if (k in pasti or not s.C.get('sambung_saja') and any(loncat(x, k) for x in X)) and not any(abs(k - n) < s.nlembut for n in s.potong) and not any(abs(k - n) < s.nlembut for n, _ in s.tr) and k - (s.sambung or [-99])[-1] >= s.nlembut: s.sambung.append(k)

    def _banding(s):
        s.kartu = []; b = s.C.get('banding')
        if not b: return
        s.bd = (s.det(b['dari']), s.det(b['sampai']) if 'sampai' in b else s.T, b.get('turun', 215)); w, h = 448, 340
        for isi, nyala in ((b['kiri'], False), (b['kanan'], True)):
            im = Image.new('RGBA', (w * 2, h * 2)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 64, fill=(16, 18, 14, 226)); im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
            judul, besar, kecil, uang = isi; pas = lambda teks, uk, L: next(huruf(q) for q in range(uk, 10, -2) if huruf(q).getlength(teks) <= L)
            d.text((w / 2, 48), judul, font=pas(judul, 38, w - 50), fill=(255, 255, 255, 190), anchor='mm'); d.text((w / 2, 128), besar, font=pas(besar, 92, w - 56), fill=PUTIH + (255,), anchor='mm'); d.text((w / 2, 200), kecil, font=pas(kecil, 40, w - 50), fill=(255, 255, 255, 190), anchor='mm')
            f = pas(uang, 56, w - 110); L = int(f.getlength(uang) + 44)
            if nyala: im.alpha_composite(coret(L, 78, benih=5), ((w - L) // 2, 238))
            d = ImageDraw.Draw(im); d.text((w / 2, 277), uang, font=f, fill=(HITAM if nyala else PUTIH) + (255,), anchor='mm'); s.kartu.append(pra(im))

    def turunkan(s, im, t):     # gambarnya turun pelan memberi tempat untuk perbandingan
        if not s.kartu: return im
        a, z, g = s.bd; p = float(halus((t - a) / .8) * (1 - halus((t - z + .6) / .6) if z < s.T - .05 else 1)) * g
        return im if p < .01 else cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, p]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def bandingkan(s, im, t):
        if not s.kartu: return
        a, z, _ = s.bd; akhir = float(1 - halus((t - z + .35) / .35)) if z < s.T - .05 else 1.
        for j, c in enumerate(s.kartu): u = float(halus((t - a - .3 - .55 * j) / .55)); tempel(im, c, W / 2 + (-1, 1)[j] * 236, 318 - 46 * (1 - u), u * akhir, .96 + .04 * u)

    # --- gambar mentah, sudah dibersihkan dari gambar kembar ---
    def mentah(s):
        batas = {*s.baca['ganti'], *s.potong, *s.sambung}      # gambar di dua sisi potongan tidak pernah dicampur
        kembar = set(s.baca['kembar']); antre = deque(); k = 0; alir = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); akhir = None

        def antara(a, b):       # gambar di tengah dua gambar, dari arah gerak tiap titik
            h, w = a.shape[:2]; q = 4; ga, gb = (cv2.cvtColor(cv2.resize(v, (w // q, h // q), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for v in (a, b)); f = cv2.resize(alir.calc(ga, gb, None), (w, h)) * q; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            return cv2.addWeighted(cv2.remap(a, xx - f[..., 0] / 2, yy - f[..., 1] / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, cv2.remap(b, xx + f[..., 0] / 2, yy + f[..., 1] / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, 0)
        sumber = pembaca(s.S, s.i, s.m0, (s.n0 + .5) / float(s.fps)); dep = next(sumber); lalu = dep
        if s.buka:              # tahan gambar mata terbuka di awal
            for _ in range(s.buka): dep = next(sumber)
            for _ in range(s.buka): yield dep; k += 1
        while dep is not None:
            nanti = next(sumber, None); im = dep
            if k in kembar and nanti is not None and k + 1 not in kembar and not {k, k + 1} & batas: im = antara(lalu, nanti)
            if k + 1 in s.sambung: s.tahan[k + 1] = im.copy()
            yield im; lalu, dep, akhir = dep, nanti, im; k += 1
        for _ in range(max(0, s.N - k)): yield akhir


def suara(r, tujuan):         # suara asli tidak diubah, hanya dikeraskan atau dipelankan sampai -14 LUFS
    ff = lambda *a: subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *a], capture_output=True, text=True, check=True).stderr
    if not r.i['suara']: ff('-f', 'lavfi', '-i', f'anullsrc=r={R}:cl=stereo', '-t', f'{r.T:.5f}', tujuan); return 0.
    mentah = tujuan + '.0.wav'; ff('-ss', f'{r.m0:.4f}', '-i', r.S, '-vn', '-ac', '2', '-ar', str(R), '-af', f'apad,atrim=0:{r.T:.5f},afade=t=out:st={max(0, r.n0 / float(r.fps) - .03):.4f}:d=0.03', '-c:a', 'pcm_f32le', mentah)
    if r.C.get('efek_suara'):       # sfx/: wus masuk ke b-roll dan transisi, tarikan plus pop waktu balik ke orangnya. Puncak bunyinya pas di gambar berganti
        import wave
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mentah, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); kuat = np.percentile(np.abs(x), 99); F = float(r.fps)
        def taruh(nama, t, keras):
            w = wave.open(f'{os.path.dirname(os.path.abspath(__file__))}/sfx/{nama}.wav'); e = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); e /= np.abs(e).max(); g = np.sqrt(np.convolve(e ** 2, np.ones(960) / 960, 'same')); p = int(t * R) - int(g.argmax()); d = max(0, -p); p = max(0, p); q = min(len(e) - d, len(x) - p)
            if q > 0: x[p:p + q] += (e[d:d + q] * kuat * keras)[:, None]
        L = r.C['pindah'].get('lama', .4) / 2 if r.C.get('pindah') else 0      # dengan efek pindah, gambarnya berganti di tengah efek
        for t in [m / F for m, _ in r.tr] + [b['a'] + (L or .05) for b in r.broll if b['a'] >= .05]: taruh('masuk', t, .34)
        for b in r.broll: taruh('kembali', b['z'] - (L or .12), .26); taruh('pop', b['z'] - (L - .06 if L else .06), .2)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', mentah], input=x.tobytes(), check=True)
    s = ff('-i', mentah, '-af', 'ebur128=peak=true', '-f', 'null', '-'); s = s[s.rindex('Summary'):]; I, P = float(re.search(r'I:\s+(-?[\d.]+|-inf)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', s)[1])
    g = 0 if I < -60 else float(np.clip(-14 - I, -20, 24)); lim = [f'aresample=192000,alimiter=limit={10 ** (-1.6 / 20):.4f}:attack=2:release=60:level=0,aresample={R}'] if P + g > -1.5 else []
    ff('-i', mentah, '-af', ','.join([f'volume={g:.2f}dB', *lim]), '-c:a', 'pcm_f32le', tujuan); os.remove(mentah); return g


class Topeng:
    def __init__(s):
        import mediapipe as mp
        from mediapipe.tasks import python as t
        from mediapipe.tasks.python import vision as v
        s.mp = mp; s.d = v.ImageSegmenter.create_from_options(v.ImageSegmenterOptions(base_options=t.BaseOptions(model_asset_path=f'{ALAT}/segmen.tflite'), output_confidence_masks=True)); s.lalu = None

    def tutup(s): s.d.close()

    def __call__(s, im, baru=False):
        s.lalu = None if baru else s.lalu      # potongan baru, bayangan lama dibuang
        k = cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA); m = np.squeeze(s.d.segment(s.mp.Image(image_format=s.mp.ImageFormat.SRGB, data=cv2.cvtColor(k, cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view()).astype(np.float32)
        m = m if s.lalu is None else .65 * m + .35 * s.lalu; s.lalu = m; m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR); return np.clip((m - .35) / .4, 0, 1)


def jalan():
    if len(sys.argv) < 4 or sys.argv[2] not in ('uji', 'jadi') or (sys.argv[2] == 'jadi' and len(sys.argv) < 5): sys.exit(__doc__)
    r = Rakit(sys.argv[1], sys.argv[3]); F = float(r.fps); nama = os.path.splitext(os.path.basename(sys.argv[1]))[0]; K = os.path.join(tempfile.gettempdir(), 'stabilo-' + nama); os.makedirs(K, exist_ok=True); blk = [b for b in r.besar if b.get('belakang')]; topeng = Topeng() if blk or r.C.get('fokus') else None; pindah = {*r.potong, *r.sambung, *r.baca['ganti']}
    if 'kartu' in r.C: r.hook, r.frasa, r.besar = None, [], []
    if any('lambat' in b for b in r.broll): sys.exit('"lambat" dikerjakan mulus.py dulu')
    if not 0 <= float(r.C.get('fokus') or 0) <= 1: sys.exit('fokus: 0 sampai 1')
    perlu = lambda k: r.C.get('fokus') or any(b['a'] - .2 <= k / F < b['z'] for b in blk)
    if sys.argv[2] == 'uji':
        saat = {0, .3, 1., HOOK - .05, HOOK + .05, r.T - .1} | {x for a in r.potong for x in (a / F, a / F + .5)} | {f['a'] + (f['z'] - f['a']) * .6 for f in r.frasa} | {x for b in r.broll + r.besar for x in (b['a'] + .1, (b['a'] + b['z']) / 2, b['z'] - .1)} | {m / F for m, _ in r.tr}
        lihat = sorted({min(r.N - 1, max(0, round(x * F))) for x in saat}); kol = 8; w, h = 270, 480; L = np.zeros((-(-len(lihat) // kol) * h, kol * w, 3), np.uint8)
        for k, src in enumerate(r.mentah()):
            m = topeng(r.susun(k, src), k in pindah or any(0 <= k - m < r.nlembut for m in r.sambung)) if topeng and perlu(k) else None
            if k not in lihat: continue
            v = cv2.resize(r.gambar(k, src, m), (w, h), interpolation=cv2.INTER_AREA); cv2.putText(v, f'{k / F:.2f}', (6, 24), 0, .7, (0, 0, 0), 5, cv2.LINE_AA); cv2.putText(v, f'{k / F:.2f}', (6, 24), 0, .7, (0, 230, 255), 2, cv2.LINE_AA); j = lihat.index(k); L[j // kol * h:(j // kol + 1) * h, j % kol * w:(j % kol + 1) * w] = v
        cv2.imwrite(f'{K}/uji.png', L); topeng and topeng.tutup(); print(f'Panjang {r.T:.2f} detik, {len(lihat)} gambar. Lihat: {K}/uji.png'); return
    naik = suara(r, f'{K}/suara.wav'); hasil = sys.argv[4]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(r.fps), '-i', '-', '-i', f'{K}/suara.wav', '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '24M', '-bufsize', '48M', '-profile:v', 'high',
        '-g', str(round(F * 2)), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', str(R), '-movflags', '+faststart', f'{K}/jadi.mp4'], stdin=subprocess.PIPE)
    sampul = None; cocok = [k for k, f in r.muka.items() if .5 * F <= k < (HOOK - .1) * F and f['pejam'] <= r.pejam - .06 and not any(b['a'] <= k / F <= b['z'] for b in r.broll)]; ks = min(cocok, key=lambda k: r.muka[k]['pejam']) if cocok else min(r.N - 1, round(1.2 * F))
    if 'sampul' in r.C: ks = int(np.clip(round(r.det(r.C['sampul']) * F), 0, r.N - 1))
    cv2.setNumThreads(1)
    with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
        antre = deque(); n = 0

        def ambil_satu():
            nonlocal sampul, n
            im = antre.popleft().result(); p.stdin.write(im.tobytes()); sampul = im.copy() if n == ks else sampul; n += 1
        for k, src in enumerate(r.mentah()):
            if k >= r.N: break
            m = topeng(r.susun(k, src), k in pindah or any(0 <= k - m < r.nlembut for m in r.sambung)) if topeng and perlu(k) else None; antre.append(ex.submit(r.gambar, k, src, m))
            if len(antre) >= 10: ambil_satu()
            for b in r.broll:
                if n > round(b['z'] * F) + 12 and len(b['g']) > 1: b['g'] = b['g'][-1:]      # b-roll yang sudah lewat dibuang dari memori
        while antre: ambil_satu()
    topeng and topeng.tutup(); p.stdin.close()
    if p.wait() or n != r.N: sys.exit(f'Gagal menulis video ({n} dari {r.N} gambar)')
    os.replace(f'{K}/jadi.mp4', hasil) if os.stat(K).st_dev == os.stat(os.path.dirname(os.path.abspath(hasil))).st_dev else subprocess.run(['mv', f'{K}/jadi.mp4', hasil], check=True)
    if sampul is not None: cv2.imwrite(os.path.splitext(hasil)[0] + '-sampul.jpg', sampul, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(f'Jadi: {hasil} ({r.T:.2f} detik, {F:.2f} gambar per detik, suara {naik:+.1f} dB). Sekarang jalankan periksa.py')


if __name__ == '__main__': jalan()
