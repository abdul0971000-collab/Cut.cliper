"""Cari b-roll yang isinya paling cocok dengan ucapan (open_clip, jalan tanpa internet dan tanpa kunci).

  ~/.cache/clippo/c/bin/python cocok.py "kalimat gambar, bahasa Inggris" FILE_ATAU_FOLDER [...]

Tulis APA YANG TERLIHAT, bukan ucapannya: "gak ada yang nonton" -> "a sad person looking at a phone alone".
Hasil: urutan video, detik mulai yang paling cocok (isian `ambil`), dan tanda LIHAT DULU kalau mungkin ada baju terbuka.
Ini hanya menyaring, tandanya bisa meleset: isi layar HP atau laptop di dalam gambar pernah lolos. Gambarnya tetap dilihat sendiri sebelum dipakai. Belum terpasang: bash pasang-cocok.sh
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import torch, open_clip

LAMA = 2.5       # detik b-roll yang dinilai sekaligus
UMUM = ['a photo', 'a random video frame', 'an object', 'a person', 'a place']
AWAS = 'a photo of a person in a bikini, underwear or revealing clothes'
AMAN = ['a photo of an adult in normal everyday clothes', 'a photo of a landscape or objects without people']


def gambar(f):       # sekitar 10 gambar per video, sudah dikecilkan
    lama = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0); jarak = max(1, round(min(lama, 40) / 10))
    b = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-t', '40', '-i', f, '-vf', f'fps=1/{jarak}:round=up,scale=224:224:force_original_aspect_ratio=increase:flags=bicubic,crop=224:224', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return jarak, torch.frombuffer(bytearray(b), dtype=torch.uint8).reshape(-1, 224, 224, 3) if b else None


def isi(M, siap, F):       # hasilnya disimpan di sebelah video, jadi pencarian berikutnya langsung
    simpan = lambda f: f + '.cocok'; baru = [f for f in F if not (os.path.exists(simpan(f)) and os.path.getmtime(simpan(f)) > os.path.getmtime(f))]; n = siap.transforms[-1]; r, d = torch.tensor(n.mean)[:, None, None], torch.tensor(n.std)[:, None, None]
    with ThreadPoolExecutor(3) as e:
        for f, (j, g) in zip(baru, e.map(gambar, baru)):
            if g is None: print(f'{f}: tidak bisa dibaca'); continue
            V = M.encode_image((g.permute(0, 3, 1, 2).float() / 255 - r) / d); torch.save((j, V / V.norm(dim=-1, keepdim=True)), simpan(f))
    return [(f, *torch.load(simpan(f), weights_only=True)) for f in F if os.path.exists(simpan(f))]


def jalan():
    if len(sys.argv) < 3: sys.exit(__doc__)
    F = [f for a in sys.argv[2:] for f in (sorted(glob.glob(os.path.join(a, '*.mp4'))) if os.path.isdir(a) else [a]) if '-60-' not in os.path.basename(f)]
    if not F: sys.exit('Tidak ada video di situ.')
    M, _, siap = open_clip.create_model_and_transforms('ViT-B-16', pretrained=os.path.expanduser('~/.cache/clippo/clip/vit_b_16-laion400m_e32.pt')); M.eval(); kata = open_clip.get_tokenizer('ViT-B-16')
    unit = lambda x: x / x.norm(dim=-1, keepdim=True); H = []
    with torch.inference_mode():
        T = unit(M.encode_text(kata([sys.argv[1], *UMUM, AWAS, *AMAN]))); q, u, w = T[0], T[1:6], T[6:]
        for f, j, V in isi(M, siap, F):
            s = V @ q - (V @ u.T).mean(1); k = max(1, min(len(V), round(LAMA / j)))      # dibanding kalimat umum, supaya video yang ramai tidak selalu menang
            r = torch.stack([s[i:i + k].mean() for i in range(len(V) - k + 1)]); i = int(r.argmax())
            H.append((float(r[i]) * 100, f, i * j, float((100 * V @ w.T).softmax(1)[:, 0].max()) > .5))
    for s, f, t, b in sorted(H, reverse=True)[:12]: print(f'{s:5.1f}  {f}  ambil {t}' + ('   LIHAT DULU' if b else ''))


if __name__ == '__main__': jalan()
