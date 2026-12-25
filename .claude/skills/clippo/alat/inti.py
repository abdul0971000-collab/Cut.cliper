"""Bagian yang dipakai bersama: baca info video, dan periksa video mentah (wajah, mata, ganti kamera, gambar kembar)."""
import json, os, subprocess, sys
from fractions import Fraction
import cv2, numpy as np

ALAT = os.path.expanduser('~/.cache/clippo')
W, H = 1080, 1920
JUJUR = [Fraction(24000, 1001), Fraction(24), Fraction(25), Fraction(30000, 1001), Fraction(30), Fraction(50), Fraction(60000, 1001), Fraction(60)]


def info(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True, check=True).stdout)
    v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    if not v: sys.exit(f'{f}: tidak ada gambar di file ini')
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None); w, h = v['width'], v['height']
    if any(abs(int(x.get('rotation', 0))) % 180 == 90 for x in v.get('side_data_list', [])): w, h = h, w      # rekaman HP yang diputar
    rata, dasar = Fraction(v['avg_frame_rate']), Fraction(v['r_frame_rate']); goyang = abs(rata / dasar - 1) > .01
    f0 = rata
    while f0 > 61: f0 /= 2
    dekat = min(JUJUR, key=lambda x: abs(x - f0)); fps = dekat if abs(dekat / f0 - 1) < .01 and not goyang else Fraction(60 if f0 > 45 else 30)
    return dict(w=w, h=h, fps=fps, fps_asli=rata, goyang=goyang, lama=float(v.get('duration') or j['format']['duration']), lama_suara=float(a.get('duration') or j['format']['duration']) if a else 0,
                suara=bool(a), hdr=v.get('color_transfer') in ('arib-std-b67', 'smpte2084'), v=v, a=a)


def pembaca(f, i, mulai=0, lama=None, kecil=None):
    """Aliran gambar mentah dengan jarak waktu rata. kecil = lebar gambar kalau hanya untuk diperiksa."""
    vf = [f"fps={i['fps']}"]; w, h = i['w'], i['h']
    if i['hdr']: vf += ['zscale=t=linear:npl=100', 'tonemap=hable', 'zscale=p=bt709:t=bt709:m=bt709:r=tv']
    if kecil: h = round(h * kecil / w / 2) * 2; w = kecil; vf.append(f'scale={w}:{h}:flags=area')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{mulai:.4f}', '-i', f, *(['-t', f'{lama:.4f}'] if lama else []), '-an', '-vf', ','.join(vf), '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    try:
        while True:
            b = p.stdout.read(w * h * 3)
            if len(b) < w * h * 3: return
            yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally: p.kill(); p.wait()


class Wajah:
    def __init__(s, banyak=4):
        os.environ.setdefault('GLOG_minloglevel', '3')
        import mediapipe as mp
        from mediapipe.tasks import python as t
        from mediapipe.tasks.python import vision as v
        s.mp = mp; s.d = v.FaceLandmarker.create_from_options(v.FaceLandmarkerOptions(base_options=t.BaseOptions(model_asset_path=f'{ALAT}/face_landmarker.task'), output_face_blendshapes=True, num_faces=banyak, min_face_detection_confidence=.4))

    def __call__(s, bgr):
        """Wajah yang kecil atau menyamping sering tidak terbaca di gambar utuh, jadi dicari lagi per potongan."""
        out = s.cari(bgr)
        if out: return out
        h, w = bgr.shape[:2]; q = int(min(h, w) * .75); titik = lambda n: sorted({round(v) for v in np.linspace(0, n - q, int(np.ceil((n - q) / (q * .5))) + 1)}) if n > q else [0]
        for y in titik(h):
            for x in titik(w):
                for f in s.cari(bgr[y:y + q, x:x + q].copy()):
                    for k, a, n in (('x', x, w), ('w', 0, w), ('y', y, h), ('h', 0, h), ('atas', y, h), ('bawah', y, h), ('mata', y, h), ('mulut', y, h)): f[k] = (f[k] * q + a) / n
                    if not any(abs(f['x'] - o['x']) < .6 * o['w'] and abs(f['y'] - o['y']) < .6 * o['h'] for o in out): out.append(f)
        return out

    def cari(s, bgr):
        r = s.d.detect(s.mp.Image(image_format=s.mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))); out = []
        for p, b in zip(r.face_landmarks, r.face_blendshapes):
            n = {c.category_name: c.score for c in b}; x = [q.x for q in p]; y = [q.y for q in p]
            # ukuran 0-1 dari gambar; pejam = dua mata sekaligus tertutup
            out.append(dict(x=(min(x) + max(x)) / 2, y=(min(y) + max(y)) / 2, w=max(x) - min(x), h=max(y) - min(y), atas=min(y), bawah=max(y), mata=(p[159].y + p[386].y) / 2, mulut=p[17].y, pejam=min(n['eyeBlinkLeft'], n['eyeBlinkRight']), buka_mulut=n['jawOpen']))
        return out

    def tutup(s): s.d.close()


def beda(a, b): return float(cv2.absdiff(a, b).mean())


def periksa_mentah(f, mulai=0, lama=None):
    """Hasilnya disimpan, jadi membaca video yang sama dua kali tidak lama."""
    simpan = os.path.join(ALAT, 'baca'); os.makedirs(simpan, exist_ok=True); st = os.stat(f); nama = os.path.join(simpan, f'3-{os.path.basename(f)}-{st.st_size}-{int(st.st_mtime)}-{mulai:.3f}-{lama or 0:.3f}.json')
    if os.path.exists(nama): return json.load(open(nama))
    i = info(f); cari = Wajah(); kecil = min(960, i['w'] // 2 * 2); d, atas, wajah, lalu, warna0 = [], [], {}, None, None; ganti = [0]
    for k, im in enumerate(pembaca(f, i, mulai, lama, kecil)):
        g = cv2.cvtColor(cv2.resize(im, (320, round(320 * i['h'] / i['w'])), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        hist = cv2.normalize(cv2.calcHist([cv2.resize(im, (160, 160))], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3), None, 1, 0, cv2.NORM_L1)
        if lalu is not None:
            d.append(beda(g, lalu)); q = int(len(g) * .55); atas.append(beda(g[:q], lalu[:q]))
            if d[-1] > 12 and cv2.compareHist(hist, warna0, cv2.HISTCMP_BHATTACHARYYA) > .28 and k - ganti[-1] > 5: ganti.append(k)
        else: d.append(0.); atas.append(0.)
        lalu, warna0 = g, hist
        if k < 1.2 * i['fps'] or k - ganti[-1] < 12 or k % 3 == 0: wajah[k] = cari(im)
    cari.tutup(); n = len(d); x = np.array(d); kembar = []
    for k in range(1, n):       # kembar = gambar sama persis padahal gambar di sekitarnya bergerak
        s = np.delete(x[max(1, k - 6):k + 7], min(k - 1, 6)); m = np.median(s) if len(s) else 0
        if m > .2 and x[k] < .15 * m: kembar.append(k)
    out = dict(jumlah=n, fps=float(i['fps']), ganti=ganti, kembar=kembar, beda=[round(v, 3) for v in d], beda_atas=[round(v, 3) for v in atas], wajah={str(k): v for k, v in wajah.items()})
    json.dump(out, open(nama, 'w')); return out


def utama(baca, pilih=None):
    """Satu wajah per saat: yang dipilih (kiri/kanan/angka 0-1), kalau tidak yang paling besar dan tidak meloncat-loncat."""
    ganti = baca['ganti'] + [10 ** 9]; out, lalu, bagian = {}, None, -1
    for k, fs in sorted((int(k), v) for k, v in baca['wajah'].items()):
        b = max(j for j, g in enumerate(ganti) if g <= k)
        if b != bagian: lalu, bagian = None, b
        if not fs: continue
        p = pilih(k) if pilih else None
        if p == 'kiri': f = min(fs, key=lambda q: q['x'])
        elif p == 'kanan': f = max(fs, key=lambda q: q['x'])
        elif isinstance(p, (int, float)): f = min(fs, key=lambda q: abs(q['x'] - p))
        else: f = max(fs, key=lambda q: q['w'] * q['h'] * (1 if lalu is None else np.exp(-abs(q['x'] - lalu) / max(.03, q['w']))))
        out[k] = f; lalu = f['x']
    return out


def batas_pejam(wajah):      # tiap orang beda; patokannya mata orang itu sendiri saat biasa
    return min(.45, float(np.median([f['pejam'] for f in wajah.values()])) + .16) if wajah else 1
