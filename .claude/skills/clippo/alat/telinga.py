"""Telinga: dengar suara selain kata. Bunyi apa di detik berapa, sejernih apa, dan bersihkan kalau diminta.

  PYTHON telinga.py FILE                      laporan: bunyi per detik, nilai jernih 1-5, keras suara
  PYTHON telinga.py FILE bersih KELUAR.wav    buang dengung dan bising, lalu nilai sebelum dan sesudahnya

Untuk kata-katanya pakai dengar.py. "bersih" mengubah suara: jangan dipakai di suara Leo kecuali bos memintanya. Pertama kali jalan, tiga modelnya diunduh sendiri (100 MB).
"""
import csv, hashlib, os, subprocess, sys, urllib.request, wave
import numpy as np, sherpa_onnx as s

D = os.path.expanduser('~/.cache/clippo/telinga/'); H = 'https://huggingface.co/'; K = H + 'k2-fsa/sherpa-onnx-ced-base-audio-tagging-2024-04-19/resolve/main/'
MODEL = {'bunyi.onnx': (K + 'model.int8.onnx', '05c59be9615f6e24'), 'bunyi.csv': (K + 'class_labels_indices.csv', ''),      # CED, Apache-2.0
         'bersih.onnx': (H + 'Ceva-IP/DPDFNet/resolve/main/onnx/dpdfnet8_48khz_hr.onnx', '7b3afbb260a08fe9'),      # DPDFNet, Apache-2.0
         'dnsmos.onnx': ('https://raw.githubusercontent.com/microsoft/DNS-Challenge/master/DNSMOS/DNSMOS/sig_bak_ovr.onnx', '')}      # DNSMOS P.835, Microsoft
ARTI = {'Speech': 'orang bicara', 'Male speech, man speaking': 'laki-laki bicara', 'Female speech, woman speaking': 'perempuan bicara', 'Child speech, kid speaking': 'anak bicara', 'Conversation': 'ngobrol', 'Narration, monologue': 'bercerita', 'Music': 'musik', 'Laughter': 'tertawa', 'Silence': 'sepi', 'Breathing': 'napas', 'Cough': 'batuk', 'Applause': 'tepuk tangan', 'Vehicle': 'kendaraan', 'Wind': 'angin', 'Hum': 'dengung', 'Mains hum': 'dengung listrik', 'White noise': 'desis', 'Static': 'kresek', 'Whoosh, swoosh, swish': 'suara wus', 'Typing': 'mengetik', 'Inside, small room': 'gema kamar', 'Crowd': 'keramaian', 'Explosion': 'ledakan', 'Gunshot, gunfire': 'tembakan', 'Snoring': 'mengorok', 'Telephone': 'telepon'}


def siapkan():
    os.makedirs(D, exist_ok=True)
    for n, (u, h) in MODEL.items():
        if os.path.exists(D + n): continue
        b = urllib.request.urlopen(u).read()
        if h and not hashlib.sha256(b).hexdigest().startswith(h): sys.exit(f'{n} tidak cocok dengan aslinya, tidak dipakai')
        open(D + n + '.x', 'wb').write(b); os.replace(D + n + '.x', D + n)


def baca(f, r):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(r), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    return x if len(x) else sys.exit('Tidak ada suara di file ini')


def jernih(x):      # suara manusia, sepinya latar, keseluruhan; 1 jelek, 5 sempurna
    import onnxruntime as o
    q = o.SessionOptions(); q.intra_op_num_threads = 2; m = o.InferenceSession(D + 'dnsmos.onnx', q, providers=['CPUExecutionProvider']); L = 144160
    while len(x) < L: x = np.concatenate([x, x])
    A = range(0, len(x) - L + 1, max(16000, (len(x) - L) // 12 or 16000)); v = np.mean([m.run(None, {'input_1': x[None, i:i + L].astype(np.float32)})[0][0] for i in A], 0)
    return [float(np.polyval(p, y)) for p, y in zip(([-.08397278, 1.22083953, .0052439], [-.13166888, 1.60915514, -.39604546], [-.06766283, 1.11546468, .04602535]), v)]


def bunyi(x, r=16000, lebar=2., geser=1.):
    # 'Speech synthesizer' dibuang: suara Leo yang asli pun ditandai begitu
    t = s.AudioTagging(s.AudioTaggingConfig(model=s.AudioTaggingModelConfig(ced=D + 'bunyi.onnx', num_threads=3), labels=D + 'bunyi.csv', top_k=6)); out = []
    for i in range(0, max(1, int(len(x) / r / geser))):
        p = x[int(i * geser * r):int((i * geser + lebar) * r)]
        if len(p) < r // 2: break
        q = t.create_stream(); q.accept_waveform(r, p); out.append((i * geser, [(e.name, e.prob) for e in t.compute(q) if e.prob > .12 and e.name != 'Speech synthesizer']))
    return out


def lapor(f):
    x = baca(f, 16000); lama = len(x) / 16000; a, b, c = jernih(x); k = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; ambil = lambda n: [z for z in k.splitlines() if n in z][-1].split(':')[1].strip()
    print(f'{os.path.basename(f)}: {lama:.1f} detik\n  jernih: suara {a:.2f}, latar {b:.2f}, keseluruhan {c:.2f} (dari 5)\n  keras: {ambil("I:")}, puncak {ambil("Peak:")}')
    baris = []
    for t, e in bunyi(x):
        n = ', '.join(ARTI.get(y, y) for y, p in e[:4]) or 'tidak jelas'
        if baris and baris[-1][2] == n: baris[-1][1] = t + 1
        else: baris.append([t, t + 1, n])
    for t, u, n in baris: print(f'  {t:5.0f}-{u:<4.0f} {n}')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 4) or len(sys.argv) == 4 and sys.argv[2] != 'bersih': sys.exit(__doc__)
    siapkan()
    if len(sys.argv) == 2: lapor(sys.argv[1])
    else:
        x = baca(sys.argv[1], 48000); m = s.OfflineSpeechDenoiser(s.OfflineSpeechDenoiserConfig(model=s.OfflineSpeechDenoiserModelConfig(dpdfnet=s.OfflineSpeechDenoiserDpdfNetModelConfig(model=D + 'bersih.onnx'), num_threads=3))); h = m(x, 48000); y = np.asarray(h.samples, np.float32); keluar = sys.argv[3]
        w = wave.open(keluar, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(h.sample_rate); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
        for n, f in (('sebelum', sys.argv[1]), ('sesudah', keluar)): print(n, 'suara %.2f, latar %.2f, keseluruhan %.2f' % tuple(jernih(baca(f, 16000))))
