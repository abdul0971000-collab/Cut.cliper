# TikTok

**Mendatar 1200×720, 30 fps.** Ukuran ini sudah disetujui pemilik. Jangan jadikan tegak kecuali campaign memintanya.

## Gaya

- Hook: kotak putih, baris pertama hitam, baris kedua merah, 2 detik. Jangan menutupi mulut atau subtitle, geser dengan `hook_y`.
- Gambar bergantian antara jauh dan dekat di pergantian kalimat atau kamera, supaya tidak monoton.
- Video gelap boleh dicerahkan sedikit (`terang` 1.05-1.15).
- Video **tanpa** subtitle: isi `subtitle`, putih dengan kata penting merah. Tampilan ini belum pernah disetujui untuk TikTok, jadi kirim satu contoh dulu.
- Gaya Timothy Ronald (`timothy_ronald_master_style_v2.md`) hanya dipakai kalau pemilik menyebutnya.

## Isian `skrip/mendatar.py`

Contoh lengkap: `contoh/leo-1-juta-per-jam.json`. Semua waktu memakai detik video mentah.

| Isian | Arti |
|---|---|
| `sumber` | nama file video mentah |
| `hook` | dua baris pendek, isinya tidak mengulang subtitle pertama |
| `hook_y` | tinggi tengah kotak hook, biasanya 418 |
| `adegan` | `[mulai, selesai, [x, y, lebar, tinggi]]`, area harus 5:3. Video 1920×1080: penuh `[60, 0, 1800, 1080]`, dekat sekitar `[125, 112, 1550, 930]` |
| `akhir` | detik kata terakhir selesai |
| `ruang` | `[mulai, selesai]` bagian tanpa orang bicara, untuk mengisi hening di akhir |
| `subtitle` | `[mulai, selesai, "BARIS PUTIH", "KATA MERAH"]`, hanya kalau video belum punya subtitle |
| `tambal` | tutup teks rusak: `dari`, `sampai`, `area`, dan `ambil` (detik saat area itu bersih) |
| `tulis` | tulis ulang kata: `dari`, `sampai`, `teks`, `x`, `y` (garis bawah huruf), `ukuran` |

Sesudah memakai `tambal`, perbesar gambarnya di awal, tengah, dan akhir. `ambil` harus dari saat teks benar-benar belum muncul, kalau tidak tersisa bayangan huruf. Jangan menambal bagian yang orangnya bergerak: mulai adegan sesudah teks itu.

```bash
PYTHON skrip/mendatar.py ISIAN.json uji  FOLDER_VIDEO
PYTHON skrip/mendatar.py ISIAN.json jadi FOLDER_VIDEO HASIL.mp4
```

## Caption

Tiga baris pendek: kalimat yang bikin penasaran, inti dari pembicara, lalu pertanyaan ke penonton. Setelah itu tag akun campaign dan hashtag.

- **Paling banyak 5 hashtag.** Batas ini muncul di aplikasi menurut [Social Media Today](https://www.socialmediatoday.com/news/tiktok-implements-five-hashtag-limit-per-post/757857/), TikTok belum mengumumkannya resmi.
- Video pakai ulang tanpa tambahan, atau dengan logo milik orang lain, bisa tidak masuk FYP ([ringkasan aturan](https://justclip.ai/blog/tiktok-unoriginal-content-policy), belum dicek di halaman resmi).
