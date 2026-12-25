"""Ubah suara video jadi teks, lengkap dengan detik tiap kata.

  PYTHON teks.py VIDEO [BAHASA=id] [MULAI] [SELESAI]

Baris KALIMAT: ejaan bagus, waktu kasar. Baris KATA: waktu tepat, ejaan bisa salah.
Pakai KALIMAT untuk isi subtitle dan KATA untuk menentukan detik potong.
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, sherpa_onnx

if len(sys.argv) < 2: sys.exit(__doc__)
D = os.environ.get('KLIP_ALAT', os.path.expanduser('~/.cache/klip-alat')); R = 16000
bahasa = sys.argv[2] if len(sys.argv) > 2 else 'id'
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
potong = ['-t', str(float(sys.argv[4]) - t0)] if len(sys.argv) > 4 else []
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), *potong, '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
if not len(a): sys.exit('Tidak ada suara di video ini.')

# potong di titik paling hening, supaya tidak ada kata terbelah
w = int(.1 * R); lv = np.array([np.sqrt((a[i:i + w] ** 2).mean()) for i in range(0, len(a), w)])
def bagi(kecil, besar):
    batas = [0]
    while len(lv) - batas[-1] > besar: batas.append(batas[-1] + kecil + int(np.argmin(lv[batas[-1] + kecil:batas[-1] + besar])))
    batas.append(len(lv)); return [(p * w, min(q * w, len(a))) for p, q in zip(batas, batas[1:])]
bagian, pendek = bagi(150, 250), bagi(60, 110)      # KATA kacau kalau potongannya lebih dari sekitar 12 detik

T = glob.glob(D + '/sherpa-onnx-whisper-turbo')[0]; C = glob.glob(D + '/*omnilingual*/')[0]
wh = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=T + '/turbo-encoder.int8.onnx', decoder=T + '/turbo-decoder.int8.onnx', tokens=T + '/turbo-tokens.txt', language=bahasa, task='transcribe', num_threads=2)
ct = sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=C + 'model.int8.onnx', tokens=C + 'tokens.txt', num_threads=2)

def baca(r, p, q):
    s = r.create_stream(); s.accept_waveform(R, a[p:q]); r.decode_stream(s); return s.result

def kata(x, awal):
    out, k, st = [], '', 0
    for t, q in list(zip(x.tokens, x.timestamps)) + [(' ', 0)]:
        if t.strip() in ('', '|', '▁'):
            if k: out.append(f'{awal + st:.2f}|{k}')
            k = ''
        else:
            if not k: st = q
            k += t
    return ' '.join(out)

def kata_ulang(p, q):
    x = baca(ct, p, q); huruf = sum(len(t.strip()) for t in x.tokens)
    if huruf >= 5 * (q - p) / R or q - p < 4 * R: return kata(x, t0 + p / R)
    m = (p + q) // 2 // w; m = (m - 10 + int(np.argmin(lv[m - 10:m + 10]))) * w       # terlalu sedikit huruf: baca ulang per separuh
    return kata_ulang(p, m) + ' ' + kata_ulang(m, q)

with ThreadPoolExecutor(2) as e:
    W = [e.submit(baca, wh, p, q) for p, q in bagian]; K = [e.submit(kata_ulang, p, q) for p, q in pendek]
    for (p, q), x in zip(bagian, W): print(f'[{t0 + p / R:.1f}-{t0 + q / R:.1f}] KALIMAT:{x.result().text}')
    for (p, q), y in zip(pendek, K): print(f'[{t0 + p / R:.1f}-{t0 + q / R:.1f}] KATA: {y.result()}')
