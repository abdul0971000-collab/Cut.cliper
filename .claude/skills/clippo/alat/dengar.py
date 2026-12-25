"""Dengarkan video, hasilnya daftar kata dengan detiknya, siap dipakai sebagai "kata" di isian.

  PYTHON dengar.py VIDEO KELUAR.json [BAHASA=id]

Ejaan dan waktu datang dari dua pendengar berbeda lalu dicocokkan. Tetap baca hasilnya: nama orang dan angka sering salah.
"""
import difflib, glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, sherpa_onnx

if len(sys.argv) < 3: sys.exit(__doc__)
A = os.path.expanduser('~/.cache/clippo'); R = 16000; bahasa = sys.argv[3] if len(sys.argv) > 3 else 'id'
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
if not len(a): sys.exit('Tidak ada suara di video ini')
L = R // 20; keras = np.sqrt(np.add.reduceat(a ** 2, np.arange(0, len(a), L)) / L); keras = np.convolve(np.pad(keras, 2, mode='edge'), np.ones(5) / 5, 'valid')


def belah(pendek, panjang):         # potong hanya di tempat paling sepi, supaya tidak ada kata terbelah
    p = [0]
    while len(keras) - p[-1] > panjang * 20: q = p[-1] + int(pendek * 20); p.append(q + int(np.argmin(keras[q:p[-1] + int(panjang * 20)])))
    p.append(len(keras)); return [(x * L, min(y * L, len(a))) for x, y in zip(p, p[1:]) if y - x > 3]


T = f'{A}/sherpa-onnx-whisper-turbo/turbo'; C = glob.glob(f'{A}/*omnilingual*')[0]
ejaan = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{T}-encoder.int8.onnx', decoder=f'{T}-decoder.int8.onnx', tokens=f'{T}-tokens.txt', language=bahasa, task='transcribe', num_threads=2)
waktu = sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=f'{C}/model.int8.onnx', tokens=f'{C}/tokens.txt', num_threads=2)


def kerja(alat, p, q): s = alat.create_stream(); s.accept_waveform(R, a[p:q]); alat.decode_stream(s); return s.result


def kata_waktu(p, q):
    r = kerja(waktu, p, q); out, kini, t0, t1 = [], '', 0, 0
    for h, t in [*zip(r.tokens, r.timestamps), (' ', 0)]:
        if h.strip() in ('', '|', '▁'):
            if kini: out.append((t0, t1 + .08, kini))
            kini = ''
        else: t0 = t if not kini else t0; t1 = t; kini += h
    return [(p / R + x, p / R + y, z) for x, y, z in out]


with ThreadPoolExecutor(2) as ex:
    E = [(p, q, ex.submit(kerja, ejaan, p, q)) for p, q in belah(14, 26)]; K = [ex.submit(kata_waktu, p, q) for p, q in belah(6, 11)]; E = [(p / R, q / R, e.result().text.split()) for p, q, e in E]; K = sorted(x for k in K for x in k.result())
polos = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); hasil = []
for p, q, W in E:           # tempelkan waktu ke ejaan: huruf demi huruf, jadi tetap cocok walau ejaannya beda
    W = [w for w in W if polos(w)]; k = [x for x in K if p - .05 <= (x[0] + x[1]) / 2 < q + .05]; hw = [(j, h) for j, w in enumerate(W) for h in polos(w)]; ht = []
    for t0, t1, w in k: n = max(1, len(polos(w))); ht += [(t0 + (t1 - t0) * j / n, t0 + (t1 - t0) * (j + 1) / n, h) for j, h in enumerate(polos(w))]
    cocok = {}
    for m in difflib.SequenceMatcher(None, [h for _, h in hw], [h for *_, h in ht], autojunk=False).get_matching_blocks():
        for j in range(m.size): cocok.setdefault(hw[m.a + j][0], []).append(ht[m.b + j])
    w = [[cocok[j][0][0], cocok[j][-1][1], x] if len(cocok.get(j, [])) * 2 >= len(polos(x)) else [None, None, x] for j, x in enumerate(W)]
    for j, x in enumerate(w):       # kata yang tidak ketemu waktunya dibagi rata di celahnya
        if x[0] is None:
            n = next((v for v in range(j, len(w)) if w[v][0] is not None), len(w)); kiri = w[j - 1][1] if j else (k[0][0] if k else p); kanan = w[n][0] if n < len(w) else min(q, kiri + .35 * (n - j)); s = max(.12, (kanan - kiri) / (n - j)); x[0], x[1] = kiri, kiri + s
    hasil += w
for x, y in zip(hasil, hasil[1:]):
    y[0] = max(y[0], x[0] + .06); x[1] = min(max(x[1], x[0] + .08), max(y[0], x[0] + .06))
hasil = [[round(x, 2), round(max(y, x + .08), 2), z] for x, y, z in hasil]; json.dump(hasil, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
baris = []
for x, y, z in hasil:
    if not baris or re.search(r'[.!?]$', baris[-1][-1][2]) or x - baris[-1][-1][1] > .8: baris.append([])
    baris[-1].append((x, y, z))
for b in baris: print(f'[{b[0][0]:.2f}-{b[-1][1]:.2f}] ' + ' '.join(z for *_, z in b))
jeda = [(x[1], y[0]) for x, y in zip(hasil, hasil[1:]) if y[0] - x[1] > .8]; print(f"\n{len(hasil)} kata -> {sys.argv[2]}. Bicara mulai di detik {hasil[0][0] if hasil else 0}. Jeda panjang: {', '.join(f'{x:.1f}-{y:.1f}' for x, y in jeda) or 'tidak ada'}")
