# Gaya Stabilo

Gaya milik sendiri. Cirinya: kata yang sedang diucapkan **distabilo hijau-kuning**, tulisan putih tebal, gerakan kamera pelan dan halus.

| Unsur | Ketentuan |
|---|---|
| Warna ciri | Stabilo `#D6FF3A`, tulisan hitam di atasnya. Tidak memakai merah |
| Huruf | Plus Jakarta Sans tebal |
| Subtitle | 2 sampai 5 kata sekali tampil, maksimal 2 baris, huruf biasa (bukan kapital semua) |
| Hook | KAPITAL, baris 1 putih, baris 2 distabilo, maksimal 8 kata |
| Zoom | Mulai pelan, berhenti pelan. Tidak pernah menyentak |
| B-roll | 1 sampai 2,5 detik, tepat saat bendanya disebut |

## Hook

Baris 1 membuat penasaran, baris 2 intinya. Harus benar-benar terjawab di video, dan tidak menyalin kalimat pertama subtitle. Pola: pertanyaan, angka mengejutkan, larangan ("JANGAN..."), pengakuan, atau perdebatan. Setelah hook hilang, tidak ada judul lain yang mengulang subtitle.

## Isian

Semua waktu memakai detik **video mentah**.

| Isian | Arti |
|---|---|
| `platform` | `tiktok`, `shorts`, atau `instagram`. Letak tulisan ikut menyesuaikan |
| `sumber` | nama file mentah di FOLDER |
| `mulai`, `selesai` | kosongkan, kecuali pemilik minta dipotong atau mata merem di awal terlalu lama |
| `hook` | `["BARIS 1", "BARIS 2"]` |
| `kata` | nama file dari `dengar.py`, atau `[[mulai, selesai, "kata"], ...]` |
| `ganti_kata` | `{"salah": "benar"}` untuk membetulkan ejaan |
| `penting` | kata terkuat, 1 sampai 4 per video. Stabilonya menetap dan gambar ikut mendekat |
| `punya_subtitle` | `true` kalau video sudah ada subtitlenya |
| `adegan` | `[[detik, "penuh"]]`, lihat bawah. Boleh kosong |
| `wajah` | `[[detik, "kiri"\|"kanan"\|0-1]]`, siapa yang diikuti kamera kalau orangnya lebih dari satu |
| `zoom` | kosongkan = otomatis. Atau `[[detik, besar, lama], ...]`, contoh `[4.2, 1.15, 0.5]` |
| `broll` | `[{"dari", "sampai", "file", "bentuk", "ambil", "x", "y"}]`. `bentuk`: `penuh`, atau `belah` (b-roll di atas, orangnya tetap terlihat). `ambil` = mulai dari detik berapa di video b-roll. `x`, `y` = 0 sampai 1, bagian yang diperlihatkan |
| `besar` | `[{"dari", "sampai", "teks"}]`, menggantikan subtitle selama tampil, jadi waktunya harus pas dengan ucapannya. `"belakang": true` = di belakang orangnya, hanya kalau ada ruang di atas kepala |
| `angka` | `[{"dari", "sampai", "ke": 1000000, "awalan": "Rp"}]`, angka berjalan naik |
| `transisi` | `[{"saat", "jenis"}]`. `kilat` = cahaya, `sapu` = geser cepat. Taruh di pergantian kalimat atau kamera, 1 sampai 3 per video |
| `warna` | `bersih` (umum), `hangat` (cerita, podcast), `sinema` (serius), `asli` |
| `label`, `ajakan` | tulisan kecil di atas, dan ajakan di 2,6 detik terakhir. Hanya kalau campaign memintanya |
| `sub_y`, `hook_y` | tinggi tulisan, hanya kalau letak otomatisnya kurang pas |
| `efek_suara` | mati. Nyalakan hanya kalau pemilik minta |
| `catatan` | alasan kalau ada bagian yang sengaja dikosongkan |

## Bentuk adegan

- `penuh`: memenuhi layar, kamera mengikuti wajah. Pilihan utama.
- `utuh`: kotak di tengah dengan latar buram. Untuk video yang sudah ada subtitlenya, atau wajah yang terlalu dekat. Tambah `{"area": [x, y, lebar, tinggi]}` kalau subtitle bawaannya terpotong. Pakai area sesempit mungkin supaya gambarnya besar.
- `dua`: dua orang, atas dan bawah. `{"tengah": [0.25, 0.75], "y": 0.4}` = letak wajahnya. Baru boleh setelah detik 2.

## B-roll

1. Cari dengan WebSearch, `allowed_domains: ["pexels.com"]`, kata kunci bahasa Inggris yang **menggambarkan bendanya**, contoh `pexels video counting money close up`.
2. Ambil angka di ujung alamatnya, lalu `$P alat/pexels.py FOLDER ID ID ID`. Lihat gambarnya, pilih yang paling nyambung.
3. Jangan pakai b-roll yang sama di dua video. Jangan pakai potongan video orang lain.

Suara dan wajah orangnya tidak diubah.
