"""Perakit klip dengan efek: zoom bergerak, warna, kata besar, kilat, poster, sisipan, kutipan, efek suara.

  PYTHON efek.py ISIAN.json uji  FOLDER            -> lembar gambar untuk dicek
  PYTHON efek.py ISIAN.json jadi FOLDER HASIL.mp4  -> video jadi

Butuh ffmpeg, numpy, Pillow. Semua waktu memakai detik video mentah. Arti isian ada di efek.md.
"""
import glob, json, os, random, shutil, subprocess, sys, tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

if len(sys.argv) < 4 or sys.argv[2] not in ('uji', 'jadi') or (sys.argv[2] == 'jadi' and len(sys.argv) < 5): sys.exit(__doc__)
C = json.load(open(sys.argv[1], encoding='utf-8')); mode, D = sys.argv[2:4]; S = os.path.join(D, C['sumber'])
W, H = map(int, C['ukuran'].split('x')); TEGAK = H > W
if (W, H) not in ((1080, 1920), (1200, 720)): sys.exit('ukuran harus 1080x1920 atau 1200x720')
K = os.path.join(tempfile.gettempdir(), 'efek-' + os.path.splitext(os.path.basename(sys.argv[1]))[0]); os.makedirs(K, exist_ok=True)
ANTON = os.path.expanduser('~/.cache/klip-alat/Anton.ttf'); LIB = '/usr/share/fonts/truetype/liberation/Liberation'
if not os.path.exists(ANTON):
    os.makedirs(os.path.dirname(ANTON), exist_ok=True)
    subprocess.run(['curl', '-fsSL', '-o', ANTON, 'https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf'], check=True)
HOOK, EKOR, R, FPS = 2.0, .6, 48000, 30
BESAR, KECIL, KUTIP = (170, 48, 66) if TEGAK else (112, 44, 50)     # ukuran huruf; yang kecil jangan diturunkan, susah dibaca di HP
MERAH, HITAM, PUTIH, KUNING = (255, 38, 38), (12, 12, 12), (255, 255, 255), (255, 214, 64)
font = lambda f, u: ImageFont.truetype(f, u)
lembut = lambda p: 1 - (1 - min(1, max(0, p))) ** 3      # cepat di awal, pelan di akhir

# --- adegan ---
i = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', S], capture_output=True, text=True, check=True).stdout)['streams'][0]
W0, H0 = i['width'], i['height']; q = i['r_frame_rate'].split('/'); F0 = int(q[0]) / int(q[1])
seg, t = [], 0
for a, b, area, *g in C['adegan']:
    a, b = round(a * F0) / F0, round(b * F0) / F0; g = g[0] if g else 'diam'; dua = isinstance(area[0], list)      # dua area = dua kotak, atas dan bawah
    if b <= a: sys.exit(f'Adegan {a:.2f}-{b:.2f} terbalik')
    if dua and not TEGAK: sys.exit('Dua kotak hanya untuk ukuran tegak')
    for x, y, w, h in area if dua else [area]:
        if x < 0 or y < 0 or x + w > W0 or y + h > H0: sys.exit(f'Area {[x, y, w, h]} keluar dari gambar {W0}x{H0}')
        if abs(w / h - W / (H / 2 if dua else H)) > .02: sys.exit(f"Area {[x, y, w, h]} harus berbanding {'9:8' if dua else f'{W}:{H}'}, kalau tidak wajahnya gepeng")
    if isinstance(g, str): g = {'gerak': g}
    if g['gerak'] not in ('diam', 'mundur', 'maju', 'hentak'): sys.exit(f"Gerak {g['gerak']} tidak dikenal")
    if dua and g['gerak'] != 'diam': sys.exit('Adegan dua kotak tidak bisa di-zoom')
    seg.append((a, b, area, g, t)); t += b - a
T = round(t + EKOR, 3); N = round(T * FPS)


def peta(x):
    for a, b, _, _, o in seg:
        if a - 1e-6 <= x <= b + 1e-6: return o + x - a
    sys.exit(f'Detik {x} ada di bagian yang dibuang')


def rentang(r):     # isian yang selesai di akhir adegan terakhir ikut tampil sampai video habis
    a, b = peta(r['dari']), peta(r['sampai']); b = T if b >= T - EKOR - .05 else b
    if b <= a: sys.exit(f"Waktu terbalik: {r['dari']}-{r['sampai']}")
    return a, b


adegan = lambda t: next((s for s in reversed(seg) if t >= s[4] - 1e-6), seg[0])
dua_kotak = lambda t: isinstance(adegan(t)[2][0], list)


def zoom(t):
    a, b, area, g, o = adegan(t); u = t - o; k = g['gerak']
    if isinstance(area[0], list): return [(x, y, x + w, y + h) for x, y, w, h in area]
    if k == 'mundur': z = 1 + (g.get('kuat', 1.35) - 1) * (1 - min(1, u / g.get('lama', 1.5))) ** 3
    elif k == 'maju': z = 1 + g.get('kuat', .02) * u
    elif k == 'hentak': z = 1 + (g.get('kuat', 1.2) - 1) * lembut((u - (g['saat'] - a)) / .3)
    else: z = 1
    x, y, w, h = area; px, py = g.get('pusat', [.5, .38]); w2, h2 = w / z, h / z; x2, y2 = x + (w - w2) * px, y + (h - h2) * py
    if 'jaga' in C:     # area subtitle bawaan video: selalu terlihat utuh
        q1, r1, q2, r2 = C['jaga']
        if q2 - q1 > w2 or r2 - r1 > h2 or q1 < x or q2 > x + w or r1 < y or r2 > y + h: sys.exit(f'Zoom {z:.2f}x di detik {t:.1f} memotong area jaga. Kecilkan "kuat"')
        x2, y2 = min(max(x2, q2 - w2), q1), min(max(y2, r2 - h2), r1)
    x2, y2 = min(max(0, x2), W0 - w2), min(max(0, y2), H0 - h2); return max(0, x2), max(0, y2), min(W0, x2 + w2), min(H0, y2 + h2)


# --- warna dan pinggir ---
kuat = {'hangat': 1.0, 'tipis': .5}.get(C.get('warna'), C.get('warna', 0)); TITIK = [0, 26, 52, 95, 135, 200, 255]
if not isinstance(kuat, (int, float)): sys.exit('warna harus "hangat", "tipis", atau angka 0-1')
terang = lambda v: 255 * (v / 255) ** (1 / C.get('terang', 1))
LUT = [int(round(terang(v) + kuat * (np.interp(terang(v), TITIK, ke) - terang(v)))) for ke in ([0, 22, 54, 106, 149, 212, 255], [0, 19, 45, 86, 124, 194, 253], [0, 16, 30, 67, 104, 178, 246]) for v in range(256)]
gelap = C.get('pinggir', 0); yy, xx = np.mgrid[0:H, 0:W]; dx, dy = np.abs(xx / W - .5) * 2, yy / H
m = (1 - .6 * np.clip((dx - .35) / .65, 0, 1) ** 1.6) * (1 - .6 * np.clip((.3 - dy) / .3, 0, 1) ** 1.5) * (1 - .88 * np.clip((dy - .62) / .38, 0, 1) ** 1.2)
PINGGIR = Image.fromarray((255 * (1 - gelap * (1 - m))).astype(np.uint8)).convert('RGB') if gelap else None


# --- huruf ---
def susun(teks, uk, maks):      # huruf rapat; mengecil sendiri kalau kepanjangan
    while True:
        f = font(ANTON, uk); x, out = 0, []
        for c in teks: out.append((x, c)); x += f.getlength(c) - uk * .012
        if x <= maks: return f, out, x
        uk -= 2


def nyala(im, mask, warna, sinar=False, bayang=True):       # tempel tulisan lewat mask, dengan bayangan supaya terbaca
    if bayang: im.paste((0, 0, 0), (0, 5), mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(215, v * 2)))
    if sinar: im.paste(warna, (0, 0), mask.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .55)))
    im.paste(warna, (0, 0), mask)


def besar(im, teks, yc, umur, masuk, warna, sinar=False, uk=BESAR, bayang=True):
    f, hrf, L = susun(teks, uk, W * .88); x0 = (W - L) / 2; tinggi = int(f.size * 1.9); atas = int(yc - tinggi / 2); mask = Image.new('L', (W, tinggi)); n = len(hrf)
    acak = list(range(n)); random.Random(teks).shuffle(acak); kel = {}
    for j, (x, c) in enumerate(hrf):
        if c == ' ': continue
        if masuk == 'acak': p = lembut((umur - .28 * acak[j] / max(1, n - 1)) / .16)
        elif masuk == 'robek': p = 1
        else: p = lembut((umur + .034 - .17 * teks[:j].count(' ')) / .4)
        kel.setdefault(round(p, 3), []).append((x, c))
    for p, isi in kel.items():
        if p <= 0: continue
        g = Image.new('L', mask.size); d = ImageDraw.Draw(g); turun = 0 if masuk in ('acak', 'robek') else (1 - p) * f.size * .12
        for x, c in isi: d.text((x0 + x, tinggi / 2 + turun), c, font=f, fill=255, anchor='lm')
        if p < 1: g = g.filter(ImageFilter.GaussianBlur((1 - p) * f.size * .09)).point(lambda v, p=p: int(v * p))
        mask = ImageChops.lighter(mask, g)
    if masuk == 'robek' and umur < .13:
        r = random.Random(int(umur * FPS)); g = Image.new('L', mask.size); s = max(6, f.size // 9)
        for y in range(0, tinggi, s): g.paste(mask.crop((0, y, W, y + s)), (r.randint(-60, 60), y))
        mask = g.point(lambda v: int(v * .75))
    if masuk == 'kedip' and round(umur * FPS) in (14, 16, 18): return f.size
    kotak = im.crop((0, atas, W, atas + tinggi)); nyala(kotak, mask, warna, sinar, bayang); im.paste(kotak, (0, atas)); return f.size


def kecil(im, kata, y, t, warna, bayang=True):      # satu baris; tiap kata muncul saat diucapkan, urutannya selalu benar
    f = font(LIB + 'Sans-Bold.ttf', KECIL); sp = f.getlength('  '); L = sum(f.getlength(s) for _, s in kata) + sp * (len(kata) - 1)
    if L > W * .9: sys.exit('Baris kecil terlalu panjang: ' + ' '.join(s for _, s in kata))
    x = (W - L) / 2; mask = Image.new('L', (W, KECIL * 2)); d = ImageDraw.Draw(mask)
    for saat, s in kata:
        p = min(1, max(0, (t - saat + .034) / .1)); d.text((x, KECIL), s, font=f, fill=int(255 * p), anchor='lm'); x += f.getlength(s) + sp
    kotak = im.crop((0, int(y) - KECIL, W, int(y) + KECIL)); nyala(kotak, mask, warna, False, bayang); im.paste(kotak, (0, int(y) - KECIL))


KATA, lalu = [], 0
for r in C.get('kata', []):
    a, b = rentang(r)
    if a < lalu - .02: sys.exit(f"Kata bertabrakan: {r['besar']}")
    if r.get('masuk', 'naik') not in ('naik', 'acak', 'robek', 'kedip'): sys.exit(f"Cara masuk {r['masuk']} tidak dikenal")
    lalu = b; KATA.append((a, b, r, *([(peta(x), s) for x, s in r.get(k, [])] for k in ('atas', 'bawah'))))


def tulis_kata(im, t):
    for a, b, r, atas, bawah in KATA:
        if a <= t + 1e-6 < b:
            host = r.get('siapa') == 'host'; warna = KUNING if host else PUTIH; merah = r.get('merah', False) and not host
            y = H * r.get('y', .8 if not TEGAK else .5 if dua_kotak(a) else .68); u = besar(im, r['besar'], y, t - a, r.get('masuk', 'naik'), MERAH if merah else warna, merah)
            if atas: kecil(im, atas, y - u * .62 - KECIL * .55, t, warna)
            if bawah: kecil(im, bawah, y + u * .62 + KECIL * .55, t, warna)


# --- poster putih, gambar sisipan, kutipan, hook ---
r2 = np.hypot((xx - W / 2) / W, (yy - H / 2) / H); KERTAS = Image.fromarray((250 - 95 * np.clip((r2 - .28) / .42, 0, 1) ** 1.3).astype(np.uint8)).convert('RGB')
muat = lambda n: Image.open(os.path.join(D, n))
POSTER = [(*rentang(r), r, muat(r['gambar']).convert('LA').convert('RGBA') if 'gambar' in r else None) for r in C.get('poster', [])]


def bahan(u, r, a, b):      # b-roll: gambar diam, atau potongan video tanpa suaranya
    if 'gambar' in r: im = muat(r['gambar']).convert('RGB'); return lambda t: im
    n = round((b - a) * FPS) + 1; x, y, w, h = r.get('area', (0, 0, 0, 0)); potong = f',crop={w}:{h}:{x}:{y}' if w else ''
    for lama in glob.glob(f'{K}/s{u}-*.jpg'): os.remove(lama)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(r.get('ambil', 0)), '-i', os.path.join(D, r.get('video', C['sumber'])), '-an', '-vf', f'fps={FPS}{potong}', '-frames:v', str(n), '-q:v', '2', f'{K}/s{u}-%04d.jpg'], check=True)
    ada = len(glob.glob(f'{K}/s{u}-*.jpg'))
    if ada < n - 2: sys.exit(f"Video sisipan di detik {r['dari']} terlalu pendek: butuh {n / FPS:.1f} detik, ada {ada / FPS:.1f}")
    warnai = LUT if r.get('warnai', 'video' not in r) else None     # potongan dari video yang sama ikut diwarnai
    def ambil_gambar(t):
        im = Image.open(f'{K}/s{u}-{min(ada, max(0, round((t - a) * FPS)) + 1):04d}.jpg').convert('RGB'); return im.point(warnai) if warnai else im
    return ambil_gambar


SISIP = [(*w, r, bahan(u, r, *w)) for u, r in enumerate(C.get('sisip', [])) for w in [rentang(r)]]
KILAT = [round(peta(x) * FPS) for x in C.get('kilat', [])]


def poster(t, a, r, foto):
    im = KERTAS.copy(); u = t - a; cx, cy = W // 2, int(H * .53); j = int(min(W, H) * (.33 if TEGAK else .23) * (.12 + .88 * lembut(u / .7))); p = lembut(u / .9); G = int(min(W, H) * (.44 if TEGAK else .3))
    m = Image.new('L', (4 * G + 16,) * 2); d = ImageDraw.Draw(m); c = 2 * G + 8; d.ellipse((c - 2 * j, c - 2 * j, c + 2 * j, c + 2 * j), fill=235)
    d.arc((c - 2 * G, c - 2 * G, c + 2 * G, c + 2 * G), -90, -90 + 360 * p, fill=255, width=7); m = m.resize((2 * G + 8,) * 2, Image.LANCZOS)
    im.paste((225, 20, 45), (cx - G - 4, cy - G - 4), m)
    if foto:
        s = min(H * .62 / foto.height, W * .9 / foto.width); z = foto.resize((int(foto.width * s), int(foto.height * s)), Image.LANCZOS); im.paste(z, (cx - z.width // 2, H - z.height), z)
    if 'angka' in r: besar(im, r['angka'], cy, u - .15, 'naik', PUTIH, uk=int(BESAR * 1.15), bayang=False)
    y = H * (.19 if TEGAK else .13); s = besar(im, r['judul'], y, u, 'naik', HITAM, uk=BESAR if TEGAK else 92, bayang=False)
    if 'kecil' in r: kecil(im, [(a, r['kecil'])], y + s * .62 + KECIL * .55 if TEGAK else H * .95, t, HITAM, False)
    return im


def sisipan(t, a, r, g):
    z = 1 + r.get('kuat', .03) * max(0, t - a); s = max(W / g.width, H / g.height); w, h = min(g.width, W / s / z), min(g.height, H / s / z); x, y = (g.width - w) / 2, (g.height - h) / 2
    return g.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))


Q = None
if 'kutipan' in C:
    q = C['kutipan']; a, b = rentang(q); f = font(LIB + 'Serif-BoldItalic.ttf', KUTIP); baris = ['']
    for w in q['teks'].split():
        if f.getlength((baris[-1] + ' ' + w).strip()) > W * .84: baris.append('')
        baris[-1] = (baris[-1] + ' ' + w).strip()
    Q = (a, b, peta(q.get('selesai_ucap', q['sampai'])), f, baris)
    if any(k[0] < b and k[1] > a for k in KATA): sys.exit('Kutipan bertabrakan dengan kata besar')


def kutipan(im, t):
    a, b, s, f, baris = Q; p = min(1, (t - a) / .8); im = im.filter(ImageFilter.GaussianBlur(14 * p)) if p > 0 else im; im = Image.blend(im, Image.new('RGB', im.size), .5 * p)
    n = int(sum(map(len, baris)) * min(1, (t - a) / max(.1, s - a)) + .5); mask = Image.new('L', im.size); d = ImageDraw.Draw(mask); y = H / 2 - KUTIP * 1.25 * (len(baris) - 1) / 2
    for z in baris: d.text((W / 2 - f.getlength(z) / 2, y), z[:max(0, n)], font=f, fill=255, anchor='lm'); n -= len(z); y += KUTIP * 1.25
    nyala(im, mask, PUTIH); return im


def buat_hook():
    s1, s2 = C['hook']; im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); pas = lambda s, u, m: susun(s, u, m)[0]
    if TEGAK:       # sama dengan gaya Shorts yang sudah disetujui
        for s, u, y, w in ((s1, 112, 205, PUTIH), (s2, 140, 350, MERAH)): d.text((540, y + C.get('hook_y', 0)), s, font=pas(s, u, 900), fill=w, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
    else:           # sama dengan kotak putih TikTok yang sudah disetujui
        f1, f2, y = pas(s1, 60, 900), pas(s2, 72, 900), C.get('hook_y', 418); L = max(f1.getlength(s1), f2.getlength(s2)) / 2 + 34
        d.rounded_rectangle((600 - L, y - 78, 600 + L, y + 78), 16, fill='white'); d.text((600, y - 40), s1, font=f1, fill=(15, 15, 15), anchor='mm'); d.text((600, y + 32), s2, font=f2, fill=(225, 20, 45), anchor='mm')
    return im


def buat_pita(teks, uk, tebal, y1, y2, sisi, bulat, warna):       # sama dengan label dan ajakan di gaya Shorts yang sudah disetujui
    f = font(OSWALD, uk); f.set_variation_by_axes([tebal]); w = f.getlength(teks); y = C.get('hook_y', 0) if TEGAK else -96; im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if w + 2 * sisi > W * .94: sys.exit('Terlalu panjang: ' + teks)
    d.rounded_rectangle((W / 2 - w / 2 - sisi, y1 + y, W / 2 + w / 2 + sisi, y2 + y), bulat, fill=warna); d.text((W / 2, (y1 + y2) / 2 + y), teks, font=f, fill='white', anchor='mm'); return im


OSWALD = os.path.expanduser('~/.cache/klip-alat/Oswald.ttf')
if ('label' in C or 'ajakan' in C) and not os.path.exists(OSWALD): subprocess.run(['curl', '-fsSL', '-o', OSWALD, 'https://raw.githubusercontent.com/google/fonts/main/ofl/oswald/Oswald%5Bwght%5D.ttf'], check=True)
JUDUL = buat_hook() if 'hook' in C else None
LABEL = buat_pita(C['label'], 34, 600, 128, 184, 22, 14, (0, 0, 0, 150)) if 'label' in C else None
AJAKAN = buat_pita(C['ajakan'], 40, 700, 204, 274, 24, 16, (215, 25, 25, 240)) if 'ajakan' in C else None
CAHAYA = {-4: (.3, (150, 20, 10)), -3: (.55, (200, 45, 15)), -2: (.75, (255, 120, 10)), -1: (.85, (255, 160, 30)), 0: (1, (255, 252, 235)), 1: (.85, (255, 190, 60)), 2: (.7, (255, 130, 20)), 3: (.5, (215, 60, 15)), 4: (.28, (150, 25, 10))}


def gambar(k, b):
    t = k / FPS; im = None
    for a, z, r, foto in POSTER:
        if a <= t + 1e-6 < z: im = poster(t, a, r, foto); break
    else:
        for a, z, r, g in SISIP:
            if a <= t + 1e-6 < z: im = sisipan(t, a, r, g(t)); break
        else:
            mentah, z = Image.frombuffer('RGB', (W0, H0), b, 'raw', 'RGB', 0, 1), zoom(t)
            if dua_kotak(t):
                im = Image.new('RGB', (W, H), PUTIH)
                for j in (0, 1): im.paste(mentah.resize((W, H // 2), Image.LANCZOS, box=z[j]), (0, j * H // 2))
                im.paste(PUTIH, (0, H // 2 - 3, W, H // 2 + 3))
            else: im = mentah.resize((W, H), Image.LANCZOS, box=z)
            if kuat or 'terang' in C: im = im.point(LUT)
        if PINGGIR: im = ImageChops.multiply(im, PINGGIR)
        tulis_kata(im, t)
    if Q and Q[0] <= t + 1e-6 < Q[1]: im = kutipan(im, t)
    for c in KILAT:
        if k - c in CAHAYA: p, w = CAHAYA[k - c]; im = Image.blend(im, Image.new('RGB', im.size, w), p)
    if JUDUL and t < HOOK - 1e-6: im.paste(JUDUL, (0, 0), JUDUL)
    elif not TEGAK and any(a <= t + 1e-6 < z for a, z, *_ in POSTER): return im      # mendatar: label menutupi judul poster
    elif LABEL: im.paste(LABEL, (0, 0), LABEL)
    if AJAKAN and t >= max(HOOK, T - 3.5): im.paste(AJAKAN, (0, 0), AJAKAN)
    return im


for k in range(N): zoom(k / FPS)       # cek dulu semua zoom, supaya tidak gagal di tengah jalan
n = len(seg); f = f'[0:v]split={n}' + ''.join(f'[i{j}]' for j in range(n)) + ';' + ''.join(f'[i{j}]trim={a - .004:.4f}:{b - .004:.4f},setpts=PTS-STARTPTS[s{j}];' for j, (a, b, *_) in enumerate(seg))
f += ''.join(f'[s{j}]' for j in range(n)) + f'concat=n={n}:v=1,fps={FPS},tpad=stop_mode=clone:stop_duration={EKOR + 1}[v]'
baca = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', S, '-filter_complex', f, '-map', '[v]', '-frames:v', str(N), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
B = W0 * H0 * 3

if mode == 'uji':
    lihat = {0, 30, 59, 61, N - 5} | {round(s[4] * FPS) + d for s in seg[1:] for d in (-1, 1)} | {k + d for k in KILAT for d in (-3, 0, 3)}
    for a, b, *_ in KATA + POSTER + SISIP + ([Q] if Q else []): lihat |= {round(a * FPS) + 3, round((a + b) / 2 * FPS), round(b * FPS) - 2}
    lihat = sorted(x for x in lihat if 0 <= x < N); w = 270 if TEGAK else 480; h = w * H // W; kol = 10 if TEGAK else 6; L = Image.new('RGB', (kol * w, -(-len(lihat) // kol) * h))
    for k in range(N):
        b = baca.stdout.read(B)
        if k in lihat:
            z = gambar(k, b).resize((w, h)); ImageDraw.Draw(z).text((6, 4), f'{k / FPS:.2f}', font=font(LIB + 'Sans-Bold.ttf', 22), fill=(255, 230, 0), stroke_width=2, stroke_fill=(0, 0, 0)); u = lihat.index(k); L.paste(z, (u % kol * w, u // kol * h))
    L.save(f'{K}/uji.png'); print(f'Panjang {T} detik. Lihat: {K}/uji.png'); sys.exit()

# --- suara asli; efek suara hanya kalau diminta ---
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', S, '-vn', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
ambil = lambda a, b: A[round(a * R):round(b * R)].copy()


def halus(z, awal, akhir):
    a, b = min(len(z), round(awal * R)), min(len(z), round(akhir * R))
    if a: z[:a] *= np.linspace(0, 1, a)[:, None]
    if b: z[-b:] *= np.linspace(1, 0, b)[:, None]
    return z


bagian = []
for j, (a, b, *_) in enumerate(seg):
    akhir = j == n - 1; z = ambil(a, C.get('akhir', b) if akhir else b)
    bagian.append(halus(z, 0 if j and abs(seg[j - 1][1] - a) < .001 else .012, .03 if akhir else 0 if abs(seg[j + 1][0] - b) < .001 else .012))
suara = np.concatenate(bagian); r = ambil(*C['ruang']) if 'ruang' in C else np.zeros((R, 2), np.float32); r = np.concatenate([r, r[::-1]]); sisa = round(T * R) - len(suara)
suara = np.concatenate([suara, halus(np.tile(r, (sisa // len(r) + 1, 1))[:sisa], .03, .2)]) if sisa > 0 else suara[:round(T * R)]

if C.get('efek_suara'):
    rng = np.random.default_rng(7)
    def desir(lama, pita, bentuk):      # suara angin: beberapa pita nada dengan naik turun sendiri-sendiri
        m = round(lama * R); x = np.linspace(0, 1, m); fr = np.fft.rfftfreq(m, 1 / R); out = np.zeros(m)
        for (lo, hi), e in zip(pita, bentuk): s = np.fft.irfft(np.fft.rfft(rng.standard_normal(m)) * ((fr > lo) & (fr < hi)), m); out += s / s.std() * e(x)
        return out
    P = [(180, 600), (600, 1800), (1800, 5000)]; bukit = lambda c, l: lambda x: np.exp(-((x - c) / l) ** 2)
    def wus(): return desir(.8, P, [bukit(.2, .2), lambda x: .6 * bukit(.28, .16)(x), lambda x: .25 * bukit(.36, .14)(x)])
    def naik(): return desir(.9, P, [lambda x: .5 * x ** 2 * (x < .99), lambda x: .6 * x ** 3 * (x < .99), lambda x: .35 * x ** 4 * (x < .99)])
    def dentum(): x = np.arange(R) / R; return np.sin(2 * np.pi * np.cumsum(45 + 95 * np.exp(-x / .05)) / R) * np.exp(-x / .22) * 1.4
    def klik(): m = round(.03 * R); return desir(.03, [(1500, 6000)], [lambda x: np.exp(-x * 9)]) * rng.uniform(.6, 1)
    acara = [(s[4], wus, .5) for s in seg if s[3]['gerak'] == 'mundur'] + [(s[4] + s[3]['saat'] - s[0], wus, .45) for s in seg if s[3]['gerak'] == 'hentak']
    acara += [(k / FPS - .1, wus, .55) for k in KILAT] + [(a - .9, naik, .4) for a, *_ in POSTER if a > 1] + [(a, dentum, .7) for a, *_ in POSTER]
    if Q: acara += [(x, klik, .22) for x in np.arange(Q[0], Q[2], .11)]
    d = np.abs(suara).max(1); d = d[:len(d) // 960 * 960].reshape(-1, 960); d = np.sqrt((d ** 2).mean(1)); ucap = d[d > np.percentile(d, 40)].mean()     # patokan: keras suara orangnya
    for x, buat, v in acara:
        e = (buat() * ucap * v)[:, None]; p = round(x * R); e = e[max(0, -p):]; p = max(0, p); m = min(len(e), len(suara) - p)
        if m > 0: suara[p:p + m] += e[:m]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{K}/m.wav'], input=suara.astype(np.float32).tobytes(), check=True)
L = 'loudnorm=I=-14:TP=-1.5:LRA=11'
x = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{K}/m.wav', '-af', L + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr; j = json.loads(x[x.rindex('{'):x.rindex('}') + 1])
L += f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={R}"
tulis = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{K}/m.wav', '-map', '0:v', '-map', '1:a', '-af', L, '-t', str(T),
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{K}/hasil.mp4'], stdin=subprocess.PIPE)
with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
    antre = deque()
    for k in range(N):
        b = baca.stdout.read(B)
        if len(b) < B: sys.exit(f'Gambar habis di detik {k / FPS:.2f}')
        antre.append(ex.submit(lambda k, b: gambar(k, b).tobytes(), k, b))
        if len(antre) >= 12: tulis.stdin.write(antre.popleft().result())
    while antre: tulis.stdin.write(antre.popleft().result())
tulis.stdin.close()
if tulis.wait(): sys.exit('Gagal menulis video')
shutil.move(f'{K}/hasil.mp4', sys.argv[4])      # baru dipindah kalau benar-benar selesai, supaya tidak ada video setengah jadi
print(f'Jadi: {sys.argv[4]} ({T} detik)')
