"""Seragam tokoh Rocketbox jadi seragam karangan: bendera, nama, dan lambang satuan dihapus, warnanya jadi loreng hijau. Sekali saja, dipanggil pasang-3d.sh."""
import glob, os
import cv2, numpy as np

D = os.path.expanduser('~/.cache/clippo/orang3d/ms/orang/')
TEMPEL = {'Military_Female_01': [(262, 1075, 430, 1282), (1628, 1072, 1780, 1306)],
          'Military_Male_02': [(262, 1074, 424, 1282), (1630, 1074, 1774, 1306), (813, 1112, 915, 1160), (998, 1196, 1070, 1274)],
          'Military_Male_03': [(240, 1012, 448, 1220), (1594, 1016, 1790, 1220)],
          'Military_Male_05': [(268, 1034, 424, 1264), (1610, 1026, 1790, 1264), (809, 1112, 934, 1162), (1094, 1104, 1246, 1166), (994, 1194, 1064, 1274)]}


def tutup(g, kotak, asal=(170, 560), ikut=True):      # isi dengan loreng polos dari paha, terangnya mengikuti sekeliling
    for i, (x0, y0, x1, y1) in enumerate(kotak):
        w, h = x1 - x0, y1 - y0; a, b = asal[0] + 31 * i, asal[1]; s = g[b:b + h, a:a + w].astype(np.float32); tepi = np.concatenate([g[y0 - 12:y0, x0:x1].reshape(-1, 3), g[y1:y1 + 12, x0:x1].reshape(-1, 3), g[y0:y1, x0 - 12:x0].reshape(-1, 3), g[y0:y1, x1:x1 + 12].reshape(-1, 3)]).astype(np.float32)
        s = np.clip(s - (s.mean((0, 1)) - tepi.mean(0) if ikut else 0), 0, 255); m = np.zeros((h, w), np.float32); m[6:-6, 6:-6] = 1; m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]; g[y0:y1, x0:x1] = (s * m + g[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
    return g


for n, k in TEMPEL.items():
    if os.path.exists(D + n + '/karangan'): continue
    for f in glob.glob(f'{D}{n}/*body_color*') + glob.glob(f'{D}{n}/*body_normal*'): cv2.imwrite(f, tutup(cv2.imread(f), k), [cv2.IMWRITE_JPEG_QUALITY, 95])
    for f in glob.glob(f'{D}{n}/*head_color_acu*'): cv2.imwrite(f, tutup(cv2.imread(f), [(1690, 1166, 2046, 1250)], (640, 1290), False), [cv2.IMWRITE_JPEG_QUALITY, 95])      # nama di topi
    for f in [x for x in glob.glob(f'{D}{n}/*_color*') if 'pistol' not in x]:
        g = cv2.imread(f).astype(np.float32) / 255; h = cv2.cvtColor(g, cv2.COLOR_BGR2HSV); H, S = h[..., 0], h[..., 1]; kain = np.clip((.34 - S) / .08, 0, 1) * np.clip((h[..., 2] - .1) / .08, 0, 1); kain[(H < 55) & (S > .15) | (H < 28) & (S > .08)] = 0
        if 'head' in f:      # wajah, gigi, dan mata tidak ikut diwarnai
            y, x = np.mgrid[0:g.shape[0], 0:g.shape[1]] / g.shape[0]; kain[(y < .46) | (y < .60) & (x > .14) & (x < .76) | (x < .13) & (y > .62) | (x < .28) & (y > .72) | (x < .345) & (y > .83)] = 0
        kain = cv2.GaussianBlur(kain, (0, 0), 1.5)[..., None]; t = g @ np.float32([.114, .587, .299]); loreng = t[..., None] * np.float32([.56, .86, .80]); cv2.imwrite(f, np.clip((g * (1 - kain) + loreng * kain) * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    open(D + n + '/karangan', 'w').write('bendera, nama, lambang dihapus\n'); print(n, 'selesai')
