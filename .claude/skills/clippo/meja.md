# Meja edit: website editing milik pemilik

Web app editor video dari HTML, CSS, dan JavaScript. Jalan di Chrome HP, tanpa server: video diolah di HP dan tidak dikirim ke mana-mana. Pemilik yang mencari lagu dan video tambahannya.

- **Versi lengkap:** halaman "Meja edit" di akun Claude pemilik. Ada subtitle otomatis, potong latar, cek mata, dan wajah ke tengah (berkas AI, sekitar 115 MB, diunduh hanya kalau dipakai).
- **Versi ringan:** `meja/meja-edit-ringan.html`, satu berkas 2 MB, tanpa empat hal di atas. Sudah dites dibuka langsung sebagai berkas di Chromium komputer, belum di HP.

## Isinya

| Berkas di `meja/sumber/` | Tugasnya |
|---|---|
| `index.html` | Kerangka dan tampilan |
| `app.js` | Tombol, garis waktu, putar, simpan |
| `mesin.js` | Aturan resep, gambar tiap layar, campur suara, buat MP4 |
| `tren.js` | 22 efek, huruf, template teks, filter, perapi suara, irama, bekukan, putar mundur |
| `pintar.js`, `ai/pekerja.js` | Subtitle dari suara, potong latar, cek mata |
| `stiker.json` | 40 stiker dan 6 coretan |

`mediabunny.js` dan `aac.js` tidak ditaruh di `sumber/`: ambil dari npm (`mediabunny` dan `@mediabunny/aac-encoder` 1.66.7, berkas untuk browser). Sesudah mengubah sumber: `python3 meja/satukan.py FOLDER_LENGKAP meja/meja-edit-ringan.html`.

## Kalau mengubahnya

- Efek baru: tambah satu isi di `EFEKJ`. Template teks: `TEMPLATE`. Filter: `TEMA`. Huruf: `HURUF`, dan daftarkan di tautan Google Fonts.
- Isian baru di resep harus lewat `rapikan`, dengan nilai awal yang tidak mengubah editan lama.
- Tes di browser sebelum dipasang: buka video, putar, simpan 1080p, lihat gambarnya, buka lagi editan terakhir.
- Tidak dibuat: hapus tanda air, ubah wajah atau arah mata orang, gerak bibir palsu, dan strobo yang berkedip cepat.

## Lisensi bahan

Mediabunny MPL-2.0, ONNX Runtime Web MIT, MediaPipe Apache-2.0, Fluent Emoji (Microsoft) MIT, huruf dari Google Fonts. Suara efek dan coretan dibuat sendiri.
