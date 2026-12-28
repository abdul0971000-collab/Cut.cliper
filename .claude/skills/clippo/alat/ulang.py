"""Bagian video YouTube yang paling sering diputar ulang penonton. Dipakai untuk memilih momen, sebelum memotong.

  ~/.cache/clippo/c/bin/python ulang.py LINK_YOUTUBE [LINK ...]

Membaca grafik "paling sering diputar ulang" milik YouTube lewat opensource-clipping (MIT, Muhammad Naufal Rizqullah). Videonya tidak diunduh.
Penonton masih sedikit = grafiknya belum ada. Belum terpasang: bash pasang-cocok.sh. Lingkungan harus mengizinkan www.youtube.com.
"""
import importlib.util, os, sys

if len(sys.argv) < 2: sys.exit(__doc__)
import yt_dlp
m = importlib.util.spec_from_file_location('replay_core', os.path.expanduser('~/.cache/clippo/oc/clipping/replay_core.py')); R = importlib.util.module_from_spec(m); m.loader.exec_module(R)
jam = lambda t: f'{int(t) // 3600}:{int(t) // 60 % 60:02d}:{int(t) % 60:02d}' if t >= 3600 else f'{int(t) // 60}:{int(t) % 60:02d}'

for u in sys.argv[1:]:
    try:
        with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'skip_download': True, 'ignore_no_formats_error': True, 'noplaylist': True, 'cachedir': False}) as y: I, P = R.extract_with_replay(y, u)
    except yt_dlp.utils.DownloadError as e: print(f'{u}: tidak bisa dibuka. {str(e)[:200]}'); continue
    print(f"{I.get('title')} ({jam(I.get('duration') or 0)}), {I.get('view_count') or '?'} kali ditonton")
    if not P and not I.get('duration'): print('  YouTube tidak membuka video ini penuh (minta login), jadi grafiknya tidak terbaca. Bukan berarti tidak ada: minta screenshot grafiknya dari pemilik. Jangan diakali.')
    elif not P: print('  Belum ada grafiknya. Pilih momen dari isi bicaranya.')
    for n, p in enumerate(P, 1): print(f"  {n}. {jam(p['start'])} - {jam(p['end'])}  ramai {p['score'] * 100:.0f}%{'  PALING SERING DIULANG' if p['marked'] else ''}")
