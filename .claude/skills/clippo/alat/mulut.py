"""Suara jadi gerak mulut: bentuk mulut per detik mengikuti huruf bahasa Indonesia yang benar-benar terucap.

  PYTHON mulut.py SUARA.wav KELUAR.json      [[detik, bentuk, kuat], ...] untuk tokoh3d.py

Bentuk: Sil PP FF TH DD KK CH SS nn RR aa E I O U (15 bentuk baku, sama dengan tokoh Rocketbox).
"""
import glob, json, os, subprocess, sys
import numpy as np, sherpa_onnx

H = {'a': 'aa', 'e': 'E', 'i': 'I', 'o': 'O', 'u': 'U', 'b': 'PP', 'p': 'PP', 'm': 'PP', 'f': 'FF', 'v': 'FF', 'd': 'DD', 't': 'DD', 'l': 'nn', 'n': 'nn', 'r': 'RR', 'k': 'KK', 'g': 'KK', 'q': 'KK', 'x': 'KK', 'h': 'aa', 'c': 'CH', 'j': 'CH', 'y': 'I', 's': 'SS', 'z': 'SS', 'w': 'U'}
KUAT = {'aa': .85, 'E': .7, 'I': .6, 'O': .8, 'U': .75, 'PP': 1, 'FF': .9}; R = 16000


def mulut(f):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); C = glob.glob(os.path.expanduser('~/.cache/clippo/*omnilingual*'))[0]
    alat = sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(model=f'{C}/model.int8.onnx', tokens=f'{C}/tokens.txt', num_threads=4); L = R // 50; k = np.sqrt(np.add.reduceat(a ** 2, np.arange(0, len(a), L)) / L); k = np.convolve(np.pad(k, 2, mode='edge'), np.ones(5) / 5, 'valid'); acu = np.percentile(k, 90)
    p, titik = 0, []
    while p < len(k):
        q = len(k) if len(k) - p <= 1250 else p + 700 + int(np.argmin(k[p + 700:p + 1250])); s = alat.create_stream(); s.accept_waveform(R, a[p * L:q * L]); alat.decode_stream(s)
        titik += [(p / 50 + t, h.lower()) for h, t in zip(s.result.tokens, s.result.timestamps) if h.lower() in H]; p = q
    out = [[0., 'Sil', 0.]]
    for i, (t, h) in enumerate(titik):
        b = H[h]
        if i and h == titik[i - 1][1] and t - titik[i - 1][0] < .06: continue
        if h == 'h' and i: b = H[titik[i - 1][1]]
        if i and t - titik[i - 1][0] > .28: out.append([round(titik[i - 1][0] + .14, 3), 'Sil', 0.])      # jeda: mulut menutup
        out.append([round(t, 3), b, round(float(KUAT.get(b, .55) * np.clip(.55 + .5 * k[min(len(k) - 1, int(t * 50))] / acu, .55, 1.05)), 3)])
    if titik: out.append([round(titik[-1][0] + .14, 3), 'Sil', 0.])
    return out


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    m = mulut(sys.argv[1]); json.dump(m, open(sys.argv[2], 'w')); print(len(m), 'bentuk,', m[0][0], 'sampai', m[-1][0], 'detik')
