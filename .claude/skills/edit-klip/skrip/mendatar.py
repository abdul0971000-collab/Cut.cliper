"""Perakit klip TikTok mendatar (1200x720, 30 fps, -14 LUFS).

  python3 mendatar.py ISIAN.json uji  FOLDER_VIDEO            -> lembar gambar untuk dicek
  python3 mendatar.py ISIAN.json jadi FOLDER_VIDEO HASIL.mp4  -> video jadi

Butuh ffmpeg dan Pillow. Semua waktu memakai detik video mentah. Arti isian ada di tiktok.md.
"""
import json, os, subprocess, sys, tempfile, wave
from array import array
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if len(sys.argv) < 4 or sys.argv[2] not in ('uji', 'jadi') or (sys.argv[2] == 'jadi' and len(sys.argv) < 5):
    sys.exit(__doc__)
C = json.load(open(sys.argv[1], encoding='utf-8')); mode = sys.argv[2]
S = os.path.join(sys.argv[3], C['sumber'])
K = os.path.join(tempfile.gettempdir(), f'klip-{mode}-' + os.path.splitext(os.path.basename(sys.argv[1]))[0])
os.makedirs(K, exist_ok=True)
ANTON = os.path.expanduser('~/.cache/klip-alat/Anton.ttf')
TEBAL = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
if not os.path.exists(ANTON):
    os.makedirs(os.path.dirname(ANTON), exist_ok=True)
    subprocess.run(['curl', '-fsSL', '-o', ANTON, 'https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf'], check=True)
HOOK, EKOR, R = 2.0, .6, 48000      # hook hilang tepat 2 detik; hening di akhir 0,6 detik


def ff(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


# --- adegan: detik video mentah -> detik video jadi ---
i = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', S],
                              capture_output=True, text=True, check=True).stdout)['streams'][0]
W0, H0 = i['width'], i['height']
FPS = int(i['r_frame_rate'].split('/')[0]) / int(i['r_frame_rate'].split('/')[1])
seg = [(round(a * FPS) / FPS, round(b * FPS) / FPS, r) for a, b, r in C['adegan']]
O, t = [], 0
for a, b, (x, y, w, h) in seg:
    if b <= a: sys.exit(f'Adegan {a:.2f}-{b:.2f} terbalik')
    if x < 0 or y < 0 or x + w > W0 or y + h > H0: sys.exit(f'Potongan {[x, y, w, h]} keluar dari gambar {W0}x{H0}')
    if abs(w / h - 5 / 3) > .02: sys.exit(f'Potongan {[x, y, w, h]} harus berbanding 5:3, kalau tidak wajahnya gepeng')
    O.append(t); t += b - a
T = round(t + EKOR, 3)


def peta(x):
    for (a, b, _), o in zip(seg, O):
        if a - 1e-6 <= x <= b + 1e-6: return o + x - a
    sys.exit(f'Detik {x} ada di bagian yang dibuang')


# --- teks ---
def kosong(w=1200, h=720):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def muat(teks, uk, maks):
    while ImageFont.truetype(ANTON, uk).getlength(teks) > maks: uk -= 2
    return ImageFont.truetype(ANTON, uk)


def bayang(im, x, y, teks, f, warna, jangkar, tebal, garis, nyala=None):
    if nyala:
        g = kosong(*im.size)
        ImageDraw.Draw(g).text((x, y), teks, font=f, fill=nyala + (255,), anchor=jangkar, stroke_width=6, stroke_fill=nyala + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    g = kosong(*im.size)
    ImageDraw.Draw(g).text((x, y + 3), teks, font=f, fill=(0, 0, 0, 190), anchor=jangkar, stroke_width=tebal + 2, stroke_fill=(0, 0, 0, 190))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text((x, y), teks, font=f, fill=warna, anchor=jangkar, stroke_width=tebal, stroke_fill=garis)


lapis = []      # gambar di atas video jadi: (berkas, mulai, selesai)


def lapisan(im, a, b):
    lapis.append((f'{K}/l{len(lapis)}.png', a, b)); im.save(lapis[-1][0])


im = kosong(); s1, s2 = C['hook']; f1, f2 = muat(s1, 60, 900), muat(s2, 72, 900); y = C.get('hook_y', 418)
L = max(f1.getlength(s1), f2.getlength(s2)) / 2 + 34
g = kosong(); ImageDraw.Draw(g).rounded_rectangle((600 - L, y - 72, 600 + L, y + 84), 16, fill=(0, 0, 0, 150))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
d.rounded_rectangle((600 - L, y - 78, 600 + L, y + 78), 16, fill='white')
d.text((600, y - 40), s1, font=f1, fill=(15, 15, 15), anchor='mm')
d.text((600, y + 32), s2, font=f2, fill=(225, 20, 45), anchor='mm')
lapisan(im, 0, HOOK)

lalu = 0
for a, b, s1, s2 in C.get('subtitle', []):      # hanya untuk video yang belum punya subtitle
    a, b = peta(a), peta(b)
    if b <= a or a < lalu - .05: sys.exit(f'Subtitle bertabrakan atau terbalik: {s1} {s2}')
    lalu = b; im = kosong()
    if s1: bayang(im, 600, 578 if s2 else 630, s1, muat(s1, 58, 1040), (255, 255, 255), 'mm', 3, (0, 0, 0))
    if s2: bayang(im, 600, 652, s2, muat(s2, 74, 1040), (255, 38, 38), 'mm', 3, (0, 0, 0), (255, 38, 38))
    lapisan(im, a, b)

# --- gambar ---
masuk, n, f, src = [], 1, '', '0:v'


def tambah(berkas):
    global n
    masuk.extend(['-loop', '1', '-framerate', '30', '-t', str(seg[-1][1] + 5), '-i', berkas]); n += 1
    return n - 1


def saat(r):        # sedikit dimajukan supaya pas di batas gambar
    return f"enable='gte(t,{r['dari'] - .01:.3f})*lt(t,{r['sampai'] - .01:.3f})'"


# perbaikan teks rusak di video mentah: tutup dengan gambar bersih, lalu tulis ulang utuh
for u, r in enumerate(C.get('tambal', [])):
    x, y, w, h = r['area']
    ff('-ss', str(r['ambil']), '-i', S, '-vf', f'crop={w}:{h}:{x}:{y}', '-frames:v', '1', f'{K}/t{u}.png')
    f += f"[{src}][{tambah(f'{K}/t{u}.png')}:v]overlay={x}:{y}:{saat(r)}[a{u}];"; src = f'a{u}'
for u, r in enumerate(C.get('tulis', [])):
    im = kosong(W0, H0); ft = ImageFont.truetype(TEBAL, r['ukuran']); x = r['x']; huruf = []
    for c in r['teks']: huruf.append((x, c)); x += ft.getlength(c) - r['ukuran'] * .057
    for x, c in huruf: bayang(im, x, r['y'], c, ft, (255, 255, 255, 0), 'ls', 1, (255, 255, 255, 0))
    for x, c in huruf: ImageDraw.Draw(im).text((x, r['y']), c, font=ft, fill='white', anchor='ls', stroke_width=1, stroke_fill='white')
    im.save(f'{K}/w{u}.png')
    f += (f"[{tambah(f'{K}/w{u}.png')}:v]fade=t=in:st={r['dari']}:d=0.3:alpha=1[k{u}];"
          f"[{src}][k{u}]overlay=0:0:{saat(r)}[b{u}];"); src = f'b{u}'

m = len(seg); f += f'[{src}]split={m}' + ''.join(f'[i{j}]' for j in range(m)) + ';'
for j, (a, b, (x, y, w, h)) in enumerate(seg):
    f += f'[i{j}]trim={a - .004:.4f}:{b - .004:.4f},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1200:720:flags=lanczos,setsar=1[s{j}];'
f += ''.join(f'[s{j}]' for j in range(m)) + (f"concat=n={m}:v=1,fps=30,eq=gamma={C.get('terang', 1.0)}:saturation=1.04,"
                                             f'unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration={EKOR + .1}[g0]')
for u, (berkas, a, b) in enumerate(lapis):
    f += f";[g{u}][{tambah(berkas)}:v]overlay=0:0:enable='gte(t,{a - .001:.3f})*lt(t,{b - .001:.3f})'[g{u + 1}]"
f += f';[g{len(lapis)}]format=yuv420p'

if mode == 'uji':
    lihat = {.5, 1.9, 2.05, T - .3} | {x for o in O[1:] for x in (o - .05, o + .05)} | {(a + b) / 2 for _, a, b in lapis[1:]}
    lihat = sorted(lihat | {o + (b - a) / 2 for (a, b, _), o in zip(seg, O)}); hal = -(-len(lihat) // 5)
    ff('-i', S, *masuk, '-filter_complex', f + ",select='" + '+'.join(f'eq(n\\,{int(x * 30)})' for x in lihat) + f"',scale=480:-2,tile=5x{hal}[v]",
       '-map', '[v]', '-frames:v', '1', '-fps_mode', 'passthrough', f'{K}/uji.png')
    print(f'Panjang {T} detik. Lihat: {K}/uji.png'); sys.exit()

# --- suara asli, ujungnya diisi suara ruangan supaya tidak putus mendadak ---
ff('-i', S, '-vn', '-ac', '2', '-ar', str(R), '-c:a', 'pcm_s16le', f'{K}/s.wav')
with wave.open(f'{K}/s.wav') as w: A = array('h', w.readframes(w.getnframes()))


def ambil(a, b):
    return A[2 * round(a * R):2 * round(b * R)]


def halus(z, detik, depan):
    k = min(round(detik * R), len(z) // 2)
    for u in range(k):
        for c in (0, 1):
            j = 2 * u + c if depan else len(z) - 2 * (u + 1) + c
            z[j] = int(z[j] * u / k)
    return z


henti = C.get('akhir', seg[-1][1]); out = array('h')
for j, (a, b, _) in enumerate(seg):
    z = ambil(a, b if j < m - 1 else henti)
    if not (j and abs(seg[j - 1][1] - a) < .001): z = halus(z, .012, True)
    if not (j < m - 1 and abs(seg[j + 1][0] - b) < .001): z = halus(z, .03 if j == m - 1 else .012, False)
    out.extend(z)
sisa = 2 * round(T * R) - len(out); r = ambil(*C['ruang']) if 'ruang' in C else array('h', [0] * (2 * R))
balik = array('h', (r[2 * u + c] for u in range(len(r) // 2 - 1, -1, -1) for c in (0, 1))); isi = array('h')
while len(isi) < sisa: isi.extend(r); isi.extend(balik)
out.extend(halus(halus(isi[:sisa], .03, True), .2, False))
with wave.open(f'{K}/m.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes(out.tobytes())
N = 'loudnorm=I=-14:TP=-1.5:LRA=11'
x = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{K}/m.wav', '-af', N + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
j = json.loads(x[x.rindex('{'):x.rindex('}') + 1])
ff('-i', f'{K}/m.wav', '-af', f"{N}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
   f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={R}", f'{K}/suara.wav')
ff('-i', S, *masuk, '-i', f'{K}/suara.wav', '-filter_complex', f + '[v]', '-map', '[v]', '-map', f'{n}:a', '-t', str(T), '-r', '30',
   '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sys.argv[4])
print(f'Jadi: {sys.argv[4]} ({T} detik)')
