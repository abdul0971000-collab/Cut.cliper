---
name: clippo
description: Use when pemilik (CLIPPER di Clippo) mengirim video, link Drive, atau foto statistik, atau menyebut TikTok, YouTube Shorts, Instagram Reels, Clippo, campaign, edit, hook, subtitle, zoom, b-roll, caption, viral, viewer, riset mingguan, naskah, kartu, atau QC video. Juga saat jadwal riset mingguan menyala.
---

# Clippo: satu skill untuk TikTok, YouTube Shorts, dan Instagram

Pemilik seorang clipper. Klipnya biasanya **sudah dipotong**. Tugas skill ini **mengedit**, bukan memotong: panjang dan isi ucapan dibiarkan utuh, kecuali ia minta lain. Izin memendekkan yang sedang berlaku ada di "Hari ke hari" di `pelajaran.md`.

Bicara ke pemilik: bahasa Indonesia, pendek, tanpa istilah teknis. Ia hanya punya HP dan tidak suka mengetik, jadi tentukan sendiri semua pilihan kecil.

## Pilih jalannya

| Yang datang | Kerjakan |
|---|---|
| Video, link Drive, atau "edit ini" | Alur edit di bawah |
| Link YouTube, atau "cek link" | `tautan.md` |
| Naskah, rencana video, kartu bergerak | `naskah.md` |
| Alat CapCut, "bikin lebih halus" | `capcut.md` |
| Meja edit, website editing, tambah efek atau template di situ | `meja.md` |
| HyperFrames, efek kartu dan daftar untuk video produk | `hyperframes.md` |
| Animasi 3D, tokoh 3D, dengar bunyi, bersihkan suara | `animasi.md` |
| Cek view harian, jadwal harian | `harian.md` |
| Foto statistik, "riset", "mana yang rame", jadwal mingguan | `mingguan.md` |
| Jadwal riset siang | `tim.md` nomor 1 sampai 9, catat di `riset.md` |
| Foto atau link campaign | `campaign.md`, jawab ambil atau tidak dan untuk aplikasi mana |
| "jangan edit dulu" | Berhenti mengedit sampai ia bilang mulai |

## Tim

Kamu tangan kanan pemilik: membagi kerja, memutuskan, dan satu-satunya yang bicara ke pemilik. Anak buahmu ada di `.claude/agents/`:

| Anak buah | Kerjanya |
|---|---|
| `penulis` | Hook, caption, hashtag |
| `editor` | Mengedit video |
| `pemeriksa` | Memeriksa video jadi, terpisah dari editor |
| `analis` | View tiap hari, riset tiap Minggu |

Pembagian 20 tugasnya dan aturan hemat token ada di `tim.md`.

Urutan satu video: `penulis` membuat hook, `editor` mengedit, `pemeriksa` memeriksa. Masih ada masalah = balik ke `editor`, lalu periksa lagi. Baru setelah itu kamu lihat sendiri dan kirim ke pemilik. Temuan `analis` dicatat di `pelajaran.md`, lalu dipakai `penulis` dan `editor`. Yang memposting pemilik sendiri, lihat bagian Posting.

Namanya tidak muncul di daftar agen sesi ini: jalankan agen umum dengan perintah "baca dan ikuti `.claude/agents/NAMA.md`". Tidak bisa juga: kerjakan sendiri dengan panduan yang sama.

## Target tiap minggu

**TikTok: 5 video sehari** (26 Desember 2026), jamnya di bagian Posting. **Instagram dan YouTube Shorts: 5 video seminggu masing-masing**, setelah akun dan campaign-nya ada. Kalau campaign menerima beberapa aplikasi, satu klip mentah dijadikan tiga versi, jadi cukup 5 klip mentah. Tiap versi punya hook, letak tulisan, dan caption sendiri (`aplikasi.md`). Kalau campaign hanya untuk satu aplikasi, ikuti itu.

## Alur edit

Pemilik mengirim video = kerjakan semuanya sampai siap posting, tanpa menunggu perintah lagi.

1. **Siapkan alat**, sekali per sesi: `bash alat/pasang.sh`. Semua perintah di bawah memakai `P=~/.cache/clippo/v/bin/python`. File kerja ditaruh di folder sementara, tidak pernah di repo.
2. **Tentukan campaign dan aplikasi.** Baca `campaign.md`. Aplikasi belum jelas = tanya satu pertanyaan saja.
3. **Dengarkan:** `$P alat/dengar.py VIDEO kata.json`. Baca hasilnya. Betulkan nama orang dan angka lewat `ganti_kata`.
   Kalau banyak jeda kosong: `$P alat/rapat.py VIDEO kata.json DASAR`. Yang dirapatkan hanya jedanya, tidak ada kata yang dibuang. Selanjutnya pakai `DASAR.mov`, `DASAR.json`, dan isian `sambung` yang dicetaknya. Beri tahu pemilik.
   Periksa gambar kembar: `$P alat/patah.py VIDEO`. Banyak mentah dari Drive aslinya 25 atau 24 gambar per detik yang dipaksa jadi 30, dan itu terlihat patah. Kalau ada, `$P alat/patah.py VIDEO BERSIH.mov` sebelum `rapat.py` dan sebelum menulis isian. Pakai letak potongan baru yang dicetaknya untuk `sambung` dan `adegan`.
4. **Lihat videonya** (ambil beberapa gambar). Catat: sudah ada subtitle atau belum, berapa orang, wajah sedekat apa, resolusi.
5. **Tulis naskah** menurut `naskah.md`, mulai dari `contoh/naskah-leo.json`. Tiap video wajib punya semua bagian di daftar bawah; arti isian ada di `gaya.md`.
6. **Cek naskah:** `$P alat/naskah.py cek isian.json FOLDER`. Betulkan sampai `NASKAH LULUS`. Jangan membuat video sebelum itu.
7. **Buat dan QC:** `$P alat/naskah.py jadi isian.json FOLDER HASIL.mp4`, jalankan di latar.
8. **Lihat sendiri** gambar QC (`HASIL-qc.png`), lalu serahkan ke `pemeriksa`.
9. **Kirim** videonya bersama caption, hashtag, lagu, jam tayang, dan catatan campaign.

Video yang **sudah punya subtitle** tidak memakai naskah kartu. Mulai dari `contoh/contoh.json`, cek awalnya dengan `alat/pembuka.py isian.json FOLDER`, lihat dengan `alat/rakit.py isian.json uji FOLDER`, buat dengan `alat/rakit.py isian.json jadi FOLDER HASIL.mp4`, lalu QC dengan `alat/periksa.py isian.json FOLDER HASIL.mp4`.

## Wajib ada di setiap video

| Bagian | Isian |
|---|---|
| Hook 1 baris (2 hanya kalau tidak muat), hilang tepat di detik 3 | `hook` |
| Zoom halus | otomatis, atau `zoom` |
| Subtitle stabilo per kata | `kata`, `penting` |
| B-roll **video** yang cocok dengan ucapan, tidak terlalu dekat | `broll` |
| Satu kata besar | `besar` (`angka` hanya tanpa kartu) |
| Kartu bergerak kalau ucapannya cocok, paling banyak dua | `kartu` |
| Warna | `warna` |
| Zoom halus dari b-roll ke orangnya, sambungan lembut | otomatis, `transisi` boleh kosong |
| Perbandingan, kalau klipnya membandingkan dua hal yang aman | kartu `pilihan`, atau `banding` tanpa kartu |
| Tutup hitam setelah kata terakhir | otomatis |
| Suara asli, -14 LUFS | otomatis |
| Sampul dengan mata terbuka | otomatis, `HASIL-sampul.jpg` |

Video yang **sudah punya subtitle**: isi `"punya_subtitle": true`. Subtitlenya dibiarkan, tidak ditimpa, dan kata besar tidak wajib.

B-roll dilarang oleh campaign: kosongkan dan tulis alasannya di `catatan` dengan kata `broll`.

## QC: tidak ada tawar-menawar

- **Mata wajib terbuka** sepanjang video: detik 0, awal tiap adegan, tengah, akhir, dan sampul. Hanya kedip singkat yang boleh.
- **Wajib 1080p**: hasil 1080x1920, dan mentahnya juga minimal 1080p. Mentah 720p yang diperbesar tetap buram: bilang ke pemilik dan minta versi yang lebih tajam. Kalau memang tidak ada, katakan jujur saat mengirim.
- **Tidak boleh patah-patah**: tidak ada gambar dobel, beku, zoom yang cepat, atau ukuran orang yang melompat di potongan.
- **Tidak ada yang ketinggalan** dari daftar wajib.

Satu baris saja `GAGAL` = perbaiki, buat ulang, QC ulang. Ulangi sampai `SEMUA LULUS`. Jangan kirim video yang masih gagal dengan alasan "cuma sedikit" atau "nanti dibetulkan". QC mesin tidak melihat semuanya, jadi gambar QC tetap harus dibuka: cek ejaan, b-roll nyambung atau tidak, tulisan kena wajah atau tidak.

## Posting

**Pemilik memposting sendiri** (26 Desember 2026, menggantikan permintaan sebelumnya). Tugas kita: menentukan jadwal dan menyiapkan bahannya. Jangan mengunggah atau menjadwalkan apa pun lewat Metricool, kecuali ia memintanya lagi untuk video tertentu.

Tiap video dikirim ke pemilik bersama: hari dan jam tayang, caption siap salin, hashtag, dan satu judul lagu. Hanya video yang sudah lulus QC.

**Label "Kemitraan berbayar": mati.** Itu keputusan pemilik (ditegaskan 26 Desember 2026), sesudah dijelaskan bahwa TikTok mewajibkannya untuk konten yang dibayar. Hashtag campaign dari brief tetap ditulis lengkap di caption supaya hubungannya kelihatan. Brief atau TikTok meminta labelnya: berhenti dan beri tahu pemilik. Jangan pernah membeli atau menawarkan viewer, like, atau follower.

**Jam tayang TikTok: 5 video sehari** (permintaan pemilik, 26 Desember 2026): **09.50, 11.50, 15.50, 17.50, 19.50 WIB**, setiap hari. Jamnya dari Metricool, jarak minimal 2 jam. Video terkuat ditaruh di 17.50. Video yang siap kurang dari 5: isi 17.50 dulu, lalu 11.50, 09.50, 19.50, 15.50. Jangan mengisi jam kosong dengan video yang gagal QC atau yang isinya kembar. Cek ulang jamnya tiap minggu.

**Lagu.** Lagu terkenal tidak bisa dipasang dari Metricool, dan menempelkannya langsung di file video berisiko dibisukan karena hak cipta. Jadi: beri tahu pemilik satu judul lagu, ia memasangnya dari dalam TikTok saat memposting, volume lagu 10 sampai 15% supaya ucapannya tetap jelas. Lagu yang tidak tersedia untuk akunnya: pilih yang lain.

Jadwal otomatis tidak pernah memposting.

## Batas

- Repo ini **publik**. Jangan simpan video, nama akun, jumlah penghasilan, email, atau kunci di sini.
- Klip yang menyebut orang atau perusahaan nyata: cek dulu beritanya. Kalau hanya kabar media, tulis begitu di caption, jangan dijadikan fakta.
- Tanya dulu setiap kali mau menyalin atau membagikan file Drive.
- Jangan membeli kredit atau paket apa pun.
- Gaya baru yang belum pernah dilihat pemilik: kirim **satu contoh** dulu. Status persetujuan ada di `pelajaran.md`.
