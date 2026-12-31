"""QC wajib. Semua baris harus LULUS sebelum video dikirim. Ada yang GAGAL = perbaiki, buat ulang, periksa lagi.

  PYTHON periksa.py ISIAN.json FOLDER HASIL.mp4     -> tabel + lembar gambar HASIL-qc.png
"""
import json, os, re, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inti import H, W, Wajah, batas_pejam, beda, info, pembaca
from pembuka import pembuka
from rakit import HOOK, Rakit

DOBEL, LAJU, LOMPAT, KEDIP = 60, .20, .03, 2.      # zoom paling cepat 20% per detik, lompatan ukuran di potongan paling besar 3%, sesudah detik 0 kedip dan menunduk boleh, paling lama 2 detik (aturan pemilik 27 Des 2026)
if len(sys.argv) < 4: sys.exit(__doc__)
r = Rakit(sys.argv[1], sys.argv[2]); C, V = r.C, sys.argv[3]; i = info(V); F = float(r.fps); baris = []
if 'kartu' in C: import kartu; r.frasa = [dict(a=f['a'], z=f['z'], teks=' '.join(w[2] for w in f['kata']), y1=(y := kartu.Y if f['kartu'] is None else kartu.YK) - 45, y2=y + 45) for f in kartu.baris(C, r.D, r.T)]      # subtitle yang benar-benar tampil
cek = lambda nama, ok, ket, saran='': baris.append(('LULUS' if ok else 'GAGAL', nama, ket, '' if ok else saran))
catat = lambda nama, ket: baris.append(('LIHAT', nama, ket, ''))
det = lambda k: f'{k / F:.2f}'

# 1. baca video jadi sekali: gambar kecil untuk gerak, wajah untuk mata
cari = Wajah(); lalu, d, wajah, gelap, foto = None, [], {}, [], {}; ingin = {round(x * F) for x in (0, .5, 1, HOOK - .1, HOOK + .05)} | {min(r.N - 1, round((f['a'] + f['z']) / 2 * F)) for f in r.frasa} | {round((b['a'] + b['z']) / 2 * F) for b in r.broll + r.besar} | {r.n0 - 3, r.N - 1} | ({round((r.bd[0] + 1.6) * F)} if r.kartu else set())
akhir_awal = round(.6 * F); titik = {k for p in r.potong for k in range(p, p + 3)}; k = -1
for k, im in enumerate(pembaca(V, i, kecil=540)):
    g = cv2.cvtColor(cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); d.append(beda(g, lalu) if lalu is not None else 0); lalu = g
    if g.mean() < 8 and k < r.n0 - 3: gelap.append(k)
    if k <= akhir_awal or k in titik or k % 2 == 0 or r.n0 - 8 <= k < r.n0: wajah[k] = cari(im)
    if k in ingin: foto[k] = im.copy()
n = k + 1; d = np.array(d); cari.tutup()
def tetap(k, f): return any(abs(f['x'] - q['x']) < .12 and abs(f['y'] - q['y']) < .08 for j in range(k - 2, k + 3) if j != k for q in wajah.get(j, []))
wajah = {k: ([f for f in fs if tetap(k, f)] or fs) if len(fs) > 1 else fs for k, fs in wajah.items()}      # tangan yang bergerak kadang dikira wajah selama satu dua gambar

# 2. gambar 1080p
cek('Ukuran 1080p', (i['w'], i['h']) == (W, H), f"{i['w']}x{i['h']}", 'harus 1080x1920')
naik = 1.; sempit = W0 = r.i['w']
for a, jenis, op in r.adegan: sempit = min(sempit, r.cw if jenis == 'penuh' else min(W0 / 2, r.i['h'] * 9 / 8) if jenis == 'dua' else (op.get('area') or [0, 0, r.utuhkan])[2])
naik = W / sempit * float(r.zoom.max()); mentah_ok = min(r.i['w'], r.i['h']) >= 1080
cek('Video mentah 1080p', mentah_ok, f"{r.i['w']}x{r.i['h']}", 'mentahnya kurang tajam. Minta versi 1080p atau lebih. Mengubah ukuran saja tidak membuatnya tajam')
cek('Tidak terlalu diperbesar', naik <= 2.6, f'{naik:.2f}x', 'kecilkan zoom, pakai adegan "utuh", atau minta mentah yang lebih besar')
for b in r.broll: cek(f"B-roll tajam {b['dari']}", b['tajam'] >= (.55 if b['bentuk'] != 'belah' else .7), f"{b['tajam']:.2f}", 'ambil b-roll yang lebih besar (uhd) atau yang tegak')

# 3. tidak patah
pts = np.array([float(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', V], capture_output=True, text=True, check=True).stdout.replace(',', ' ').split()]); jarak = np.diff(np.sort(pts))
cek('Jarak gambar rata', len(jarak) and np.ptp(jarak) < .002 and abs(1 / jarak.mean() - F) < .05, f'{1 / jarak.mean():.2f} gambar per detik', 'buat ulang dengan rakit.py')
dobel = []
efek = {k for m, _ in r.tr for k in range(m - 4, m + 6)} | {k for b in r.broll for k in list(range(round(b['a'] * F), round((b['a'] + .4) * F))) + list(range(round((b['z'] - .62) * F), round(b['z'] * F) + 2))} | {c - q for c in r.potong for q in (0, 1, 2)}      # hasil penghalusan mengulang satu gambar tepat sebelum potongan, tidak terlihat
tenang = [k for k in range(1, min(n, r.n0 - 3)) if k not in efek]      # patokan gerak tidak boleh diambil dari kilat atau pudar, nanti gambar biasa disangka dobel
for k in tenang:
    s = np.array([d[q] for q in [q for q in tenang if q < k][-5:] + [q for q in tenang if q > k][:5] if abs(q - k) <= F]); m = np.median(s) if len(s) else 0
    if m > .30 and d[k] < .14 * m: dobel.append(k)
beku, mulai = [], None
for k in range(1, n + 1):
    diam = k < min(n, r.n0) and d[k] < .02
    if diam and mulai is None: mulai = k
    if not diam and mulai is not None:
        if (k - mulai) / F > .25: beku.append((mulai, k))
        mulai = None
cek('Tidak ada gambar dobel', not dobel, f"{len(dobel)} gambar" + (f" di detik {', '.join(det(k) for k in dobel[:12])}" if dobel else ''), 'tutup bagian itu dengan b-roll, atau minta mentah yang tidak patah')
cek('Tidak membeku', not beku, ', '.join(f'{det(a)}-{det(b)}' for a, b in beku) or 'lancar', 'tutup dengan b-roll atau minta mentah yang utuh')
p = np.stack([np.array([r.kotak(k)[0], r.kotak(k)[2]]) for k in range(r.N)]); gerak = np.abs(np.diff(p[:, 0] / p[:, 1] * W, n=2, axis=0)); gerak[[k for k in range(len(gerak)) if r.bentuk(k)[1] != 'penuh' or k >= r.n0 - 4]] = 0; skala = np.array([r.zoom[k] * (r.i['w'] / r.bidang(k)[2] if r.bentuk(k)[1] == 'utuh' else 1.8) for k in range(r.N)]); z2 = np.abs(np.diff(skala * W / 2 / skala.mean(), n=2)); y2 = np.abs(np.diff([r.bidang(k)[5] if r.bentuk(k)[1] == 'utuh' else 0 for k in range(r.N)], n=2)); z2 = np.maximum(z2, y2); potong = {q for c in r.potong + r.ulang for q in range(c - 3, c + 3)}
kasar = [k for k in range(len(z2)) if k not in potong and max(gerak[k], z2[k]) > 9 * 30 / F]; cek('Zoom dan geser halus', not kasar, f'sentakan terbesar {max([max(gerak[k], z2[k]) for k in range(len(z2)) if k not in potong] or [0]):.1f} titik', f"kasar di detik {', '.join(det(k) for k in kasar[:5])}. Perpanjang lamanya zoom")
ditutup = lambda k: any(b['bentuk'] != 'belah' and (b['a'] + .2) * F <= k <= (b['z'] - .5) * F for b in r.broll)
laju = np.abs(np.diff(np.log(skala))) * F; cepat = [k for k in range(min(len(laju), r.n0 - 2)) if laju[k] > LAJU and not {k, k + 1} & {q for c in r.potong for q in (c - 1, c, c + 1)} and not ditutup(k)]
cek('Zoom pelan', not cepat, f'paling cepat {max([laju[k] for k in range(min(len(laju), r.n0 - 2)) if k + 1 not in r.potong and not ditutup(k)] or [0]) * 100:.0f}% per detik, batas {LAJU * 100:.0f}%', f"terlalu cepat di detik {', '.join(det(k) for i, k in enumerate(cepat) if not i or k - cepat[i - 1] > 3)}. Pakai zoom otomatis atau perpanjang lamanya")
bolak = []; batas = sorted({0, r.n0 - 2, *r.potong, *r.ulang})      # dalam satu gambar zoom cuma boleh satu arah
for a, b in zip(batas, batas[1:]):
    v = np.diff(np.log(skala[a:b])) if b - a > 2 else np.zeros(1); v = np.array([0. if ditutup(a + q) else x for q, x in enumerate(v)]); maju, mundur = v[v > 0].sum(), -v[v < 0].sum()
    if min(maju, mundur) > .004: bolak.append((a, b))
cek('Zoom satu arah', not bolak, ', '.join(f'{det(a)}-{det(b)}' for a, b in bolak) or 'tidak bolak-balik', 'kosongkan "zoom" supaya otomatis, atau ulang dari awal di balik b-roll')
def kamera_lain(k):        # sudut kamera yang lain: ukuran wajah di mentahnya sendiri sudah beda jauh, jadi lompatannya wajar
    if k not in r.baca['ganti']: return False
    s1, s2 = ([r.muka[q]['w'] for q in r.muka if a <= q < b] for a, b in ((k - 1.5 * F, k), (k, k + 1.5 * F))); return bool(s1 and s2) and abs(np.log(np.median(s1) / np.median(s2))) > .25
lompat = [(k, skala[k] / skala[k - 1] - 1) for k in r.potong if 0 < k < r.n0 and r.bentuk(k)[1] == r.bentuk(k - 1)[1] and abs(np.log(skala[k] / skala[k - 1])) > LOMPAT and not ditutup(k) and not kamera_lain(k)]
cek('Ukuran orang tidak melompat', not lompat, ', '.join(f'{det(k)} ({v * 100:+.0f}%)' for k, v in lompat) or 'rata', 'samakan lebar "area" di kedua adegan, atau tutup potongannya dengan b-roll')
loncat = [k for k in range(1, min(n, r.n0 - 3)) if k not in potong and d[k] > 14 and d[k] > 5 * np.median(d[max(1, k - 8):k + 9]) and not any(abs(k - m) <= F * .15 for m, _ in r.tr) and not any(min(abs(k / F - b['a']), abs(k / F - b['z'])) < .45 for b in r.broll) and not any(min(abs(k / F - b['a']), abs(k / F - b['z'])) < .35 for b in r.besar) and abs(k / F - HOOK) > .1]
cek('Tidak ada loncatan aneh', not loncat, ', '.join(det(k) for k in loncat[:5]) or 'tidak ada', 'lihat gambar di detik itu')
# wajah dobel: potongan mentah yang posenya jauh berbeda tidak bisa dilebur. Diukur di wajahnya: seberapa gagal gambar sesudah potongan digeser menjadi gambar sebelumnya
tampak = {m for m in r.sambung if not any(b['bentuk'] != 'belah' and (b['a'] + .24) * F <= m <= (b['z'] - .55) * F for b in r.broll)}; sisa, lalu, cari = {}, None, Wajah()
for k, im in enumerate(pembaca(os.path.join(sys.argv[2], C['sumber']), r.i, r.m0, r.n0 / F, 960) if tampak else ()):
    if k in tampak and lalu is not None:
        w = max(cari(im) or cari(lalu) or [dict(x=.5, y=.35, w=.3, h=.4)], key=lambda v: v['w']); hh, ww = im.shape[:2]; x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in (((w['x'] - .8 * w['w']) * ww, ww), ((w['x'] + .8 * w['w']) * ww, ww), ((w['y'] - .8 * w['h']) * hh, hh), ((w['y'] + .7 * w['h']) * hh, hh)))
        p, q = (cv2.cvtColor(cv2.resize(v[y0:y1, x0:x1], (200, round(200 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY) for v in (lalu, im)); f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(p, q, None)
        yy, xx = np.mgrid[:p.shape[0], :p.shape[1]].astype(np.float32); e = np.abs(cv2.remap(q, xx + f[..., 0], yy + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) - p); sisa[k] = float(np.percentile(cv2.GaussianBlur(e, (0, 0), 3), 99))
    lalu = im.copy()
cari.tutup(); ganda = [k for k, v in sisa.items() if v > DOBEL]
cek('Wajah tidak dobel di sambungan', not ganda, ', '.join(f'{det(k)} ({v:.0f})' for k, v in sisa.items()) or 'tidak ada sambungan terlihat', f"detik {', '.join(det(k) for k in ganda)}: mulai adegan baru tepat di potongan itu dengan area sedikit beda, atau tutup dengan b-roll")

# 4. mata
def besar(fs): return max(fs, key=lambda f: f['w'] * f['h']) if fs else None
def tertutup(k): return any(b['a'] - .05 <= k / F <= b['z'] + .05 for b in r.broll)
W1 = {k: besar(v) for k, v in wajah.items() if v}; batas = batas_pejam(W1); awal = [k for k in range(min(n, round(.35 * F))) if k in wajah]
if W1:
    biasa = float(np.percentile([f['pejam'] for f in (r.muka or W1).values()], 10)); batas0 = min(batas, max(.25, min(.45, biasa + .08) if biasa > .3 else .25))      # detik 0 lebih ketat: mata menunduk pun kelihatan merem
    pejam = [k for k in awal if k in W1 and W1[k]['pejam'] > batas0 and (k / F < .25 or not any(x <= r.m0 + k / F <= y for x, y in C.get('mata_dicek', [])))]; cek('Mata terbuka di detik 0', 0 in W1 and not pejam, 'terbuka' if 0 in W1 and not pejam else 'wajah tidak terlihat' if 0 not in W1 else f"merem atau menunduk di detik {', '.join(det(k) for k in pejam[:4])}", 'geser "mulai" ke saat matanya terbuka')
    a = [c for c in r.potong[1:] if not tertutup(c) and not any(x <= r.m0 + c / F + .02 <= y for x, y in C.get('mata_dicek', [])) and c in W1 and all(q in W1 and W1[q]['pejam'] > batas for q in (c, c + 1, c + 2))]; cek('Mata terbuka di awal tiap adegan', not a, f"{len(r.potong)} adegan" if not a else ', '.join(det(k) for k in a), 'tutup pergantiannya dengan b-roll atau kilat')
    ks = sorted(W1); lama, m0 = [], None
    for k in ks + [10 ** 9]:
        if m0 is not None and k - akhir > .35 * F:        # wajah sempat tidak terlihat (membelakangi kamera), itu bukan merem
            if (akhir - m0) / F > KEDIP: lama.append((m0, akhir))
            m0 = None
        if k < 10 ** 9 and W1[k]['pejam'] > batas and not tertutup(k) and not any(a <= r.m0 + k / F <= b for a, b in C.get('mata_dicek', [])): m0 = k if m0 is None else m0; akhir = k
        elif m0 is not None:
            if (akhir - m0) / F > KEDIP: lama.append((m0, akhir))
            m0 = None
    cek('Mata terbuka sepanjang video', not lama, ', '.join(f'{det(a)}-{det(b)}' for a, b in lama) or 'hanya kedip biasa', 'tutup dengan b-roll')
    ujung = [k for k in W1 if r.n0 - 8 <= k < r.n0 - 2 and not tertutup(k)]; cek('Mata terbuka di akhir', not ujung or any(W1[k]['pejam'] <= batas for k in ujung), 'baik', 'akhiri sedikit lebih cepat atau lambat')
else: catat('Mata', 'tidak ada wajah di video ini. Pastikan itu memang benar')

# 5. tulisan
if 'hook' in C: y0, y1 = (int(v / 2) for v in (r.hook_y - r.hook_h / 2, r.hook_y + r.hook_h / 2)); hijau = lambda k: float((np.abs(foto[k][max(0, y0):y1].astype(int) - (58, 255, 214)).max(2) < 40).mean()) if k in foto else 0; ka, kb = hijau(round(F)), hijau(round((HOOK + .05) * F)); cek(f'Hook tampil, hilang di detik {HOOK:g}', ka > .05 and kb < ka * .35, f'warna hook detik 1: {ka * 100:.0f}%, detik {HOOK + .05:g}: {kb * 100:.0f}%', 'buat ulang'); cek('Hook pendek', sum(len(x.split()) for x in C['hook']) <= 8, f"{sum(len(x.split()) for x in C['hook'])} kata", 'maksimal 8 kata')
else: cek('Ada hook', False, 'kosong', 'isi "hook" 3 atau 4 baris pendek')
for x in pembuka(C, r.D, r._kata()): cek(*x)
if r.hook and C['platform'] == 'tiktok': cek('Hook utuh di halaman profil', r.hook[1] - 45 >= 240, f'baris 1 mulai di {r.hook[1] - 45:.0f}, profil memotong di 240', 'turunkan hook_y dan y di adegan, sekitar 90')
Z = r.z; atas = r.hook_y - r.hook_h / 2 if r.hook else 999; cek('Tulisan di tempat aman', atas >= Z['atas'] - 40 and all(f['y1'] > Z['atas'] and f['y2'] < Z['bawah'] for f in r.frasa), f"platform {C['platform']}", 'pindahkan hook_y atau sub_y')
if r.hook and r.frasa: cek('Hook tidak menabrak subtitle', r.hook_y + r.hook_h / 2 < min([f['y1'] for f in r.frasa if f['a'] < HOOK] or [9999]), 'terpisah', 'naikkan hook_y')
kena = set()
def menetap(k, f):      # telapak tangan kadang sekejap terbaca sebagai wajah; wajah sungguhan terbaca terus di tempat yang sama
    adegan = lambda q: sum(c <= q for c in r.potong); dekat = [q for q in wajah if abs(q - k) <= .5 * F and adegan(q) == adegan(k) and not tertutup(q)]
    return 2 * sum(any(abs(o['x'] - f['x']) < .6 * f['w'] and abs(o['mata'] - f['mata']) < .6 * f['h'] for o in wajah[q] or []) for q in dekat) >= len(dekat)
for k, fs in wajah.items():         # dicek di video jadi, jadi berlaku untuk semua bentuk adegan
    t = k / F
    if any(b['a'] - .05 <= t <= b['z'] + .05 and b['bentuk'] != 'belah' for b in r.broll): continue
    turun = 960 - r.sub_y if r.bentuk(min(k, r.N - 1))[1] == 'dua' else 0; ada_besar = any(b['a'] <= t < b['z'] for b in r.besar); kotak = [] if ada_besar else [(f['y1'] + turun, f['y2'] + turun) for f in r.frasa if f['a'] <= t < f['z']]
    kotak += [(b['y'] - b['uk'] * .6, b['y'] + b['uk'] * .6) for b in r.besar if b['a'] <= t < b['z'] and not b.get('belakang')] + ([(r.hook_y - r.hook_h / 2, r.hook_y + r.hook_h / 2)] if r.hook and t < HOOK else [])
    kotak += [(1066, 1496) for q in C.get('kartu', []) if q['dari'] - r.m0 + .3 <= t < q['sampai'] - r.m0 - .1]
    for f in fs:
        if f['w'] < .12 or not menetap(k, f): continue
        if any(q['dari'] - r.m0 <= t < q['sampai'] - r.m0 for q in C.get('kartu', [])) and (f['y'] - f['h'] / 2) * H > 1066 and (f['y'] + f['h'] / 2) * H < 1496: continue      # kartunya tidak tembus pandang: "wajah" di dalamnya cuma ikon
        mata, mulut = f['mata'] * H, f['mulut'] * H - 14
        if any(a < mata + 22 and b > mata - 22 for a, b in kotak): kena.add('mata ' + det(k))
        if any(a < mulut < b for a, b in kotak): kena.add('mulut ' + det(k))
kena = {x for x in kena if x[:4] == 'mata' or sum(y[:5] == 'mulut' for y in kena) > 1}      # mulut lewat sekejap tidak apa-apa
cek('Tulisan tidak menutup mata dan mulut', not kena, ', '.join(sorted(kena)[:5]) or 'bersih', 'geser sub_y atau hook_y, atau pakai adegan "utuh"')
if not C.get('punya_subtitle'):
    K = r._kata(); cek('Ada subtitle', len(K) > 3, f'{len(K)} kata', 'jalankan dengar.py lalu isi "kata"')
    balik = [x for a, b, x in K if b < a]; cek('Waktu subtitle urut', not balik, 'urut', str(balik[:4])); kebal = [f"{f['teks']} ({f['z'] - f['a']:.2f} dtk)" for f in r.frasa if f['z'] - f['a'] < .3]; cek('Subtitle sempat dibaca', not kebal, f'{len(r.frasa)} baris', '; '.join(kebal[:4]))
    hilang = [x for a, b, x in K for q in r.besar if q['a'] + .1 <= r.det(a) < q['z'] - .15 and not q.get('angka') and x.lower().strip('.,!?') not in q['teks'].lower()]; cek('Tidak ada kata yang hilang', not hilang, 'lengkap', f'tertutup kata besar: {hilang[:6]}. Persempit waktunya')
    P = {str(x).lower() for x in C.get('penting', [])}; ada = {re.sub(r'[.,!?…"]', '', x).lower() for *_, x in K}; cek('Kata penting ditandai', P and P <= ada, f'{len(P)} kata', f'isi "penting" dengan kata yang memang diucapkan. Tidak ketemu: {sorted(P - ada)[:5]}')

# 6. isi editing lengkap, jangan ada yang ketinggalan
asli = C.get('punya_subtitle'); z = r.zoom; tengah = [(lambda b: (b[0] + b[2] / 2) / b[2])(r.bidang(k)) for k in range(r.n0)]
samping = max([abs(tengah[k + round(F / 2)] - tengah[k]) * 2 for k in range(0, r.n0 - round(F / 2), 3) if not any(k < c <= k + F / 2 for c in r.potong)] or [0]); cek('Kamera tidak geser ke samping', samping <= .05, f'paling jauh {samping:.0%} per detik', 'pakai adegan "utuh" dengan "area" tetap')
if r.broll: cek('Ada SFX masuk dan keluar b-roll', bool(C.get('efek_suara')), 'ada' if C.get('efek_suara') else 'mati', 'isi "efek_suara": true')
cek('Ada zoom', np.ptp(z) > .03, f'{z.min():.2f}-{z.max():.2f}', 'isi "zoom" atau biarkan otomatis')
cek('Ada b-roll', bool(r.broll) or 'broll' in C.get('catatan', ''), f'{len(r.broll)} potong', 'tambah b-roll. Kalau brief melarang, tulis alasannya di "catatan" dengan kata broll'); cek('Ada warna', 'warna' in C, C.get('warna', 'belum dipilih'), 'pilih "warna"'); cek('Ada transisi', bool(r.tr) or len(r.broll) > 0 or (len(r.potong) > 3 and 'broll' in C.get('catatan', '')), f'{len(r.tr)} transisi' if r.tr or r.broll else f'{len(r.potong)} pergantian gambar bawaan, tanpa b-roll', 'isi "transisi"')
if C.get('orang_min'): tampak = 1 - sum(b['z'] - b['a'] for b in r.broll if b['bentuk'] != 'belah') / r.T; cek('Orangnya cukup lama terlihat', tampak >= C['orang_min'], f"{tampak:.0%} dari video, minimal {C['orang_min']:.0%}", 'kurangi atau pendekkan b-roll, atau pakai bentuk "belah" supaya orangnya tetap terlihat')
tump = kartu.tumpuk(C, r.D, r.T) if C.get('susun') else []
cek('Ada kata besar atau angka', bool(r.besar) or asli or bool(tump), f'{len(r.besar) + len(tump)}', 'tambah satu "besar" atau "angka" di kalimat terkuat')
celah = sorted([0.] + [b['a'] for b in tump] + [x for b in r.broll + r.besar for x in (b['a'], b['z'])] + [x for q in C.get('kartu', []) for x in [q['dari'] - r.m0] + [w[0] - r.m0 for w in r._kata() for i in q['isi'] if kartu.polos(w[2]) == kartu.polos(i.get('kata', '')) and q['dari'] <= w[0] < q['sampai']]] + [m / F for m, _ in r.tr] + [c / F for c in r.potong] + [k / F for k in range(1, r.N - 1) if abs(z[k + 1] - z[k]) > .0004] + [r.T]); sepi = [(a, b) for a, b in zip(celah, celah[1:]) if b - a > 5]; cek('Tidak ada bagian sepi', not sepi, ', '.join(f'{a:.1f}-{b:.1f}' for a, b in sepi) or 'selalu ada gerak', 'tambah zoom atau b-roll di situ')

# 7. suara
s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
if r.i['suara'] and 'Summary' in s:
    s = s[s.rindex('Summary'):]; I, P = float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf)', s)[1]); cek('Keras suara', -15.5 <= I <= -12.8, f'{I} LUFS', 'target -14'); cek('Suara tidak pecah', P <= -.5, f'{P} dB', 'buat ulang')
    baca = lambda f, m: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(m), '-i', f, '-t', f'{r.T:.4f}', '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); a, b = baca(r.S, r.m0), baca(V, 0); m = min(len(a), len(b)); a, b = a[:m], b[:m]
    f = np.fft.irfft(np.fft.rfft(a, 2 * m) * np.conj(np.fft.rfft(b, 2 * m))); geser = int(np.argmax(f)); geser = geser - 2 * m if geser > m else geser; mirip = float(f.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    cek('Suara asli tidak diubah', mirip > .9 or bool(C.get('efek_suara')), f'{mirip * 100:.0f}% sama', 'cek potongan suara'); cek('Suara pas dengan gambar', abs(geser) / 8000 < .045, f'selisih {geser / 8:.0f} ms', 'buat ulang')
else: cek('Ada suara', False, 'tidak ada suara', 'minta video yang ada suaranya')
cek('Panjang gambar dan suara sama', abs(i['lama'] - i['lama_suara']) < .12, f"{i['lama']:.2f} dan {i['lama_suara']:.2f} detik", 'buat ulang'); r.tutup and cek('Ditutup hitam', d is not None and r.N - 1 in foto and foto[r.N - 1].mean() < 3 and foto[r.n0 - 3].mean() > 5, f'setelah detik {r.n0 / F:.2f}', 'buat ulang'); cek('Tidak ada gambar hitam di tengah', not gelap, f'{len(gelap)} gambar', f"di detik {', '.join(det(k) for k in gelap[:5])}")
cek('Isi tidak terpotong', abs(n - r.N) <= 1, f'{n / F:.2f} detik', 'panjang tidak sama dengan rencana')

lebar = max(len(b[1]) for b in baris)
for st, nama, ket, saran in baris: print(f'{st}  {nama:<{lebar}}  {ket}' + (f'   -> {saran}' if saran else ''))
kol = 8; ks = sorted(k for k in foto); L = np.zeros((-(-len(ks) // kol) * 480, kol * 270, 3), np.uint8)
for j, k in enumerate(ks): v = cv2.resize(foto[k], (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(v, det(k), (6, 24), 0, .7, (0, 0, 0), 5, cv2.LINE_AA); cv2.putText(v, det(k), (6, 24), 0, .7, (0, 230, 255), 2, cv2.LINE_AA); L[j // kol * 480:(j // kol + 1) * 480, j % kol * 270:(j % kol + 1) * 270] = v
q = os.path.splitext(V)[0] + '-qc.png'; cv2.imwrite(q, L); gagal = sum(b[0] == 'GAGAL' for b in baris)
print(f"\n{'SEMUA LULUS' if not gagal else f'{gagal} GAGAL. Jangan dikirim, perbaiki dulu'}. Tetap lihat sendiri: {q}"); sys.exit(1 if gagal else 0)
