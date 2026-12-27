"""Efek pindah gambar dari GL Transitions (gratis, MIT). Dipakai rakit.py lewat isian "pindah".

  PYTHON pindah.py DARI.png KE.png HASIL.png NAMA [NAMA ...]     lihat efeknya dulu sebelum dipakai

Semua efek ada di ~/.cache/clippo/glt/transitions. Setelan tiap efek tertulis di barisan "uniform" dalam berkasnya.
"""
import os, re, sys
import cv2, numpy as np

RUMAH = os.path.expanduser('~/.cache/clippo/glt/transitions')
# mendorong, menyapu, atau menggoyang gambar ke samping: bos tidak mau
SAMPING = re.compile(r'slide|push|whip|wind|shake|leftright|swap|directional|parallax|conveyor|scroll|flutter|crosszoom|crosswarp|wipe(left|right)', re.I)


class Pindah:
    def __init__(s, w, h):
        import moderngl
        s.w, s.h = w, h; s.c = moderngl.create_context(standalone=True, backend='egl'); s.p = {}; s.tex = []
        s.v = s.c.buffer(np.float32([-1, -1, 1, -1, -1, 1, 1, 1]).tobytes()); s.fbo = s.c.framebuffer([s.c.texture((w, h), 3)])
        for i in (0, 1): t = s.c.texture((w, h), 3); t.repeat_x = t.repeat_y = False; t.use(i); s.tex.append(t)

    def siapkan(s, nama):
        f = f'{RUMAH}/{nama}.glsl'
        if not os.path.isfile(f): sys.exit(f'efek pindah "{nama}" tidak ada. Lihat daftar di {RUMAH}, atau jalankan pasang.sh dulu')
        isi = open(f, encoding='utf-8').read(); awal = re.findall(r'uniform\s+(\w+)\s+(\w+)\s*;[^\n]*?//\s*=\s*([^\n]+)', isi)
        p = s.c.program(vertex_shader='#version 330\nin vec2 q; out vec2 uv; void main(){uv=q*.5+.5; gl_Position=vec4(q,0.,1.);}', fragment_shader='#version 330\nin vec2 uv; out vec4 hasil; uniform sampler2D dari, ke; uniform float progress, ratio;\nvec4 getFromColor(vec2 p){return texture(dari,p);}\nvec4 getToColor(vec2 p){return texture(ke,p);}\n#line 1\n' + isi + '\nvoid main(){hasil=transition(uv);}')
        for jenis, n, nilai in awal:
            if n not in p: continue
            if jenis == 'bool': p[n].value = 'true' in nilai; continue
            v = [float(x) for x in re.findall(r'-?\d*\.?\d+(?:e-?\d+)?', re.sub(r'^\w*vec\d\s*\(', '(', nilai))]; m = int(jenis[-1]) if 'vec' in jenis else 1; v = (v * m)[:m] if len(v) == 1 else v[:m]
            p[n].value = (int(v[0]) if jenis == 'int' else v[0]) if m == 1 else tuple(v)
        for n, v in (('dari', 0), ('ke', 1), ('ratio', s.w / s.h)):
            if n in p: p[n].value = v
        s.p[nama] = p, s.c.vertex_array(p, s.v, 'q')

    def __call__(s, nama, dari, ke, maju, **atur):      # gambar BGR uint8 seukuran, maju 0 sampai 1
        if nama not in s.p: s.siapkan(nama)
        p, va = s.p[nama]
        for t, g in zip(s.tex, (dari, ke)): t.write(np.ascontiguousarray(g[::-1]).tobytes())
        for i, t in enumerate(s.tex): t.use(i)
        for n, v in {'progress': float(maju), **atur}.items():
            if n in p: p[n].value = tuple(v) if isinstance(v, list) else v
        s.fbo.use(); s.c.viewport = (0, 0, s.w, s.h); va.render(5); return np.frombuffer(s.fbo.read(components=3, alignment=1), np.uint8).reshape(s.h, s.w, 3)[::-1].copy()


if __name__ == '__main__':
    if len(sys.argv) < 5: sys.exit(__doc__)
    a, b = (cv2.imread(x) for x in sys.argv[1:3]); h, w = a.shape[:2]; b = cv2.resize(b, (w, h)); P = Pindah(w, h); L = []
    for n in sys.argv[4:]:
        g = np.hstack([cv2.resize(P(n, a, b, q), (180, round(180 * h / w)), interpolation=cv2.INTER_AREA) for q in (0, .15, .3, .45, .6, .75, .9, 1)]); cv2.putText(g, n + ('  (GESER KE SAMPING, jangan dipakai)' if SAMPING.search(n) else ''), (6, 22), 0, .6, (0, 0, 255), 2); L.append(g)
    cv2.imwrite(sys.argv[3], np.vstack(L)); print('Lihat dulu:', sys.argv[3])
