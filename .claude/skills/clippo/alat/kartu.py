"""Tulisan dan kartu bergerak gaya HyperFrames, dibuat dari isian. Dipanggil naskah.py, jarang dijalankan sendiri.

  PYTHON kartu.py ISIAN60.json FOLDER PROYEK LAMA      -> PROYEK/index.html. LAMA = panjang video dasar (detik)

Isian "kartu": [{"dari", "sampai", "jenis": "pilihan"|"batang", "isi": [{"nama", "kata", "ikon"}]}], 1 sampai 3 isi.
"kata" = kata yang diucapkan di antara "dari" dan "sampai". Di saat itu isinya menyala (pilihan) atau tumbuh (batang).
"""
import html, json, os, re, sys
from PIL import ImageFont

Y, UK, YK, UKK, LEBAR, HOOK, YS = 1340, 66, 1138, 60, 790, 3., 1396      # tinggi dan besar huruf: subtitle biasa, subtitle di dalam kartu
EKOR = .04                                                        # semua tulisan habis sedikit sebelum layar hitam
IKON = {
    'film': '<path d="M22 44h56v32a6 6 0 0 1-6 6H28a6 6 0 0 1-6-6z"/><path d="M20 30l55-13 3.4 13.5-55 13z"/><path class="grs" d="M33 27l9 10M50 23l9 10M67 19l9 10"/>',
    'mik': '<rect x="37" y="15" width="26" height="44" rx="13"/><path class="ln" d="M27 47v3a23 23 0 0 0 46 0v-3M50 73v13M36 86h28"/>',
    'orang': '<circle cx="50" cy="32" r="17"/><path d="M18 84c0-20 14-30 32-30s32 10 32 30z"/>',
    'hp': '<rect x="29" y="12" width="42" height="76" rx="9"/><path class="grs" d="M36 24h28v46H36z"/><circle class="lub" cx="50" cy="79" r="3.5"/>',
    'uang': '<rect x="12" y="28" width="76" height="44" rx="7"/><circle class="lub" cx="50" cy="50" r="12"/><circle class="lub" cx="24" cy="50" r="4"/><circle class="lub" cx="76" cy="50" r="4"/>',
    'jam': '<circle cx="50" cy="50" r="36"/><path class="grs" d="M50 28v23l15 10"/>',
    'kerja': '<path class="ln" d="M38 30v-9h24v9"/><rect x="14" y="30" width="72" height="50" rx="8"/><path class="grs" d="M14 54h72"/>',
    'ide': '<path d="M50 12a27 27 0 0 0-15 49.500V68h30v-6.500A27 27 0 0 0 50 12z"/><path class="ln" d="M38 78h24M43 88h14"/>',
    'play': '<rect x="12" y="24" width="76" height="52" rx="14"/><path class="lub" d="M42 37l24 13-24 13z"/>',
    'akar': '<path class="ln tebal" d="M50 14v34M50 48C46 62 32 62 22 82M50 48C54 62 68 62 78 82M50 46v42"/><path class="ln" d="M14 44h24M62 44h24M35 65l-17 1M65 65l17 1"/>',
    'dahan': '<path class="ln tebal" d="M50 90V38M50 66C40 58 28 56 20 40M50 56C62 50 72 46 80 28"/><path class="ln" d="M50 40L38 16M50 40l10-26M31 55l-15 5M69 45l16 4"/>',
    'batang': '<path d="M36 12h28c-3 24-3 44 8 76H28c11-32 11-52 8-76z"/><path class="grs" d="M46 26v18M55 38v22M45 56v20"/>',
    'daun': '<path d="M18 82C14 40 42 16 84 16c2 44-22 70-66 66z"/><path class="grs" d="M26 74L66 34M44 56V38M54 46h16"/>',
    'centang': '<path class="ln tebal" d="M22 52l19 19 38-42"/>',
    'silang': '<path class="ln tebal" d="M28 28l44 44M72 28L28 72"/>',
}
_f = {}
def lebar(t, uk):
    if uk not in _f: _f[uk] = ImageFont.truetype(os.path.expanduser('~/.cache/clippo/PlusJakarta.ttf'), uk); _f[uk].set_variation_by_axes([800])
    return _f[uk].getlength(t)
muat_hook = lambda h: min(1, 978 / max([lebar(h[-1], 68) + 52] + [lebar(x, 70) for x in h[:-1]]))       # hook yang sedikit kepanjangan hurufnya dikecilkan, paling banyak 12%
polos = lambda x: re.sub(r'[^0-9a-z-]', '', str(x).lower())
sela = lambda uk: 1.55 * (lebar('n n', uk) - lebar('nn', uk))
panjang = lambda ws, uk: sum(lebar(w[2].strip('.,…"'), uk) for w in ws) + sela(uk) * (len(ws) - 1)


def letak(C):       # "sub_y" 1340 sampai 1420: subtitle bertumpuk turun, untuk wajah dekat yang dagunya rendah
    global Y, YS
    Y = C.get('sub_y', 1340) if C.get('susun') else 1340; YS = Y + 56


def kata_isian(C, folder):      # [mulai, selesai, kata] dalam detik video jadi, ejaan sudah dibetulkan
    letak(C); m0 = C.get('mulai', 0); k = C.get('kata', []); k = json.load(open(os.path.join(folder, k), encoding='utf-8')) if isinstance(k, str) else k; g = {a.lower(): b for a, b in C.get('ganti_kata', {}).items()}
    return [[max(0, a - m0), b - m0, g.get(x.strip('.,!?…"').lower(), x)] for a, b, x in sorted(k) if m0 - .05 <= a < (C.get('selesai') or 1e9) and g.get(x.strip('.,!?…"').lower(), x)]


def tumpuk(C, folder, T):
    """Subtitle bertumpuk: kecil, BESAR, kecil. "susun": [["kecil di atas", "BESAR", "kecil di bawah"], ...] berurutan, semua kata yang diucapkan harus masuk.
    "=Nama" di baris atas = keterangan yang menetap selama barisnya berganti, tidak perlu diucapkan lagi (nama barang di daftar)."""
    K = kata_isian(C, folder); habis = T - C.get('ekor', .5) - EKOR; n = 0; out = []
    for tiga in C['susun']:
        B = []
        for j, teks in enumerate(tiga):
            if teks.startswith('='):
                uk = 58
                while lebar(teks[1:], uk) > LEBAR: uk -= 2
                B.append(dict(j=j, uk=uk, tetap=True, kata=[(0, teks[1:])])); continue
            ws = teks.split()
            for w in ws:
                if n >= len(K) or polos(K[n][2]) != polos(w): sys.exit(f'susun: "{w}" tidak cocok dengan ucapan "{K[n][2] if n < len(K) else "(habis)"}"')
                n += 1
            if ws:
                uk = 124 if j == 1 else 58; isi = [w.upper() if j == 1 else w for w in ws]
                while sum(lebar(w.strip('.,'), uk) for w in isi) + sela(uk) * (len(isi) - 1) > LEBAR: uk -= 2
                B.append(dict(j=j, uk=uk, kata=[(K[n - len(ws) + i][0] - .04, w.strip('.,')) for i, w in enumerate(isi)]))
        ucap = [b for b in B if not b.get('tetap')]; out.append(dict(a=max(0, ucap[0]['kata'][0][0]), isi=B, u=K[n - 1][1], kata=K[n - sum(len(b['kata']) for b in ucap):n], kartu=None, tetap=next((b['kata'][0][1] for b in B if b.get('tetap')), None)))
    if n < len(K): sys.exit(f'susun: belum memuat "{" ".join(k[2] for k in K[n:])}"')
    for i, b in enumerate(out): b['z'] = min(habis, out[i + 1]['a'] if i + 1 < len(out) else habis, b['u'] + (1.2 if b['tetap'] and i + 1 < len(out) and out[i + 1]['tetap'] == b['tetap'] else .7))
    return out


def baris(C, folder, T):
    """Subtitle satu baris, 2 sampai 4 kata: putus di tanda baca, jeda, tepi kartu, dan kata besar. -> [{a, z, kata, kartu}]"""
    if C.get('susun'): return tumpuk(C, folder, T)
    m0 = C.get('mulai', 0); K = kata_isian(C, folder); B = [(b['dari'] - m0, b['sampai'] - m0) for b in C.get('besar', [])]; Q = [(q['dari'] - m0, q['sampai'] - m0) for q in C.get('kartu', [])]; habis = T - C.get('ekor', .5) - EKOR
    di = lambda a, R: next((n for n, (x, z) in enumerate(R) if x - .06 <= a < z - .06), None); kel = []
    for w in K:
        if di(w[0], B) is not None: kel.append(None); continue
        kini = di(w[0], Q); lalu = kel[-1] if kel else None
        if not lalu or kini != lalu[1] or w[0] - lalu[0][-1][1] > .5 or re.search(r'[.!?…,]"?$', lalu[0][-1][2]): kel.append(([], kini))
        kel[-1][0].append(w)
    out = []
    for g in kel:
        if g is None: continue
        ws, q = g; uk = UKK if q is not None else UK; n = len(ws); beres = [(0, 0, [])] + [None] * n
        for j in range(1, n + 1):           # pembagian yang barisnya paling sedikit, lalu paling rata
            for i in range(max(0, j - 4), j):
                p = panjang(ws[i:j], uk)
                if beres[i] and (p <= LEBAR * (.9 if j - i < 4 else .75) or j - i == 1):
                    pendek = 9 if n > 1 and ws[j - 1][1] - ws[i][0] < .3 else 0; c = (beres[i][0] + 1 + pendek, beres[i][1] + p * p, beres[i][2] + [(i, j)])
                    if beres[j] is None or c[:2] < beres[j][:2]: beres[j] = c
        out += [dict(kata=ws[i:j], kartu=q) for i, j in beres[n][2]]
    for j, f in enumerate(out):
        f['a'] = 0. if j == 0 and f['kata'][0][0] < .35 else max(0, f['kata'][0][0] - .05)
        if j: out[j - 1]['z'] = f['a']
    for j, f in enumerate(out):
        u = f['kata'][-1][1]; z = f.get('z', habis); f['z'] = min(z, habis, u + .35 if z - u > .45 else z)
        if f['kartu'] is not None: f['z'] = min(f['z'], Q[f['kartu']][1] - .14)      # kartunya pudar bersama, tulisannya duluan
        for a, z in B:
            if f['a'] < a < f['z']: f['z'] = a
    return out


def besar(C, folder):       # kata besar: satu atau dua baris di dalam kartu gelap, muka orangnya tetap kelihatan
    m0 = C.get('mulai', 0); K = kata_isian(C, folder); out = []
    for b in C.get('besar', []):
        a, z = b['dari'] - m0, b['sampai'] - m0; ws = b['teks'].split(); uk = 140
        while max(lebar(w, uk) for w in ws) > LEBAR - 40: uk -= 2
        R = [[]]
        for w in ws:
            if R[-1] and lebar(' '.join(R[-1] + [w]), uk) > LEBAR - 40: R.append([])
            R[-1].append(w)
        if len(R) > 2: sys.exit(f'Kata besar "{b["teks"]}" lebih dari dua baris. Pendekkan')
        ucap = [w for w in K if a - .06 <= w[0] < z - .06]; n = 0; isi = []
        for r in R:
            t = ucap[min(len(ucap) - 1, round(n * len(ucap) / len(ws)))][0] if ucap else a; isi.append((max(a + .04, t - .05), ' '.join(r))); n += len(r)
        out.append(dict(a=a, z=z, uk=uk, isi=isi))
    return out


def periksa_kartu(C, folder):       # -> daftar masalah
    m0 = C.get('mulai', 0); K = kata_isian(C, folder); salah = []; lalu = -9
    for q in sorted(C.get('kartu', []), key=lambda q: q['dari']):
        a, z = q['dari'] - m0, q['sampai'] - m0; nama = f"kartu {q['dari']:g}"; isi = q.get('isi', [])
        if q.get('jenis') not in ('pilihan', 'batang'): salah.append(f'{nama}: jenis harus pilihan atau batang')
        if not 1 <= len(isi) <= 3: salah.append(f'{nama}: isinya 1 sampai 3')
        if z - a < 1.6: salah.append(f'{nama}: cuma {z - a:.1f} detik, minimal 1,6')
        if a < lalu + .1: salah.append(f'{nama}: menabrak kartu sebelumnya')
        lalu = z
        if any(b['dari'] - m0 < z and b['sampai'] - m0 > a for b in C.get('besar', [])): salah.append(f'{nama}: menabrak kata besar')
        for i in isi:
            if not any(polos(w[2]) == polos(i.get('kata', '')) and a - .06 <= w[0] < z for w in K): salah.append(f"{nama}: kata \"{i.get('kata', '')}\" tidak diucapkan di situ")
            if q.get('jenis') == 'pilihan' and i.get('ikon') not in IKON: salah.append(f"{nama}: ikon \"{i.get('ikon')}\" tidak ada. Pilih: {', '.join(IKON)}")
            if lebar(i.get('nama', ''), 38) > (330 if len(isi) < 3 else 236): salah.append(f"{nama}: nama \"{i.get('nama')}\" kepanjangan")
    if C.get('susun') and (C.get('besar') or C.get('kartu')): salah.append('"susun" tidak bisa bersama "besar" atau "kartu"')
    if not 1340 <= C.get('sub_y', 1340) <= (1420 if C.get('susun') else 1340): salah.append('sub_y harus 1340 untuk gaya kartu. Dengan "susun" boleh sampai 1420')
    for k in ('punya_subtitle', 'banding', 'label', 'ajakan'):
        if C.get(k): salah.append(f'"{k}" belum bisa bersama gaya kartu. Hapus "{k}", atau hapus "kartu" dan pakai rakit.py')
    if C.get('angka'): salah.append('"angka" belum bisa dipakai bersama kartu. Tulis angkanya di "besar"')
    if C.get('hook') and (not 1 <= len(C['hook']) <= 4 or muat_hook(C["hook"]) < .88): salah.append('hook: 3 atau 4 baris pendek (paling banyak 4), dan muat di layar')
    return salah


GAYA = '''@font-face{font-family:"Jakarta";src:url("assets/fonts/PlusJakarta.ttf");font-weight:200 800}
*{margin:0;padding:0;box-sizing:border-box} html,body{width:1080px;height:1920px;overflow:hidden;background:#000}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Jakarta";font-weight:800}
#dasar{position:absolute;inset:0;width:1080px;height:1920px}
.fr{position:absolute;left:0;width:1080px;z-index:3} .dik{z-index:6} .isi,.pu,.ge{position:absolute;inset:0;width:1080px} .fr span{position:absolute;top:0;white-space:pre}
.pu{color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6)} .dik .pu{text-shadow:none}
.st{position:absolute;top:0;left:0;height:100%;width:var(--w);transform:translateX(var(--x));overflow:hidden;background:#d6ff3a;border-radius:16px}
.ge{color:#0d100a;right:auto;transform:translateX(calc(-1*var(--x)))} .nyata .st{border-radius:34px}
.glap{position:absolute;left:0;top:1080px;width:1080px;height:520px;z-index:2} .glap i{position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse 62% 50% at 50% 50%,rgba(0,0,0,.62),rgba(0,0,0,.38) 45%,rgba(0,0,0,0) 100%)}
.gatas{position:absolute;left:0;top:0;width:1080px;height:760px;z-index:3} .gatas i{position:absolute;inset:0;opacity:0;background:linear-gradient(to bottom,rgba(0,0,0,.62),rgba(0,0,0,.58) 55%,rgba(0,0,0,0))}
.tm{position:absolute;inset:0;z-index:3} .tm span{position:absolute;white-space:pre;transform-origin:50% 60%} .tk{color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.6),0 1px 3px rgba(0,0,0,.65)} .tb{color:#d6ff3a;text-shadow:0 6px 26px rgba(0,0,0,.6),0 2px 5px rgba(0,0,0,.6)}
.pc{position:absolute;left:0;top:HOOKYpx;width:1080px;z-index:4} #hook{position:absolute;left:0;top:HOOKYpx;width:1080px;z-index:4} #hookb,#pcb{display:flex;flex-direction:column;align-items:center;gap:6px}
.h1{height:82px;line-height:82px;font-size:70px;color:#fff;white-space:nowrap;text-shadow:0 4px 16px rgba(0,0,0,.6),0 1px 3px rgba(0,0,0,.7)}
.h2{position:relative;overflow:hidden;height:92px;line-height:90px;font-size:68px;color:#0d100a;background:#d6ff3a;border-radius:18px;padding:0 26px;white-space:nowrap}
.kilau{position:absolute;top:-20%;left:-240px;height:140%;width:150px;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.7),rgba(255,255,255,0))}
.kartu{position:absolute;left:130px;top:1066px;width:820px;height:430px;z-index:5} .ky{filter:drop-shadow(0 14px 26px rgba(0,0,0,.45))}
.ki{--a:222px;--b:110px;--c:120px;position:relative;width:820px;height:430px;background:#10130c;clip-path:inset(var(--a) var(--b) var(--c) var(--b) round 44px)}
.pnl{position:absolute;inset:0;z-index:4} .pn{--a:1266px;--b:330px;--c:580px;--r:44px;position:absolute;inset:0;background:#10130c;clip-path:inset(var(--a) var(--b) var(--c) var(--b) round var(--r))}
.o{position:absolute;top:150px;text-align:center} .b{position:relative;margin:0 auto;width:164px;height:164px;border-radius:44px;background:#2a2f22;--h:#8d957d;--l:#2a2f22}
.b svg{position:absolute;inset:22px;width:120px;height:120px;fill:var(--h)} .b .ln{fill:none;stroke:var(--h);stroke-width:8;stroke-linecap:round;stroke-linejoin:round} .b .tebal{stroke-width:14} .b .grs{fill:none;stroke:var(--l);stroke-width:6;stroke-linecap:round} .b .lub{fill:var(--l)}
.ny{position:absolute;inset:0;border-radius:44px;background:#d6ff3a;opacity:0;--h:#0d100a;--l:#d6ff3a} .nm{margin-top:18px;font-size:38px;line-height:50px;color:#fff;white-space:nowrap}
.gr{position:relative;margin:0 auto;width:236px;height:166px;border-bottom:4px solid #3a4030} .bt{position:absolute;bottom:0;width:30px;border-radius:9px 9px 0 0;background:#d6ff3a;transform-origin:50% 100%}'''


def halaman(C, folder, T):
    m0 = C.get('mulai', 0); H, J = [], []; e = html.escape; K = kata_isian(C, folder)
    def tulis(ws, S, y, uk, a, z, id, kls='', masuk=True):      # huruf putih di bawah, salinan gelap di dalam stabilo yang meluncur dari kata ke kata
        sp = sela(uk); L = [lebar(w, uk) for w in ws]; x = 540 - (sum(L) + sp * (len(ws) - 1)) / 2; X = []
        for l in L: X.append(x); x += l + sp
        h = round(uk * 1.36); pad = round(uk * .17); s = ''.join(f'<span style="left:{q:.1f}px">{e(w)}</span>' for q, w in zip(X, ws))
        H.append(f'<div id="{id}" class="clip fr {kls}" data-start="{a:.3f}" data-duration="{z - a:.3f}" data-track-index="{5 if kls else 4}" style="top:{y - h // 2}px;height:{h}px;font-size:{uk}px;line-height:{h}px"><div class="isi" id="{id}i"><div class="pu">{s}</div><div class="st" id="{id}s" style="--x:{X[0] - pad:.1f}px;--w:{0 if masuk else L[0] + 2 * pad:.1f}px"><div class="ge">{s}</div></div></div></div>')
        if masuk: J.append(f"tl.fromTo('#{id}i',{{opacity:0,y:14}},{{opacity:1,y:0,duration:.16,ease:'power2.out'}},{a:.3f});")
        for j, (q, l) in enumerate(zip(X, L)):
            t = max(a, S[j]); d = max(.04, min(.17, S[j + 1] - t - .004)) if j + 1 < len(S) else .17
            if j or masuk: J.append(f"tl.to('#{id}s',{{'--x':'{q - pad:.1f}px','--w':'{l + 2 * pad:.1f}px',duration:{d:.3f},ease:'power2.inOut'}},{t:.3f});")
        J.append(f"tl.to('#{id}i',{{opacity:0,duration:.09,ease:'power1.in'}},{z - .09:.3f});")
    TP = tumpuk(C, folder, T) if C.get('susun') else []
    for n, b in enumerate(TP):       # kecil, BESAR, kecil. Yang besar selalu di tinggi yang sama
        s = ''; tt = b['tetap']; lanjut = bool(tt) and n and TP[n - 1]['tetap'] == tt; terus = bool(tt) and n + 1 < len(TP) and TP[n + 1]['tetap'] == tt; tb = 124 if tt else next((q['uk'] for q in b['isi'] if q['j'] == 1), 100)
        for q in b['isi']:
            sp = sela(q['uk']); L = [lebar(w, q['uk']) for _, w in q['kata']]; x = 540 - (sum(L) + sp * (len(L) - 1)) / 2; y = YS + (0 if q['j'] == 1 else (q['j'] - 1) * (tb * .5 + 47)); h = round(q['uk'] * 1.3)
            for i, ((t, w), l) in enumerate(zip(q['kata'], L)):
                d = f"t{n}{q['j']}{i}"; diam = q.get('tetap') and lanjut; s += f'<span id="{d}" class="{"tb" if q["j"] == 1 else "tk"}" style="left:{x:.1f}px;top:{y - h / 2:.1f}px;height:{h}px;line-height:{h}px;font-size:{q["uk"]}px">{e(w)}</span>'; x += l + sp
                if terus and not q.get('tetap'): J.append(f"tl.to('#{d}',{{opacity:0,duration:.09,ease:'power1.in'}},{b['z'] - .09:.3f});")
                if not diam: J.append(f"tl.fromTo('#{d}',{{opacity:0,{'scale:.78' if q['j'] == 1 else 'y:12'}}},{{opacity:1,{'scale:1' if q['j'] == 1 else 'y:0'},duration:{.26 if q['j'] == 1 else .16},ease:'{'back.out(1.7)' if q['j'] == 1 else 'power2.out'}'}},{max(b['a'], t):.3f});")
        H.append(f'<div class="clip tm" data-start="{b["a"]:.3f}" data-duration="{b["z"] - b["a"]:.3f}" data-track-index="4"><div id="tm{n}">{s}</div></div>'); J.append('' if terus else f"tl.to('#tm{n}',{{opacity:0,duration:.09,ease:'power1.in'}},{b['z'] - .09:.3f});")
    if C.get('pancing'):       # ajakan penasaran di detik-detik terakhir, di tempat hook
        a = C['pancing']['dari'] - m0; z = T - C.get('ekor', .5) - EKOR; t1, t2 = C['pancing']['teks']
        H.append(f'<div class="clip pc" data-start="{a:.3f}" data-duration="{z - a:.3f}" data-track-index="9"><div id="pcb"><div class="h1">{e(t1)}</div><div class="h2">{e(t2)}</div></div></div>'); J.append(f"tl.fromTo('#pcb',{{opacity:0,y:26}},{{opacity:1,y:0,duration:.35,ease:'power3.out'}},{a:.3f}); tl.to('#pcb',{{opacity:0,duration:.1,ease:'power1.in'}},{z - .1:.3f});")
    for n, f in enumerate([] if C.get('susun') else baris(C, folder, T)):
        dalam = f['kartu'] is not None; tulis([w[2].strip('.,…"') for w in f['kata']], [w[0] - .05 for w in f['kata']], YK if dalam else Y, UKK if dalam else UK, f['a'], f['z'], f's{n}', 'dik' if dalam else '', not (n == 0 and f['a'] == 0))
    for n, b in enumerate(besar(C, folder)):
        h = round(b['uk'] * 1.36); m = len(b['isi']); th = m * h + (m - 1) * 8; ya = 1285 - th // 2; atas, bawah = ya - 40, 1920 - (ya + th + 40); mulai = max(0, b['a'] - .1)
        H.append(f'<div class="clip pnl" id="p{n}" data-start="{mulai:.3f}" data-duration="{b["z"] - mulai + .22:.3f}" data-track-index="7"><div class="pn" id="p{n}n"></div></div>'); kecil = "'--a':'1266px','--b':'330px','--c':'580px','--r':'44px'"
        J.append(f"tl.fromTo('#p{n}n',{{opacity:0}},{{opacity:1,duration:.08,ease:'none'}},{mulai:.3f}); tl.fromTo('#p{n}n',{{{kecil}}},{{'--a':'{atas}px','--b':'110px','--c':'{bawah}px','--r':'56px',duration:.28,ease:'power3.inOut'}},{mulai:.3f}); tl.to('#p{n}n',{{{kecil},duration:.3,ease:'power3.inOut'}},{b['z'] - .14:.3f}); tl.to('#p{n}n',{{opacity:0,duration:.08,ease:'none'}},{b['z'] + .12:.3f});")
        for j, (t, teks) in enumerate(b['isi']): tulis([teks], [t], ya + h // 2 + j * (h + 8), b['uk'], t, b['z'], f'g{n}{j}', 'dik nyata')
    for n, q in enumerate(sorted(C.get('kartu', []), key=lambda q: q['dari'])):
        a, z = q['dari'] - m0, q['sampai'] - m0; isi = q['isi']; m = len(isi); lb = 300 if m < 3 else 250; x0 = {1: [260], 2: [84, 436], 3: [20, 285, 550]}[m]; s = ''
        J.append(f"buka({n},{a:.3f}); tutup({n},{z:.3f});")
        for j, i in enumerate(isi):
            d = f'k{n}{j}'; t = next(w[0] for w in K if polos(w[2]) == polos(i['kata']) and a - .06 <= w[0] < z) - .03; t = max(t, a + .3); J.append(f"naik('#{d}',{a + .26 + .12 * j:.3f});")
            if q['jenis'] == 'pilihan': g = f'<svg viewBox="0 0 100 100">{IKON[i["ikon"]]}</svg>'; dlm = f'<div class="b" id="{d}b">{g}<div class="ny" id="{d}n">{g}</div></div>'; J.append(f"nyala('{d}',{t:.3f});")
            else: dlm = '<div class="gr">' + ''.join(f'<i class="bt" id="{d}t{v}" style="left:{16 + v * 42}px;height:{h}px"></i>' for v, h in enumerate((34, 58, 86, 120, 160))) + '</div>'; J.append(f"tumbuh('{d}',{a + .37:.3f},{t:.3f});")
            s += f'<div class="o" id="{d}" style="left:{x0[j]}px;width:{lb}px">{dlm}<div class="nm">{e(i["nama"])}</div></div>'
        H.append(f'<div id="kt{n}" class="clip kartu" data-start="{a:.3f}" data-duration="{z - a:.3f}" data-track-index="3"><div class="ky" id="y{n}"><div class="ki" id="i{n}">{s}</div></div></div>')
    for n, b in enumerate(x for x in C.get('broll', []) if x.get('bentuk', 'penuh') == 'penuh'):       # b-roll terang: bayangan tipis di belakang subtitle
        a, z = b['dari'] - m0, b['sampai'] - m0; H.append(f'<div class="clip glap" data-start="{a:.3f}" data-duration="{z - a:.3f}" data-track-index="8"><i id="gl{n}"></i></div>'); J.append(f"tl.to('#gl{n}',{{opacity:1,duration:.2,ease:'none'}},{a + .04:.3f}); tl.to('#gl{n}',{{opacity:0,duration:.2,ease:'none'}},{z - .24:.3f});")
    for n, b in enumerate(x for x in C.get('broll', []) if C.get('hook') and x.get('bentuk', 'penuh') == 'penuh' and x['dari'] - m0 < HOOK - .3):       # b-roll terang di belakang hook: bayangan tipis di atas, ikut hilang bersama hook
        a, z = max(0, b['dari'] - m0), min(b['sampai'] - m0, HOOK); H.append(f'<div class="clip gatas" data-start="{a:.3f}" data-duration="{z - a:.3f}" data-track-index="10"><i id="ga{n}"></i></div>'); J.append(f"tl.to('#ga{n}',{{opacity:1,duration:.2,ease:'none'}},{a + .04:.3f}); tl.to('#ga{n}',{{opacity:0,duration:.25,ease:'none'}},{z - .26:.3f});")
    if C.get('hook'):
        H.append(f'<div id="hook" class="clip" data-start="0" data-duration="{HOOK:g}" data-track-index="2"><div id="hookb">{"".join(f'<div class="h1" style="font-size:{70 * muat_hook(C["hook"]):.1f}px{";color:#d6ff3a" if len(C["hook"]) == 4 and n == 1 else ""}">{e(x)}</div>' for n, x in enumerate(C["hook"][:-1]))}<div class="h2" style="font-size:{68 * muat_hook(C["hook"]):.1f}px">{e(C["hook"][-1])}<i class="kilau" id="kil"></i></div></div></div>')
        J.append("gsap.set('#kil',{skewX:-18}); tl.fromTo('#kil',{x:0},{x:1250,duration:1.1,ease:'sine.inOut'},.3); tl.to('#hookb',{opacity:0,y:-18,filter:'blur(8px)',duration:.25,ease:'power2.in'},%.2f);" % (HOOK - .26))
    alat = '''const buka=(k,t)=>{tl.fromTo('#i'+k,{'--a':'222px','--b':'110px','--c':'120px'},{'--a':'0px','--b':'0px','--c':'0px',duration:.5,ease:'power3.inOut'},t);tl.fromTo('#y'+k,{opacity:0},{opacity:1,duration:.14,ease:'none'},t);};
const tutup=(k,t)=>tl.to('#y'+k,{opacity:0,y:20,filter:'drop-shadow(0 14px 26px rgba(0,0,0,.45)) blur(8px)',duration:.24,ease:'power2.in'},t-.24);
const naik=(q,t)=>tl.fromTo(q,{opacity:0,y:26},{opacity:.5,y:0,duration:.4,ease:'power3.out'},t);
const terang=(q,t)=>tl.to(q,{opacity:1,duration:.25,ease:'none',overwrite:'auto'},t);
const nyala=(d,t)=>{terang('#'+d,t);tl.to('#'+d+'n',{opacity:1,duration:.25,ease:'none'},t);tl.to('#'+d+'b',{scale:1.1,duration:.4,ease:'back.out(1.8)'},t);};
const tumbuh=(d,a,t)=>{terang('#'+d,t);for(let j=0;j<5;j++){const q='#'+d+'t'+j;tl.fromTo(q,{scaleY:.06},{scaleY:.3,duration:Math.min(.5,Math.max(.1,t-a-.2)),ease:'power2.out'},a+j*.04);tl.to(q,{scaleY:1,duration:.6,ease:'power3.out'},t+.05+j*.08);}};'''
    return f'''<!doctype html>
<html lang="id"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/><script src="assets/gsap.min.js"></script><style>{GAYA.replace('HOOKY', str(round(C.get('hook_y', 365) - 103)))}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
<video id="dasar" class="clip" src="assets/dasar.mp4" muted playsinline data-start="0" data-duration="{T}" data-track-index="0"></video>
<audio id="suara" src="assets/suara.wav" data-start="0" data-duration="{T}" data-track-index="1"></audio>
{chr(10).join(H)}
</div><script>
window.__timelines=window.__timelines||{{}}; const tl=gsap.timeline({{paused:true}});
{alat}
{chr(10).join(J)}
window.__timelines["main"]=tl; tl.seek(0);
</script></body></html>'''


if __name__ == '__main__':
    if len(sys.argv) < 5: sys.exit(__doc__)
    C = json.load(open(sys.argv[1], encoding='utf-8')); salah = periksa_kartu(C, sys.argv[2])
    if salah: sys.exit('\n'.join(salah))
    open(os.path.join(sys.argv[3], 'index.html'), 'w', encoding='utf-8').write(halaman(C, sys.argv[2], float(sys.argv[4]))); print('Kartu siap')
