"""Buat b-roll sendiri, tanpa mengambil dari video orang lain.

  PYTHON broll.py piringan|bioskop HASIL.mp4 [DETIK=3] [UKURAN=1080x1920]

piringan = piringan hitam berputar (album, lagu, musik). bioskop = layar bioskop hitung mundur (film, rilis, tayang).
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

if len(sys.argv) < 3 or sys.argv[1] not in ('piringan', 'bioskop'): sys.exit(__doc__)
nama, hasil = sys.argv[1:3]; lama = float(sys.argv[3]) if len(sys.argv) > 3 else 3; W, H = map(int, (sys.argv[4] if len(sys.argv) > 4 else '1080x1920').split('x'))
FPS = 30; ANTON = os.path.expanduser('~/.cache/klip-alat/Anton.ttf'); rng = np.random.default_rng(5); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); U = min(W, H)


def buram(a, r):        # buram besar dihitung di gambar kecil supaya cepat
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); k = max(1, int(r // 5))
    return np.asarray(im.resize((im.width // k, im.height // k), Image.BOX).filter(ImageFilter.GaussianBlur(r / k)).resize(im.size, Image.BICUBIC) if k > 1 else im.filter(ImageFilter.GaussianBlur(r)), np.float32)


BUTIR = rng.normal(0, 4, (4, H, W, 1)).astype(np.float32)      # butiran halus supaya tidak terlihat seperti gambar komputer


def miring(sudut, n):       # petakan kotak n x n ke empat titik di layar
    A = []
    for (x, y), (u, v) in zip(sudut, ((0, 0), (n, 0), (n, n), (0, n))): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    return np.linalg.solve(np.array(A, float), np.array([c for p in ((0, 0), (n, 0), (n, n), (0, n)) for c in p], float))


if nama == 'piringan':
    n = 1500; c = n / 2; y, x = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(x - c, y - c); th = np.arctan2(y - c, x - c)
    alur = np.interp(r, np.arange(n), 1 + .35 * rng.standard_normal(n)); jeda = np.clip(np.min([np.abs(r - k) for k in (330, 430, 545, 640)], axis=0) / 5, .35, 1)
    kilau = np.exp(-((np.angle(np.exp(2j * (th + .9))) / 2) / .17) ** 2) + .45 * np.exp(-((np.angle(np.exp(2j * (th - .55))) / 2) / .1) ** 2)
    disk = (17 + 7 * alur + 125 * kilau * alur * jeda)[..., None] * np.array([1, .93, .84], np.float32); disk[r > 738] *= 1.5
    disk = np.dstack([np.clip(disk, 0, 255), 255 * np.clip(c - 4 - r, 0, 1)]).astype(np.uint8); disk = Image.fromarray(disk, 'RGBA')
    q = 2 * 255; label = Image.new('RGBA', (2 * q, 2 * q)); d = ImageDraw.Draw(label); d.ellipse((4, 4, 2 * q - 4, 2 * q - 4), fill=(206, 24, 44, 255)); d.ellipse((60, 60, 2 * q - 60, 2 * q - 60), outline=(250, 225, 205, 255), width=8)
    d.text((q, q - 230), 'SIDE A', font=ImageFont.truetype(ANTON, 150), fill=(250, 235, 220, 255), anchor='mm'); d.text((q, q + 240), '33 RPM', font=ImageFont.truetype(ANTON, 92), fill=(250, 235, 220, 255), anchor='mm'); label = label.resize((q, q), Image.LANCZOS)
    cx, cy, a = W * .47, H * .5, U * .72; M = miring([(cx - a * .86, cy - a * .72), (cx + a * .86, cy - a * .72), (cx + a * 1.12, cy + a * .84), (cx - a * 1.12, cy + a * .84)], n)
    meja = np.clip(1.25 - np.hypot((xx - W * .3) / W, (yy - H * .25) / H) * 1.15, .1, 1)[..., None] * np.array([74, 50, 34], np.float32)
    bayang = Image.new('L', (W, H)); ImageDraw.Draw(bayang).ellipse((cx - a, cy - a * .66, cx + a * 1.04, cy + a * .95), fill=190); meja *= 1 - np.asarray(bayang.filter(ImageFilter.GaussianBlur(U * .05)), np.float32)[..., None] / 255
    meja = Image.fromarray(meja.astype(np.uint8)); lengan = Image.new('RGBA', (2 * W, 2 * H)); d = ImageDraw.Draw(lengan); P = lambda u, v: (2 * (cx + a * u), 2 * (cy + a * v)); s = U / 1080
    d.line([P(1.02, -1.0), P(.93, -.2), P(.52, .33)], fill=(196, 188, 178, 255), width=int(34 * s), joint='curve'); d.line([P(1.012, -1.0), P(.922, -.2), P(.512, .33)], fill=(244, 238, 230, 255), width=int(9 * s), joint='curve')
    d.line([P(.56, .275), P(.43, .455)], fill=(28, 26, 26, 255), width=int(84 * s)); d.line([P(.545, .28), P(.42, .45)], fill=(92, 86, 80, 255), width=int(10 * s)); lengan = lengan.resize((W, H), Image.LANCZOS)
    gelap = Image.new('RGBA', (W, H)); gelap.paste((0, 0, 0, 150), (int(26 * s), int(38 * s)), lengan.split()[3]); gelap = gelap.filter(ImageFilter.GaussianBlur(14 * s))
    def bingkai(t):
        k = disk.copy(); l = label.rotate(-200 * t, Image.BICUBIC); k.alpha_composite(l, (int(c - q / 2), int(c - q / 2))); ImageDraw.Draw(k).ellipse((c - 11, c - 11, c + 11, c + 11), fill=(215, 205, 195, 255))
        im = meja.convert('RGBA'); im.alpha_composite(k.transform((W, H), Image.PERSPECTIVE, M, Image.BICUBIC)); im.alpha_composite(gelap); im.alpha_composite(lengan); z = np.asarray(im.convert('RGB'), np.float32)
        jauh = np.clip(np.abs(yy / H - .52) * 3.2 - .55, 0, 1)[..., None]; return z * (1 - jauh) + buram(z, 9 * s) * jauh      # tengah tajam, atas dan bawah lembut
else:
    s = U / 1080; TEGAK = H > W; lw = W * (.86 if TEGAK else .52); lh = lw * .6; lx, ly = (W - lw) / 2, H * (.3 if TEGAK else .05)
    kepala = Image.new('L', (W, H)); d = ImageDraw.Draw(kepala); baris = [(ly + lh * 1.34, .062, 8, 0), (ly + lh * 1.62, .088, 6, .5), (ly + lh * 2.02, .13, 4, .1)] if TEGAK else [(H * .69, .058, 13, 0), (H * .82, .085, 10, .5), (H * .98, .125, 7, .1)]; tepi = np.zeros((H, W), np.float32)
    for k, (by, rj, jml, geser) in enumerate(baris):
        lapis = Image.new('L', (W, H)); e = ImageDraw.Draw(lapis)
        for j in range(-1, jml + 1):
            x = W * (j + .5 + geser * .5 + rng.uniform(-.12, .12)) / jml; rr = U * rj * rng.uniform(.9, 1.06); y = by + rng.uniform(-.15, .15) * rr; e.ellipse((x - rr * .78, y - rr, x + rr * .78, y + rr), fill=255); e.rounded_rectangle((x - rr * 1.75, y + rr * .95, x + rr * 1.75, H + 4 * rr), int(rr * .8), fill=255); e.rectangle((x - rr * .4, y + rr * .5, x + rr * .4, y + rr * 1.4), fill=255)
        m = np.asarray(lapis.filter(ImageFilter.GaussianBlur(1 + k * 2.2 * s)), np.float32) / 255; atas = np.clip(m - np.roll(m, int(7 * s) + 1, 0), 0, 1); tepi = tepi * (1 - m) + atas * (.75 - .2 * k); kepala = Image.fromarray((255 * np.maximum(np.asarray(kepala, np.float32) / 255, m)).astype(np.uint8))
    kepala = np.asarray(kepala, np.float32)[..., None] / 255; tepi = tepi[..., None]; f = ImageFont.truetype(ANTON, int(lh * .62)); SUPER = 2
    def bingkai(t):
        angka = 3 - int(t / lama * 3); putar = (t / lama * 3) % 1; L = Image.new('RGB', (int(lw * SUPER), int(lh * SUPER)), (236, 222, 196)); d = ImageDraw.Draw(L); mx, my = L.width / 2, L.height / 2; R = L.width
        d.pieslice((mx - R, my - R, mx + R, my + R), -90, -90 + 360 * putar, fill=(198, 178, 146)); d.line((0, my, L.width, my), fill=(70, 56, 44), width=5); d.line((mx, 0, mx, L.height), fill=(70, 56, 44), width=5)
        for k in (.43, .37): d.ellipse((mx - L.height * k, my - L.height * k, mx + L.height * k, my + L.height * k), outline=(60, 46, 36), width=8)
        d.text((mx, my), str(max(1, angka)), font=ImageFont.truetype(ANTON, int(lh * .56 * SUPER)), fill=(30, 22, 18), anchor='mm'); L = L.resize((int(lw), int(lh)), Image.LANCZOS)
        dasar = Image.new('RGB', (W, H)); dasar.paste(L, (int(lx), int(ly))); z = np.asarray(dasar, np.float32); kedip = 1 + .05 * np.sin(t * 41) + .03 * np.sin(t * 67)
        ruang = buram(z, 150 * s) * .6 + buram(z, 45 * s) * .3 + np.array([9, 7, 7], np.float32); z = np.maximum(z * .97, ruang) * kedip
        return z * (1 - kepala) + kepala * np.array([5, 4, 5], np.float32) + tepi * np.array([255, 214, 160], np.float32) * kedip * .7

tulis = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', hasil], stdin=subprocess.PIPE)
for k in range(round(lama * FPS)): tulis.stdin.write(np.clip(bingkai(k / FPS) + BUTIR[k % 4], 0, 255).astype(np.uint8).tobytes())
tulis.stdin.close()
if tulis.wait(): sys.exit('Gagal menulis b-roll')
print(f'Jadi: {hasil} ({lama} detik)')
