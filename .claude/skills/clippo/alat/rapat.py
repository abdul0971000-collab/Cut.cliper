"""Merapatkan jeda kosong di video bicara. Tidak ada kata yang dibuang, suaranya tidak diubah.
Pakai: python rapat.py VIDEO kata.json DASAR [--buang 10.55-11.70]     (--buang = gumaman "eee" yang sudah didengar sendiri)
Hasil: DASAR.mov, DASAR.json (waktu kata yang baru), dan daftar `sambung` untuk isian JSON."""
import json, subprocess, sys
import numpy as np
from inti import beda, info, pembaca
R = 48000


def jeda(x, F, kata, buang):       # bagian sepi minimal .52 detik; .17 detik sesudah kata dan .13 detik sebelum kata berikutnya dibiarkan
    m = x.mean(1); L = R // 50; e = 20 * np.log10(np.sqrt([(m[i:i + L] ** 2).mean() for i in range(0, len(m) - L, L)]) + 1e-6)
    for a, b in buang: e[int(a * 50):int(b * 50)] = -80
    batas = min(-42, np.percentile(e, 95) - 24); sepi = np.r_[False, e < batas, False]; g = np.flatnonzero(np.diff(sepi.astype(int))); out = []
    for i, j in zip(g[::2], g[1::2]):
        a, b = i / 50, j / 50
        if b - a < .52 or a < .3 or j > len(e) - 5: continue
        a, b = np.ceil((a + .17) * F) / F, np.floor((b - .13) * F) / F
        if b - a >= .16: out.append((a, b))
    return out


if __name__ == '__main__':
    arg = sys.argv[1:]; buang = []
    if '--buang' in arg: i = arg.index('--buang'); buang = [tuple(map(float, v.split('-'))) for v in arg[i + 1:]]; arg = arg[:i]
    if len(arg) != 3: sys.exit(__doc__)
    f, fk, dasar = arg; I = info(f); F = float(I['fps']); kata = json.load(open(fk))
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    lalu, n, kam = None, 0, []
    for g in pembaca(f, I, kecil=160):      # ganti kamera asli, supaya tidak ada kilasan orang yang salah di sambungan
        if lalu is not None and beda(lalu, g) > 28: kam.append(n)
        lalu = g; n += 1
    J = jeda(x, F, kata, buang); p = [0] + [round(v * F) for q in J for v in q] + [n]; seg = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]
    if len(seg) < 2: sys.exit('Tidak ada jeda yang perlu dirapatkan. Pakai video mentahnya langsung')
    suara, urut, h = [], [], int(.004 * R); r = np.linspace(0, 1, h)[:, None]
    for i, (a, b) in enumerate(seg):
        s0, s1 = round(a / F * R), round(b / F * R); s = x[s0:s1]; s = np.pad(s, ((0, s1 - s0 - len(s)), (0, 0))).copy(); s[:h] *= r; s[-h:] *= r[::-1]; suara.append(s)
        q = list(range(a, b)); c = [v for v in kam if 0 < v - a <= round(F / 2)]
        if i and c and seg[i - 1][1] + c[0] - a <= a: q[:c[0] - a] = range(seg[i - 1][1], seg[i - 1][1] + c[0] - a)      # sisa gambar sebelum ganti kamera diganti lanjutan gambar tadi
        urut += q
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', dasar + '.wav'], input=np.concatenate(suara).astype(np.float32).tobytes(), check=True)
    v = np.array(urut); pilih = '+'.join(f'between(n,{q[0]},{q[-1]})' for q in np.split(v, np.flatnonzero(np.diff(v) != 1) + 1))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-i', dasar + '.wav', '-filter_complex', f"[0:v]fps={I['fps']},select='{pilih}',setpts=N/({I['fps']})/TB[v]", '-map', '[v]', '-map', '1:a', '-r', str(I['fps']), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '9', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', dasar + '.mov'], check=True)

    def ke(t):
        s = 0
        for a, b in seg:
            if t * F <= a: return s / F
            if t * F <= b: return (s + t * F - a) / F
            s += b - a
        return s / F
    json.dump([[round(ke(a), 3), round(max(ke(a) + .08, ke(b)), 3), w] for a, b, w in kata], open(dasar + '.json', 'w'), ensure_ascii=False)
    print(f"{n / F:.2f} detik jadi {len(urut) / F:.2f}, {len(J)} jeda dirapatkan"); print('"sambung":', [round(ke(a / F), 3) for a, _ in seg[1:]])
    rawan = [w for a, b, w in kata if any(a < q + .02 and b > z - .02 or a > q and b < z for q, z in J)]
    if rawan: print('Dengarkan lagi, kata ini dekat dengan jeda:', rawan)
