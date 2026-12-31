"""Naskah video: rencana lengkap per detik, dicek dulu sebelum dibuat, lalu dibuat sampai lulus QC. Satu isian untuk semuanya.

  PYTHON naskah.py cek  ISIAN.json FOLDER              -> tabel naskah + daftar LULUS/GAGAL (di bawah 1 menit)
  PYTHON naskah.py jadi ISIAN.json FOLDER HASIL.mp4    -> cek, halus 60 gambar, kedip, dasar, kartu, gabung, QC (15-25 menit, jalankan di latar)
  PYTHON naskah.py lihat ISIAN.json FOLDER 1.2,3.4     -> contoh gambar di detik itu, sesudah "jadi" pernah jalan

Isian harus punya "kartu" (boleh kosong: []), artinya semua tulisan digambar gaya kartu. Yang berubah cuma tulisan: gambarnya tidak dihitung ulang.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
import numpy as np
import kartu, patah
from pembuka import pembuka

HF = os.path.expanduser('~/.cache/clippo/hf'); BIN = f'{HF}/node_modules/.bin/hyperframes'
TULISAN = ('kartu', 'besar', 'susun', 'pancing', 'hook', 'hook_inti', 'catatan')        # berubah di sini saja = gambar dasar tetap dipakai
RAWAN = set('negara indonesia malaysia singapura cina china amerika india jepang korea islam kristen hindu buddha agama suku ras presiden partai politik judi slot bunuh mati mampus goblok bego tolol miskin bodoh'.split())
baca = lambda f: json.load(open(f, encoding='utf-8'))


def cek(berkas, D):
    C = baca(berkas); H = []; catat = lambda nama, ok, ket, saran='': H.append(('LULUS' if ok else 'GAGAL', nama, ket, '' if ok else saran))
    if 'kartu' not in C: sys.exit('Isian belum punya "kartu". Isi [] kalau tidak ada kartu')
    salah = kartu.periksa_kartu(C, D); catat('Kartu dan hook benar', not salah, f"{len(C['kartu'])} kartu" if not salah else '; '.join(salah), 'betulkan isiannya')
    hk = C.get('hook', []); catat('Hook pendek', 0 < sum(len(x.split()) for x in hk) <= 8, f"{sum(len(x.split()) for x in hk)} kata", 'satu baris (dua hanya kalau tidak muat), paling banyak 8 kata')
    for x in pembuka(C, D): catat(*x)
    S = dict(C); S['broll'] = [{k: v for k, v in b.items() if k != 'lambat'} for b in C.get('broll', [])]
    for b, q in zip(S['broll'], C.get('broll', [])): b['ambil'] = b.get('ambil', 0); q['sampai'] - q['dari'] < 1.2 and catat(f"B-roll {q['dari']:g} cukup lama", False, f"{q['sampai'] - q['dari']:.2f} detik", 'minimal 1,2 detik')
    if any(h[0] == 'GAGAL' and (h[1].startswith('B-roll') or h[1].startswith('Kartu')) for h in H): return C, None, H
    f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8'); json.dump(S, f); f.close()
    from rakit import Rakit
    try: r = Rakit(f.name, D)
    except SystemExit as e: catat('Isian bisa dibuat', False, str(e), 'betulkan isiannya'); return C, None, H
    finally: os.unlink(f.name)
    F = float(r.fps); catat('Isian bisa dibuat', True, f'{r.T:.2f} detik')
    k, tiap = patah.kembar(patah.beda(os.path.join(D, C['sumber']), r.i, r.m0, 10)) if round(F) == 30 else (0, 0); k > .5 and catat('Gambar tidak kembar', False, f'tiap {tiap} gambar ada satu yang kembar', 'bersihkan dulu: patah.py VIDEO KELUAR.mov')
    'sampul' in C and not r.m0 <= C['sampul'] < r.m0 + r.T - .5 and catat('Detik sampul benar', False, f"{C['sampul']:g} di luar video", f'isi antara {r.m0:.2f} dan {r.m0 + r.T - .5:.2f}, dihitung dari video mentah')
    tutup = lambda k: any(b['bentuk'] != 'belah' and (b['a'] + .2) * F <= k <= (b['z'] - .5) * F for b in r.broll)
    sk = np.array([r.zoom[k] * (r.i['w'] / r.bidang(k)[2] if r.bentuk(k)[1] == 'utuh' else 1.8) for k in range(r.N)])
    l = [(k, sk[k] / sk[k - 1] - 1) for k in r.potong if 0 < k < r.n0 and r.bentuk(k)[1] == r.bentuk(k - 1)[1] and abs(np.log(sk[k] / sk[k - 1])) > .03 and not tutup(k)]
    def kamera_lain(k):      # sama dengan periksa.py: kamera berganti dan wajahnya memang beda ukuran di mentah
        if k not in r.baca['ganti']: return False
        s1, s2 = ([r.muka[q]['w'] for q in r.muka if a <= q < b] for a, b in ((k - 1.5 * F, k), (k, k + 1.5 * F))); return bool(s1 and s2) and abs(np.log(np.median(s1) / np.median(s2))) > .25
    l = [x for x in l if not kamera_lain(x[0])]
    catat('Ukuran orang tidak melompat', not l, ', '.join(f'{k / F:.2f} ({v * 100:+.0f}%)' for k, v in l) or 'rata', 'samakan lebar "area" di semua adegan')
    ks = sorted(r.muka); lama, m0, z0 = [], None, None
    for k in ks + [10 ** 9]:
        merem = k < 10 ** 9 and r.muka[k]['pejam'] > r.pejam and not any(a <= r.m0 + k / F <= b for a, b in C.get('mata_dicek', [])) and not any(b['bentuk'] != 'belah' and b['a'] <= k / F <= b['z'] for b in r.broll)
        if m0 is not None and (not merem or k - z0 > .35 * F):
            if (z0 - m0) / F > .38: lama.append((m0, z0))
            m0 = None
        if merem: m0 = k if m0 is None else m0; z0 = k
    catat('Mata terbuka', not lama, ', '.join(f'{a / F:.2f}-{b / F:.2f}' for a, b in lama) or 'hanya kedip biasa', 'tutup dengan b-roll atau jangan pakai bagian itu')
    lihat = 1 - sum(b['z'] - b['a'] for b in r.broll if b['bentuk'] != 'belah') / r.T; catat('Orangnya cukup terlihat', lihat >= C.get('orang_min', .8), f'{lihat:.0%}', f"minimal {C.get('orang_min', .8):.0%}, kurangi b-roll"); catat('Ada b-roll', bool(r.broll) or 'broll' in C.get('catatan', ''), f'{len(r.broll)} potong', 'b-roll wajib, berupa video. Kalau pemilik atau brief tidak mau, tulis alasannya di "catatan" dengan kata broll')
    s = kartu.baris(C, D, r.T); p = [f"{' '.join(w[2] for w in q['kata'])} ({q['z'] - q['a']:.2f})" for q in s if q['z'] - q['a'] < .3]; catat('Subtitle sempat dibaca', not p, f'{len(s)} baris', '; '.join(p) + '. Buang tanda baca supaya menyatu dengan baris sebelah')
    m = C.get('mulai', 0); hilang = []
    for b in C.get('besar', []): ada = {kartu.polos(x) for x in b['teks'].split()}; hilang += [w[2] for w in kartu.kata_isian(C, D) if b['dari'] - m - .06 <= w[0] < b['sampai'] - m - .06 and kartu.polos(w[2]) not in ada]
    catat('Tidak ada kata yang hilang', not hilang, 'lengkap' if not hilang else ', '.join(hilang), 'kata itu tertutup kata besar. Masukkan ke "teks" atau persempit waktunya')
    muka = []
    for a, z, y0, nama in [(q['dari'] - m, q['sampai'] - m, 1066, 'kartu') for q in C['kartu']] + [(b['dari'] - m, b['sampai'] - m, 1060, 'kata besar') for b in C.get('besar', [])] + [(q['a'], q['z'], kartu.Y - 45, 'subtitle') for q in s]:
        for k in range(round(a * F), min(r.n0, round(z * F)), 3):
            f = r.muka.get(min(r.muka, key=lambda v: abs(v - k))) if r.muka else None
            if not f or tutup(k): continue
            if r.bentuk(k)[1] == 'utuh': x, y, w, h, oh, t = r.bidang(k); zz = r.zoom[k]; v = t + ((f['mulut'] * r.i['h'] - y) / h - .5) * oh * zz
            else: v = (r.muka_jadi(k) or [0] * 4)[3]
            if v > y0: muka.append(f'{nama} {k / F:.1f}'); break
    catat('Tulisan tidak menutup mulut', not muka, ', '.join(muka) or 'bersih', 'naikkan "y" adegan atau hapus kartunya')
    kata = {kartu.polos(w[2]) for w in kartu.kata_isian(C, D)} | {kartu.polos(x) for x in ' '.join(hk).split()}; H.append(('LIHAT' if kata & RAWAN else 'LULUS', 'Tidak menyinggung', ', '.join(sorted(kata & RAWAN)) or 'aman', 'baca kalimatnya: jangan membandingkan atau merendahkan siapa pun' if kata & RAWAN else ''))
    return C, r, H


def tabel(C, r, D):        # naskah yang enak dibaca: satu baris per kalimat
    m = C.get('mulai', 0); s = kartu.baris(C, D, r.T); L = ['| Detik | Yang diucapkan | Yang terlihat | Tulisan |', '|---|---|---|---|']; besar = kartu.besar(C, D); baris = [(q['a'], q['z'], ' '.join(w[2] for w in q['kata'])) for q in s] + [(b['a'], b['z'], ' '.join(t for _, t in b['isi'])) for b in besar]
    for a, z, teks in sorted(baris):
        kena = lambda x, y: x < z - .05 and y > a + .05
        lihat = ['b-roll ' + b.get('isi', b['file'].split('/')[-1]) for b in C.get('broll', []) if kena(b['dari'] - m, b['sampai'] - m)] or ['orangnya']
        tulis = (['hook'] if a < kartu.HOOK and C.get('hook') else []) + [f"kartu {q['jenis']}: {', '.join(i['nama'] for i in q['isi'])}" for q in C['kartu'] if kena(q['dari'] - m, q['sampai'] - m)] + (['KATA BESAR'] if any(abs(b['a'] - a) < .001 and teks == ' '.join(t for _, t in b['isi']) for b in besar) else ['subtitle'])
        L.append(f"| {a:.1f}-{z:.1f} | {teks} | {', '.join(lihat)} | {', '.join(tulis)} |")
    return f"Hook: {' / '.join(C.get('hook', []))}\n\n" + '\n'.join(L) + '\n'


def lapor(H):
    n = max(len(h[1]) for h in H)
    for st, nama, ket, saran in H: print(f'{st}  {nama:<{n}}  {ket}' + (f'   -> {saran}' if saran else ''))
    return not any(h[0] == 'GAGAL' for h in H)


def jalan(nama, *a, log=None, **k):
    t = time.time(); p = subprocess.run([str(x) for x in a], capture_output=True, text=True, env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'HYPERFRAMES_NO_TELEMETRY': '1'}, **k); teks = p.stdout + p.stderr
    if log: open(log, 'a', encoding='utf-8').write(f'\n== {nama} ==\n{teks}')
    if p.returncode: sys.exit(f'{nama} GAGAL:\n{teks[-1500:]}')
    print(f'{nama}: beres, {time.time() - t:.0f} detik', flush=True); return p.stdout


def proyek(berkas, D):
    n = os.path.splitext(os.path.basename(berkas))[0]; K = os.path.join(D, f'{n}-kerja'); os.makedirs(f'{K}/hf/assets/fonts', exist_ok=True)
    for a, b in ((os.path.expanduser('~/.cache/clippo/PlusJakarta.ttf'), 'fonts/PlusJakarta.ttf'), (f'{HF}/node_modules/gsap/dist/gsap.min.js', 'gsap.min.js')):
        if not os.path.exists(a): sys.exit('Alat kartu belum terpasang. Jalankan pasang.sh dulu')
        shutil.copy(a, f'{K}/hf/assets/{b}')
    json.dump({'name': 'proyek', 'private': True, 'type': 'module'}, open(f'{K}/hf/package.json', 'w')); json.dump({'id': 'proyek', 'name': 'proyek'}, open(f'{K}/hf/meta.json', 'w')); json.dump({'paths': {'blocks': 'compositions', 'components': 'compositions/components', 'assets': 'assets'}, 'media': {'autoProxy': True}}, open(f'{K}/hf/hyperframes.json', 'w'))
    return K


def sidik(C, D):        # tanda pengenal gambar dasar: semua isian selain tulisan, isi kata.json, dan tanggal video mentah
    X = {k: v for k, v in C.items() if k not in TULISAN}; X['ada_hook'] = 'hook' in C; k = C.get('kata'); X['kata'] = open(os.path.join(D, k), encoding='utf-8').read() if isinstance(k, str) else k
    st = os.stat(os.path.join(D, C['sumber'])); alat = [open(f'{A}/{x}.py').read() for x in ('rakit', 'mulus', 'kedip')]; return hashlib.sha1(json.dumps([X, st.st_size, int(st.st_mtime), alat], sort_keys=True).encode()).hexdigest()


def jadi(berkas, D, hasil):
    P = sys.executable; C, r, H = cek(berkas, D)
    if not lapor(H): sys.exit('Naskah belum lulus. Belum ada yang dibuat')
    pas = [k for k, f in r.muka.items() if .5 * float(r.fps) <= k < 1.7 * float(r.fps) and f['pejam'] <= r.pejam - .06 and not any(b['a'] <= k / float(r.fps) <= b['z'] for b in r.broll)]; sampul = C['sampul'] - r.m0 if 'sampul' in C else min(pas, key=lambda k: r.muka[k]['pejam']) / float(r.fps) if pas else 1.2
    K = proyek(berkas, D); I = f'{K}/{os.path.basename(berkas)}'; log = f'{K}/log.txt'; open(log, 'w').close(); tanda = sidik(C, D); lama = open(f'{K}/tanda').read() if os.path.exists(f'{K}/tanda') else ''; r = None
    if tanda != lama or not os.path.exists(f'{K}/dasar.mp4'):
        jalan('Halus 60 gambar', P, f'{A}/mulus.py', berkas, D, I, log=log); jalan('Kedip', P, f'{A}/kedip.py', I, D, log=log); jalan('Gambar dasar', P, f'{A}/rakit.py', I, 'jadi', D, f'{K}/dasar.mp4', log=log)
        jalan('Bahan kartu', 'ffmpeg', '-v', 'error', '-y', '-i', f'{K}/dasar.mp4', '-c:v', 'libx264', '-preset', 'veryfast', '-g', '30', '-crf', '12', '-an', f'{K}/hf/assets/dasar.mp4', '-vn', f'{K}/hf/assets/suara.wav', log=log); open(f'{K}/tanda', 'w').write(tanda)
    else: J = baca(I); [J.pop(k, None) for k in TULISAN]; J.update({k: C[k] for k in TULISAN if k in C}); json.dump(J, open(I, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('Gambar dasar masih cocok, yang dibuat ulang cuma tulisannya')
    n = int(jalan('Hitung gambar', 'ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f'{K}/dasar.mp4').strip().strip(',')); jalan('Tulis kartu', P, f'{A}/kartu.py', I, D, f'{K}/hf', n / 60, log=log)
    jalan('Gambar kartu', BIN, 'render', '-f', '60', '--crf', '14', '--video-frame-format', 'png', '--sdr', '-o', f'{K}/kartu.mp4', cwd=f'{K}/hf', log=log); os.makedirs(os.path.dirname(os.path.abspath(hasil)), exist_ok=True)
    jalan('Gabung suara', 'ffmpeg', '-v', 'error', '-y', '-i', f'{K}/kartu.mp4', '-i', f'{K}/dasar.mp4', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', hasil, log=log)
    jalan('Sampul', 'ffmpeg', '-v', 'error', '-y', '-ss', f'{sampul:.3f}', '-i', hasil, '-frames:v', '1', '-q:v', '2', os.path.splitext(hasil)[0] + '-sampul.jpg', log=log)
    p = subprocess.run([P, f'{A}/periksa.py', I, D, hasil], capture_output=True, text=True); print(p.stdout); sys.exit(p.returncode if p.stdout else p.stderr[-1500:])


def lihat(berkas, D, saat):
    K = proyek(berkas, D); I = f'{K}/{os.path.basename(berkas)}'; C = baca(berkas); J = baca(I); [J.pop(k, None) for k in TULISAN]; J.update({k: C[k] for k in TULISAN if k in C}); json.dump(J, open(I, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = int(jalan('Hitung gambar', 'ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f'{K}/dasar.mp4').strip().strip(',')); jalan('Tulis kartu', sys.executable, f'{A}/kartu.py', I, D, f'{K}/hf', n / 60); print(jalan('Foto', BIN, 'snapshot', '--at', saat, cwd=f'{K}/hf')[-700:])


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ('cek', 'jadi', 'lihat') or (a[0] != 'cek' and len(a) < 4): sys.exit(__doc__)
    if a[0] == 'cek':
        C, r, H = cek(a[1], a[2])
        if r: t = tabel(C, r, a[2]); open(os.path.splitext(a[1])[0] + '-naskah.md', 'w', encoding='utf-8').write(t); print(t)
        ok = lapor(H); print('NASKAH LULUS' if ok else 'BELUM LULUS'); sys.exit(0 if ok else 1)
    (jadi if a[0] == 'jadi' else lihat)(os.path.abspath(a[1]), os.path.abspath(a[2]), os.path.abspath(a[3]) if a[0] == 'jadi' else a[3])
