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

# potong tiap 15-25 detik di titik paling hening, supaya tidak ada kata terbelah
w = int(.1 * R); lv = np.array([np.sqrt((a[i:i + w] ** 2).mean()) for i in range(0, len(a), w)])
batas = [0]
while len(lv) - batas[-1] > 250: batas.append(batas[-1] + 150 + int(np.argmin(lv[batas[-1] + 150:batas[-1] + 250])))
batas.append(len(lv)); bagian = [(p * w, min(q * w, len(a))) for p, q in zip(batas, batas[1:])]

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

with ThreadPoolExecutor(2) as e:
    W = [e.submit(baca, wh, p, q) for p, q in bagian]; K = [e.submit(baca, ct, p, q) for p, q in bagian]
    for (p, q), x, y in zip(bagian, W, K):
        print(f'[{t0 + p / R:.1f}-{t0 + q / R:.1f}] KALIMAT:{x.result().text}')
        print(f'    KATA: {kata(y.result(), t0 + p / R)}')
