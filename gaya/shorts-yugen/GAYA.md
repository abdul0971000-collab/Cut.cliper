# Gaya YouTube Shorts Yugen

**Ini gaya lama.** Sejak 25 Desember 2026 semua Shorts memakai Gaya Gelap di `.claude/skills/edit-klip/efek.md`. Pakai file ini hanya kalau pemilik minta "gaya lama", atau untuk Instagram seperti di skill `edit-klip`.

Disetujui pemilik pada 25 Desember 2026, lewat dua klip Yugen x Hindia di folder `contoh/`.
**Hanya untuk YouTube Shorts.** TikTok punya gaya sendiri, jangan dicampur.

Kalau aturan bertabrakan: aturan campaign, lalu permintaan terbaru pemilik, lalu file ini.

## Bentuk

- Tegak 1080×1920, 30 fps, suara sekitar -14 LUFS. Suara asli tidak diganti.
- Panjangnya mengikuti isi. Dua contoh yang disetujui 34 dan 41 detik.
- Mulai langsung di kalimat yang menarik. Berakhir di kalimat utuh, lalu hening sekitar setengah detik.
- Jeda kosong dibuang, asal arti ucapannya tidak berubah.

## Gambar

| Adegan mentah | Jadinya |
|---|---|
| Wajah dekat satu orang | Satu layar penuh, bergantian biasa dan sedikit lebih dekat di pergantian kalimat |
| Gambar lebar semua orang | Dua kotak: tamu di atas, host di bawah |
| Dua host | Dua kotak: satu host di atas, satu di bawah |

Gambar dipotong, tidak ditarik. Wajah tidak boleh terpotong.

## Teks

- **Hook:** dua baris besar di atas, baris kedua merah. **Hilang tepat setelah 2 detik.**
- Setelah hook hilang, tidak ada judul lain yang mengulang isi subtitle.
- **Label kecil** `YUGEN PODCAST • NAMA TAMU` muncul setelah hook hilang.
- **Ajakan** `TONTON FULL EPISODE DI @YUGEN_GLOBAL` di pita merah, 3,5 detik terakhir.
- **Subtitle** huruf besar Anton, maksimal 2 baris. Kalau orangnya bicara bahasa Inggris, terjemahkan ke Indonesia santai (gue, udah, gak).
  - Tamu: baris pertama putih, baris kedua kata penting warna merah menyala.
  - Host: semua kuning.
- Teks tidak menutupi mulut, dan tidak ditaruh di bagian bawah layar karena tertutup tombol Shorts.

## Cara membuat klip baru

1. Salin salah satu file di `contoh/`, lalu ganti isinya:

| Isian | Arti |
|---|---|
| `sumber` | nama file video mentah |
| `label`, `ajakan` | teks kecil di atas dan teks penutup |
| `hook` | dua baris judul besar |
| `potong` | area gambar `[x, y, lebar, tinggi]`; dua area berarti dua kotak atas dan bawah |
| `adegan` | `[mulai, selesai, nama potong]`, berurutan |
| `subtitle` | `[mulai, selesai, "tamu" atau "host", baris 1, baris 2]` |
| `geser_atas`, `tinggi_subtitle` | kosongkan untuk Shorts. Hanya dipakai Instagram, lihat skill `edit-klip` |
| `ekor` | boleh kosong. `[detik suara berhenti, detik awal bagian hening]`, dipakai kalau kalimat berikutnya keburu masuk di akhir |

   Semua waktu memakai detik video mentah. Angka `potong` di contoh cocok untuk video 1280×720 dengan posisi kamera yang sama. Kalau kameranya beda, ukur ulang: 405×720 untuk satu layar, perbandingan 9:8 untuk tiap kotak.

2. Buat lembar gambar, lalu lihat satu per satu:

```bash
python3 shorts.py contoh/album-jadi-film.json uji FOLDER_VIDEO
```

3. Kalau sudah rapi, buat videonya:

```bash
python3 shorts.py contoh/album-jadi-film.json jadi FOLDER_VIDEO HASIL.mp4
```

## Cek sebelum dikirim

- [ ] Hook terlihat di detik 1 dan sudah hilang di detik 2.
- [ ] Gambar di setiap pergantian adegan bersih, tidak ada subtitle yang ikut pindah menutupi wajah.
- [ ] Kata pertama dan terakhir utuh, dan ada hening di akhir. Dengarkan atau ubah ke teks lagi dari **video jadi**.
- [ ] Subtitle sesuai ucapan dan warna pembicaranya benar.
- [ ] Hashtag dan akun yang di-tag disalin dari halaman campaign, bukan dari klip lama.
- [ ] Campaign menerima YouTube Shorts.
