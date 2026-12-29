"""Cek 2 detik pertama sebelum mengedit: langsung bicara, tanpa kalimat pengantar, dan inti hook cepat diucapkan.

  PYTHON pembuka.py ISIAN.json FOLDER
"""
import json, os, re, sys

DIAM, INTI, JANJI = .35, 1.5, 3      # bicara paling lambat detik 0,35; kata inti hook paling lambat detik 1,5; kata utama hook sebelum hook hilang di detik 3
PENGANTAR = ('jadi', 'nah', 'ya', 'iya', 'oke', 'eh', 'em', 'emm', 'eee', 'mungkin', 'sebenernya sih', 'kalau di', 'kalo di', 'kalau menurut', 'kalo menurut', 'menurut gue', 'menurut gua', 'menurut saya', 'halo', 'hai', 'hi guys', 'assalamualaikum')
UMUM = set('yang yg dan di ke dari ini itu buat untuk sama aja doang pas kalau kalo tapi malah bukannya ternyata pantes kenapa apa siapa curhatan sebenernya kita kamu lo gue gua aku dia mereka ada udah sudah belum gak nggak tidak bukan bisa mau lagi juga jadi masih cuma harus biar'.split())
bersih = lambda x: re.sub(r'[^0-9a-z ]', ' ', str(x).lower()).split()
akar = lambda x: re.sub(r'(nya|kan|in|an|lah|ku|mu)$', '', re.sub(r'^(meng|meny|mem|men|nge|ng|ber|di|ter)', '', x)) if len(x) > 5 else x


def pembuka(C, folder='.', kata=None):         # -> daftar (nama, lulus, keterangan, saran). kata: hasil Rakit._kata(), kosong = dibaca sendiri
    m0 = C.get('mulai', 0)
    if kata is None:
        k = C.get('kata', []); k = json.load(open(os.path.join(folder, k), encoding='utf-8')) if isinstance(k, str) else k; g = {a.lower(): b for a, b in C.get('ganti_kata', {}).items()}
        kata = [(a, b, g.get(x.strip('.,!?…"').lower(), x)) for a, b, x in sorted(k) if a >= m0 - .05]
    K = [(a - m0, w) for a, b, x in kata for w in bersih(x)]
    if not K: return []
    awal = ' '.join(w for _, w in K[:4]); buang = [p for p in PENGANTAR if (awal + ' ').startswith(p + ' ')]
    out = [('Langsung bicara', K[0][0] <= DIAM, f'kata pertama detik {max(0, K[0][0]):.2f}', f'geser "mulai" ke {m0 + K[0][0] - .08:.2f}'),
           ('Tanpa kalimat pengantar', not buang, f'dibuka "{awal}"', f'buang "{buang[0] if buang else ""}": geser "mulai" ke kalimat intinya, asal artinya tetap')]
    inti = bersih(C['hook_inti']) if C.get('hook_inti') else [w for w in bersih(' '.join(C.get('hook', []))) if w not in UMUM and len(w) > 2]
    if inti:
        kena = [(t, w) for t, w in K if akar(w) in {akar(x) for x in inti}]; t, w = kena[0] if kena else (None, '')
        out.append(('Inti hook cepat diucapkan', t is not None and t <= (2 if C.get('kalimat_utuh') else INTI), f'"{w}" di detik {max(0, t):.2f}' if kena else f'tidak ada yang mengucapkan: {", ".join(inti)}', 'mulai dari kalimat itu, atau ganti hook. Hook memakai kata lain yang artinya sama: isi "hook_inti" dengan kata yang memang diucapkan'))
    # kata utama = kata isi pertama di hook yang memang diucapkan di video. "hook_inti" tidak bisa menutupi janji yang baru ditepati di tengah video
    utama = next(((t, w) for h in bersih(' '.join(C.get('hook', []))) if h not in UMUM and len(h) > 2 for t, w in K if akar(w) == akar(h)), None)
    if utama:
        out.append(('Janji hook cepat ditepati', utama[0] <= JANJI, f'"{utama[1]}" baru diucapkan di detik {max(0, utama[0]):.2f}' if utama[0] > JANJI else f'"{utama[1]}" di detik {max(0, utama[0]):.2f}', 'mulai dari kalimat itu, atau ganti hook dengan isi 3 detik pertama'))
    return out


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    h = pembuka(json.load(open(sys.argv[1], encoding='utf-8')), sys.argv[2])
    for nama, ok, ket, saran in h: print(f"{'LULUS' if ok else 'GAGAL'}  {nama:<26} {ket}" + ('' if ok else f'   -> {saran}'))
    if not h: print('Isian belum punya "kata"')
    sys.exit(0 if h and all(x[1] for x in h) else 1)
