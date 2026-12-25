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

Pakai pola yang terbukti ramai di Indonesia. Coba dari atas, ambil yang **pertama cocok dengan isi klip**. Yang ditiru polanya, bukan kalimatnya.

| Urutan | Pola | Contoh asli yang ramai | Dijadikan hook 2 detik |
|---|---|---|---|
| 1 | Curhatan orang saat kena kejadian tidak enak | "Curhatan host podcast ketika dapet tamu yang gak asik" (sekitar 1,55 juta view) | `CURHATAN [SIAPA]` / `PAS [KEJADIAN]` |
| 2 | Pertanyaan yang ada di hati banyak orang | "Apakah kita sedang berjalan ke arah yang sama?" (1,45 juta view, 28 ribu kali dibagikan) | `SEBENERNYA KITA` / `[PERTANYAANNYA]?` |
| 3 | Kenapa di Indonesia begini | "Kenapa di Indonesia gaada drag circuit?" (970 ribu view) | `KENAPA DI INDONESIA` / `[KEANEHANNYA]?` |
| 4 | Nama orang dan sifat yang tidak disangka | "Praz Teguh ternyata orangnya posesif banget?" (237 ribu view, akun 4.900 pengikut) | `[NAMA] TERNYATA` / `[SIFATNYA]?` |
| 5 | Malah kebalikannya | "Malah nge-dark jokes sendiri" (164 ribu view dalam sehari) | `BUKANNYA [WAJARNYA],` / `MALAH [KEJADIANNYA]` |

Sumber: 10 klip podcast teratas TikTok Indonesia, tiga bulan sampai 25 Desember 2026. Tulisannya dibaca dari sampul dan caption. View juga dipengaruhi tamu dan topiknya, jadi ini petunjuk, bukan jaminan. Instagram dan YouTube belum punya data yang cukup.

Aturan:

- Maksimal 8 kata. Hook asli di atas lebih panjang karena tampil lama; punya kita hilang di detik 2, jadi harus terbaca sekali lihat.
- Isinya benar-benar ada di klip. Jangan mengarang nama, sifat, atau angka.
- Tidak menyalin kalimat pertama subtitle. Setelah hook hilang, tidak ada judul lain yang mengulang subtitle.
- Kalimat pertama yang diucapkan juga harus kuat: beberapa klip teratas langsung dibuka dengan ucapan, tanpa judul.
- Satu klip untuk tiga aplikasi: pakai tiga pola berbeda, lalu bandingkan di riset mingguan.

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

### Video lebar yang subtitlenya sudah menempel

1. Ukur dulu kata bawaan yang paling lebar. `area` harus memuatnya, dan kotak setinggi mungkin: lebar area 900 sampai 1100 titik, `"y": 848`, supaya tidak banyak ruang hitam.
2. Kata bawaan yang terlalu lebar ditutup b-roll `penuh`, lalu katanya ditulis lagi dengan `besar` atau `angka`, supaya tidak ada subtitle yang hilang.
3. B-roll masuk **sebelum** kata bawaan itu muncul dan keluar **setelah** hilang. `besar` selesai 0,2 detik sebelum b-roll habis. Kalau tidak, dua tulisan bertumpuk.
4. Ganti `area` hanya tepat di pergantian gambar mentahnya.

## B-roll

1. Cari dengan WebSearch, `allowed_domains: ["pexels.com"]`, kata kunci bahasa Inggris yang **menggambarkan bendanya**, contoh `pexels video counting money close up`.
2. Ambil angka di ujung alamatnya, lalu `$P alat/pexels.py FOLDER ID ID ID`. Lihat gambarnya, pilih yang paling nyambung.
3. Jangan pakai b-roll yang sama di dua video. Jangan pakai potongan video orang lain.

Suara dan wajah orangnya tidak diubah.
