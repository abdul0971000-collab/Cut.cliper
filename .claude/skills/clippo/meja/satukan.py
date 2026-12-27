"""Satukan semua berkas Meja edit menjadi satu halaman ringan: python3 satukan.py FOLDER_WEB HASIL.html"""
import re, sys
from pathlib import Path

web, hasil = Path(sys.argv[1]), Path(sys.argv[2])
baca = lambda n: (web / n).read_text(encoding='utf-8')
aman = lambda s: s.replace('</script', '<\\/script').replace('</SCRIPT', '<\\/SCRIPT')

html = baca('index.html')
sisip = f"<script>self.RINGAN=true;self.STIKERDATA={aman(baca('stiker.json'))}</script>"
sisip += f"<script type=\"text/plain\" id=\"aac\">{baca('aac.js').replace('</', '<' + chr(92) + '/')}</script>"
html = html.replace('<script src="mediabunny.js">', sisip + '<script src="mediabunny.js">', 1)
html = re.sub(r'<script src="([\w.]+)"></script>', lambda m: f'<script>{aman(baca(m[1]))}</script>', html)
hasil.write_text(html, encoding='utf-8')
print(hasil, round(hasil.stat().st_size / 1e6, 2), 'MB')
