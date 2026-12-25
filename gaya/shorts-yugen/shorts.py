"""Perakit YouTube Shorts gaya Yugen (1080x1920, 30 fps, -14 LUFS).

  python3 shorts.py ISIAN.json uji  FOLDER_VIDEO            -> lembar gambar untuk dicek
  python3 shorts.py ISIAN.json jadi FOLDER_VIDEO HASIL.mp4  -> video jadi

Butuh ffmpeg dan Pillow. Font diunduh sendiri saat pertama kali dipakai.
Semua waktu di isian memakai detik video mentah. Arti tiap isian ada di GAYA.md.
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if len(sys.argv) < 4 or sys.argv[2] not in ('uji', 'jadi') or (sys.argv[2] == 'jadi' and len(sys.argv) < 5):
    sys.exit(__doc__)
SINI = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(sys.argv[1], encoding='utf-8')); mode = sys.argv[2]
SUMBER = os.path.join(sys.argv[3], C['sumber'])
nama = os.path.splitext(os.path.basename(sys.argv[1]))[0]
KERJA = os.path.join(SINI, 'kerja', nama); os.makedirs(KERJA, exist_ok=True)

FA, FO = os.path.join(SINI, 'font/Anton.ttf'), os.path.join(SINI, 'font/Oswald.ttf')
for path, url in ((FA, 'ofl/anton/Anton-Regular.ttf'), (FO, 'ofl/oswald/Oswald%5Bwght%5D.ttf')):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        subprocess.run(['curl', '-fsSL', '-o', path, 'https://raw.githubusercontent.com/google/fonts/main/' + url], check=True)

PUTIH, MERAH, KUNING = (255, 255, 255), (255, 38, 38), (255, 214, 64)
HOOK = 2.0      # hook hilang tepat setelah 2 detik
AJAKAN = 3.5    # ajakan muncul 3,5 detik terakhir
ATAS = C.get('geser_atas', 0)         # turunkan teks atas (dipakai Instagram)
Y_SUB = C.get('tinggi_subtitle', 1300)  # letak subtitle di layar penuh

# --- waktu: detik video mentah -> detik video jadi ---
fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', SUMBER], capture_output=True, text=True, check=True).stdout.strip()
fps = int(fps.split('/')[0]) / int(fps.split('/')[1])
pas = lambda x: round(x * fps) / fps    # tepat di batas gambar, supaya tidak ada kedipan
seg = [(pas(a), pas(b), C['potong'][p]) for a, b, p in C['adegan']]
dua = lambda r: isinstance(r[0], (list, tuple))
O, t = [], 0
for a, b, _ in seg: O.append(t); t += b - a
T = round(t, 3)

def peta(x, akhir=False):
    for (a, b, _), o in zip(seg, O):
        if a - 1e-6 <= x <= b + 1e-6: return o + x - a
    if akhir: return max((b, o + b - a) for (a, b, _), o in zip(seg, O) if b < x)[1]
    return min((a, o) for (a, b, _), o in zip(seg, O) if a > x)[1]

def layar_dua(t):
    return any(o - 1e-6 <= t < o + b - a and dua(r) for (a, b, r), o in zip(seg, O))

CUE = [(round(peta(a), 3), round(peta(b, True), 3), p, x, y) for a, b, p, x, y in C['subtitle']]
for a, b, p, x, y in CUE:
    if b <= a: sys.exit(f'Subtitle di luar adegan: {x} {y}')
for u, v in zip(CUE, CUE[1:]):
    if v[0] < u[1] - .05: sys.exit(f'Subtitle bertabrakan: "{u[3]} {u[4]}" dan "{v[3]} {v[4]}"')

# --- teks ---
def tulis(im, x, yc, teks, uk, warna, nyala=None, maks=800):
    while ImageFont.truetype(FA, uk).getlength(teks) > maks: uk -= 2
    f = ImageFont.truetype(FA, uk)
    if nyala:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((x, yc), teks, font=f, fill=nyala + (255,), anchor='mm', stroke_width=10, stroke_fill=nyala + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    s = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((x, yc + 5), teks, font=f, fill=(0, 0, 0, 200), anchor='mm', stroke_width=9, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((x, yc), teks, font=f, fill=warna + (255,), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 255))

def pita(d, teks, uk, tebal, y1, y2, yt, sisi, bulat, warna):
    f = ImageFont.truetype(FO, uk); f.set_variation_by_axes([tebal]); w = f.getlength(teks)
    d.rounded_rectangle((540 - w / 2 - sisi, y1, 540 + w / 2 + sisi, y2), bulat, fill=warna)
    d.text((540, yt), teks, font=f, fill='white', anchor='mm')

def gambar(t, berkas):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < HOOK:
        tulis(im, 540, 205 + ATAS, C['hook'][0], 112, PUTIH, maks=900)
        tulis(im, 540, 350 + ATAS, C['hook'][1], 140, MERAH, MERAH, maks=900)
    else:
        pita(d, C['label'], 34, 600, 128 + ATAS, 184 + ATAS, 156 + ATAS, 22, 14, (0, 0, 0, 150))
        if t >= T - AJAKAN: pita(d, C['ajakan'], 40, 700, 204 + ATAS, 274 + ATAS, 238 + ATAS, 24, 16, (215, 25, 25, 240))
    for a, b, p, s1, s2 in CUE:
        if a <= t < b:
            y = 1000 if layar_dua(t) else Y_SUB
            host = p == 'host'
            if s2:
                tulis(im, 540, y - 62, s1, 84, KUNING if host else PUTIH)
                tulis(im, 540, y + 58, s2, 112, KUNING if host else MERAH, None if host else MERAH)
            else: tulis(im, 540, y, s1, 100, KUNING if host else PUTIH)
            break
    im.save(berkas)

titik = sorted({0.0, HOOK, round(T - AJAKAN, 3), T} | {x for c in CUE for x in c[:2]} | {round(o, 3) for o in O})
titik = [x for i, x in enumerate(titik) if x <= T and (i == 0 or x - titik[i - 1] > .012)]
L = []
for i, (a, b) in enumerate(zip(titik, titik[1:])):
    gambar((a + b) / 2, f'{KERJA}/{i:03d}.png'); L.append(f"file '{i:03d}.png'\nduration {b - a:.3f}")
open(f'{KERJA}/teks.txt', 'w').write('\n'.join(L) + f"\nfile '{len(L) - 1:03d}.png'\n")
print(f'{nama}: {T} detik')
print('\n'.join(f'  {a:6.2f}-{b:6.2f} {p:5} {x} {y}' for a, b, p, x, y in CUE))

# --- gambar ---
n = len(seg); S = 'scale={}:{}:flags=lanczos,unsharp=5:5:0.7:3:3:0.0,setsar=1'
BT = 'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'
f = f'[0:v]split={n}' + ''.join(f'[i{j}]' for j in range(n)) + ';'
for j, (a, b, r) in enumerate(seg):
    p = f'[i{j}]trim={a - .004:.4f}:{b - .004:.4f},setpts=PTS-STARTPTS'
    if dua(r):
        (x, y, w, h), (x2, y2, w2, h2) = r
        f += (f'{p},split[p{j}][q{j}];[p{j}]crop={w}:{h}:{x}:{y},{S.format(1080, 960)}[u{j}];'
              f'[q{j}]crop={w2}:{h2}:{x2}:{y2},{S.format(1080, 960)}[w{j}];'
              f'[u{j}][w{j}]vstack,drawbox=0:957:1080:6:white:fill[s{j}];')
    else:
        x, y, w, h = r; f += f'{p},crop={w}:{h}:{x}:{y},{S.format(1080, 1920)}[s{j}];'
f += ''.join(f'[s{j}]' for j in range(n)) + (
    f'concat=n={n}:v=1,fps=30,eq=contrast=1.06:saturation=0.95:brightness=-0.01,vignette=PI/9,{BT}[g];'
    '[1:v]fps=30,format=rgba,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o];'
    f'[g][o]overlay=0:0:eof_action=repeat,format=yuv420p,{BT}')

# --- suara: potongan disambung halus, lalu disamakan ke -14 LUFS ---
def suara():
    au = [(a, b) for a, b, _ in seg]; ekor = 'ekor' in C
    if ekor:    # ganti ujung suara dengan bagian hening, kalau kalimat berikutnya keburu masuk
        h, q = C['ekor']; a, b = au[-1]; au[-1] = (a, h); au.append((q, q + b - h))
    m = len(au); g = f'[0:a]asplit={m}' + ''.join(f'[i{j}]' for j in range(m)) + ';'
    for j, (a, b) in enumerate(au):
        d = b - a; e = .12 if j == m - 1 else .05 if (ekor and j == m - 2) else .012
        g += f'[i{j}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d - e:.3f}:d={e}[s{j}];'
    g += ''.join(f'[s{j}]' for j in range(m)) + f'concat=n={m}:v=0:a=1'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SUMBER, '-vn', '-filter_complex', g, '-ac', '2', '-ar', '48000', f'{KERJA}/mentah.wav'], check=True)
    N = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    x = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{KERJA}/mentah.wav', '-af', N + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True, check=True).stderr
    m = json.loads(x[x.rindex('{'):x.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{KERJA}/mentah.wav', '-af',
        f"{N}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
        f'{KERJA}/suara.wav'], check=True)

masuk = ['ffmpeg', '-v', 'error', '-y', '-i', SUMBER, '-f', 'concat', '-i', f'{KERJA}/teks.txt']
if mode == 'uji':
    saat = ([.8] + [(c[0] + c[1]) / 2 for c in CUE][1:] + [T - .3])[:21]
    pilih = '+'.join(f'eq(n\\,{int(x * 30)})' for x in saat)
    subprocess.run(masuk + ['-filter_complex', f + f",select='{pilih}',scale=360:-2,tile=7x3[v]", '-map', '[v]', '-frames:v', '1', '-fps_mode', 'passthrough', f'{KERJA}/uji.png'], check=True)
    print('Lihat:', f'{KERJA}/uji.png')
else:
    suara()
    subprocess.run(masuk + ['-i', f'{KERJA}/suara.wav', '-filter_complex', f + '[v]', '-map', '[v]', '-map', '2:a', '-t', str(T), '-r', '30',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sys.argv[4]], check=True)
    print('Jadi:', sys.argv[4])
