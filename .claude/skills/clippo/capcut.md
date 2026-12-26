# Alat CapCut, dan pengganti buatan sendiri

Pemilik minta alat CapCut dicari di seluruh dunia lalu dipasang ke anak buah (26 Desember 2026). Aplikasi CapCut **tidak bisa dijalankan dari sini**, jadi yang dipasang adalah fungsinya, dengan alat sendiri. Jangan bilang "diedit di CapCut".

Sumber: hasil pencarian halaman capcut.com, ulasan, dan tutorial JianYing (CapCut versi Tiongkok), 26 Desember 2026. Halamannya sendiri tidak terbuka dari sini, jadi nama menu bisa berbeda di aplikasinya.

| Alat CapCut | Punya kita | Pemegang |
|---|---|---|
| Auto captions, animasi kata | `dengar.py`, `kata`, `penting` | `editor` 17 |
| Buang jeda | `rapat.py`, hanya jeda, tidak ada kata yang dibuang | `editor` 14 |
| Keyframe dan graph (zoom halus) | `zoom` | `editor` 15 |
| Auto reframe | `adegan`, mengikuti wajah | `editor` 15 |
| Optical flow 60 fps | `mulus.py` | `editor` 15 |
| Smooth slow motion | `"lambat"` di b-roll, lalu `mulus.py` | `editor` 16 |
| Relight dan latar lembut | `fokus` | `editor` 15 |
| Curve (atur kecepatan) | `kedip.py`, hanya untuk kedip yang agak lama | `editor` 15 |
| Auto cutout, tulisan di belakang orang | `besar` dengan `"belakang": true` | `editor` 17 |
| Warna, LUT | `warna` | `editor` 15 |
| Transisi | otomatis, `transisi` | `editor` 14 |
| Enhance quality | penajaman otomatis. Mentah 720p tetap ditolak, tidak bisa diselamatkan | `editor` 15 |
| Atur keras suara | otomatis -14 LUFS | `editor` 18 |
| Zona aman tulisan | otomatis per aplikasi, dicek QC | `pemeriksa` 20 |

## Sengaja tidak dipasang

- **Retouch dan eye contact**: mengubah wajah atau arah mata orang asli.
- **Ubah atau percantik suara**: pemilik minta suara tidak diubah.
- **Potongan mengikuti musik**: lagunya baru dipasang pemilik di TikTok.
- **Stabilize**: rekaman podcast tidak goyang. Baru dibuat kalau ada mentah yang goyang.
- **Template siap pakai**: gaya kita sendiri.

## Urutan pakai

1. Isi `isian.json` seperti biasa. Tambah `"fokus": 0.6` dan `"lambat": 0.6` di b-roll.
2. `$P alat/mulus.py isian.json FOLDER isian60.json`. Lama, sekitar 1 detik per gambar: jalankan di belakang.
3. `$P alat/kedip.py isian60.json FOLDER`.
4. `rakit.py` lalu `periksa.py` memakai `isian60.json`.

Aturan:

- `fokus` 0,4 sampai 0,7. Lihat tepi rambut, telinga, dan tangan yang bergerak: tidak boleh ada garis terang atau bagian yang ikut buram. Ada layar atau barang campaign yang harus terbaca: kecilkan atau matikan.
- `lambat` 0,5 sampai 0,8, hanya b-roll. Tidak pernah untuk orang yang sedang bicara, nanti bibir dan suaranya tidak pas.
- `kedip.py` menolak mata tertutup lebih dari 0,38 detik: tutup dengan b-roll.
- Lihat setiap potongan gambar demi gambar. QC mesin pernah meluluskan satu gambar yang tercampur di potongan.

**Status:** alatnya terpasang. Contoh pertama lulus QC dan sudah dikirim (26 Desember 2026), menunggu jawaban pemilik. Belum dipakai di semua video. Jawabannya dicatat di `pelajaran.md`.
