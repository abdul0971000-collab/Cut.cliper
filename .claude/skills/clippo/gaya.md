# Gaya Stabilo

Gaya milik sendiri. Cirinya: kata yang sedang diucapkan **distabilo hijau-kuning**, tulisan putih tebal, gerakan kamera pelan dan halus.

| Unsur | Ketentuan |
|---|---|
| Warna ciri | Stabilo `#D6FF3A`, tulisan hitam di atasnya. Tidak memakai merah |
| Huruf | Plus Jakarta Sans tebal |
| Subtitle | Bertumpuk rapi di tengah bawah: baris atas **kecil**, tengah **BESAR** warna stabilo, bawah **kecil**. Yang besar selalu di tinggi yang sama. Isian `susun` |
| Hook | KAPITAL, **3 atau 4 baris pendek**, 2 sampai 4 kata per baris, paling banyak 12 kata. Baris terakhir distabilo; kalau 4 baris, baris 2 kuning |
| Zoom | Maju pelan **satu arah**, 2% per detik. Tidak pernah mundur lagi, tidak menyentak, **tidak bergeser ke samping**. Ulang dari awal hanya di balik b-roll (otomatis) |
| B-roll | Wajib **video, bukan foto**. 1,5 sampai 3 detik, tepat saat bendanya disebut, gambarnya **diambil dari jauh** |
| Masuk dan keluar b-roll | Efek dari GL Transitions, isian `pindah`. Bawaan: `BokehDissolve` (memburam lalu tajam lagi, seperti kamera mencari fokus). **Tidak boleh yang menggeser, menyapu, atau menggoyang gambar ke samping** (otomatis ditolak) |
| Pembukaan | Kalimat pertama harus **utuh dari kata pertamanya**, supaya orang baru langsung paham. Kalau mata pembicaranya tidak terbuka di situ, tutup dengan b-roll dari detik 0 (1,2 detik), orang di b-roll itu matanya juga terbuka |
| SFX b-roll | Wajib dua kali: wus waktu masuk ke b-roll, tarikan dan pop waktu balik ke pembicara. `"efek_suara": true` |
| Papan tulis | Harus terang dan kebaca. Bayangan hitam cuma di pinggir kanan dan bawah. Tulisan bawaan yang menutupi papan dihapus dulu dengan `alat/bersih.py` |
| Detik-detik terakhir | Biarkan orang fokus ke kalimat penutup. Untuk klip Leo tidak ada pertanyaan pancingan, di layar maupun di caption (28 Desember 2026). Isian `pancing` hanya kalau pembicaranya sudah selesai bicara, supaya tidak ada dua tulisan sekaligus. **Jangan menulis "Part 2" atau "lanjut"** (pemilik menolak, 27 Des 2026) |
| Garis | Tidak ada garis hijau di tepi gambar. Tepi memudar ke latar gelap. Hijau hanya untuk stabilo di belakang tulisan |
| Dekat akhir | Perbandingan singkat, kalau isi klipnya memang membandingkan dua hal |
| Penutup | Hitam, langsung setelah kata terakhir |

## Hook

### Klip Leo: pilih topik dulu, baru pola

Hook bagus tidak menolong klip yang topiknya sepi. Dari 26 klip Leo buatan clipper lain (26 Desember 2026, rinciannya di `riset.md`):

| Urutan | Topik klip | Hook yang dipakai klip ramai | Dijadikan hook |
|---|---|---|---|
| 1 | Masalah penonton di TikTok, dan jawabannya | "TERNYATA! Ini fitur TikTok yang bikin konten naik walau videonya jelek" (444 ribu view, akun 1.744 pengikut) | `VIDEO JELEK` / `MALAH NAIK?` |
| 2 | Kesalahan yang tidak disadari | "Pantes views kamu mogok, ternyata bagian ini nggak pernah dicek!" (21 ribu view) | `PANTES VIEWS MOGOK,` / `INI GAK DICEK` |
| 3 | Pertanyaan yang sering ditanya orang | "Harus berapa followers kalau mau dapat ya" (3,3 juta view, akun 5.542 pengikut) | `BERAPA FOLLOWERS` / `BIAR [HASILNYA]?` |
| 4 | Cerita orang dengan perasaan yang jelas | Pola di tabel bawah | Pola di tabel bawah |

Nasihat umum ("jangan menyerah", "penolakan bukan gagal") dan ajakan ikut clipping: kebanyakan di bawah 7 ribu view. Ambil hanya kalau tidak ada pilihan lain, dan beri tahu pemilik.

Isi hook 1 sampai 3: **siapa yang kena + masalahnya + janji jawaban**. Jawabannya wajib ada di klip. Tidak ada jawabannya = jangan pakai pola itu.

### 3 detik pertama

Di 3 grafik video kita, 48 sampai 62 dari 100 orang pergi sebelum detik 2, lalu 9 sampai 14 orang lagi di detik 2 ke 3. Jadi tulisan 3 detik membantu, tapi yang menentukan tetap detik pertama.

1. Detik 0 langsung bicara, mata terbuka. Tidak ada salam atau "kalau di case gue".
2. Kata inti hook diucapkan sebelum detik 1,5.
3. Kalimat terkuat ada di tengah klip: mulai dari situ, asal arti ucapannya tidak berubah.
4. Satu perasaan saja, dan sebut hal yang jelas: orangnya, angkanya, atau kejadiannya.
5. Saran, belum aturan: ada satu gerak atau ganti gambar selama hook tampil. Lamanya b-roll tetap keputusan pemilik.
6. Cek **sebelum** mengedit: `$P alat/pembuka.py isian.json FOLDER`. Ada `GAGAL` = betulkan `mulai` atau ganti hook dulu.

### Pola untuk cerita dan perasaan

Pakai pola yang terbukti ramai di Indonesia. Coba dari atas, ambil yang **pertama cocok dengan isi klip**. Yang ditiru polanya, bukan kalimatnya.

| Urutan | Pola | Contoh asli yang ramai | Dijadikan hook |
|---|---|---|---|
| 1 | Curhatan orang saat kena kejadian tidak enak | "Curhatan host podcast ketika dapet tamu yang gak asik" (sekitar 1,55 juta view) | `CURHATAN [SIAPA]` / `PAS [KEJADIAN]` |
| 2 | Pertanyaan yang ada di hati banyak orang | "Apakah kita sedang berjalan ke arah yang sama?" (1,45 juta view, 28 ribu kali dibagikan) | `SEBENERNYA KITA` / `[PERTANYAANNYA]?` |
| 3 | Kenapa di Indonesia begini. **Jangan dipakai** kalau klipnya membandingkan negara | "Kenapa di Indonesia gaada drag circuit?" (970 ribu view) | `KENAPA DI INDONESIA` / `[KEANEHANNYA]?` |
| 4 | Nama orang dan sifat yang tidak disangka | "Praz Teguh ternyata orangnya posesif banget?" (237 ribu view, akun 4.900 pengikut) | `[NAMA] TERNYATA` / `[SIFATNYA]?` |
| 5 | Malah kebalikannya | "Malah nge-dark jokes sendiri" (164 ribu view dalam sehari) | `BUKANNYA [WAJARNYA],` / `MALAH [KEJADIANNYA]` |

Sumber: 10 klip podcast teratas TikTok Indonesia, tiga bulan sampai 25 Desember 2026. Tulisannya dibaca dari sampul dan caption. View juga dipengaruhi tamu dan topiknya, jadi ini petunjuk, bukan jaminan. Instagram dan YouTube belum punya data yang cukup.

Aturan:

- **Pakai 3 atau 4 baris** (permintaan pemilik, 1 Januari 2027). Jangan selalu dua baris. Pola dua baris di atas dipanjangkan: dua baris pertama keadaan yang dikenal penonton, dua baris terakhir hal yang tidak disangka, tanpa membocorkan jawabannya.
- Contoh yang ramai: [PANTES STUCK DI / 200 VIEW / TERNYATA GA PERNAH / NGECEK BAGIAN INI](https://www.tiktok.com/@clippo.renntzy/video/7718809467197852946), 136 ribu view. Satu contoh, jadi petunjuk, bukan jaminan.
- Paling banyak 12 kata, supaya terbaca sekali dalam 3 detik. Sebelum menulis hook, lihat dulu hook klip yang sedang ramai, lalu beri pemilik satu pilihan utama dan satu cadangan.
- Isinya benar-benar ada di klip. Jangan mengarang nama, sifat, atau angka.
- Tidak menyalin kalimat pertama subtitle. Setelah hook hilang, tidak ada judul lain yang mengulang subtitle.
- Kalimat pertama yang diucapkan juga harus kuat: beberapa klip teratas langsung dibuka dengan ucapan, tanpa judul.
- Satu klip untuk tiga aplikasi: pakai tiga pola berbeda, lalu bandingkan di riset mingguan.

## Isian

Semua waktu memakai detik **video mentah**.

| Isian | Arti |
|---|---|
| `hook_inti` | hanya kalau hook memakai kata lain yang artinya sama. Isi kata yang memang diucapkan, misalnya hook "BOCAH", ucapannya "anak kecil". Jangan diisi kata lemah seperti "sambil" atau "tahun" supaya lulus: kata utama hook tetap harus diucapkan sebelum detik 3 |
| `sambung` | daftar detik dari `rapat.py`. Sambungannya dibuat menyatu, wajahnya tidak terlihat dobel |
| `sambung_saja` | `true` kalau semua potongan sudah diketahui dan ditulis di `sambung`, atau sudah dirapikan. Tanpa ini alat menebak sendiri, dan gerak tangan yang cepat bisa disangka potongan sehingga tangannya jadi tembus pandang |
| `platform` | `tiktok`, `shorts`, atau `instagram`. Letak tulisan ikut menyesuaikan |
| `sumber` | nama file mentah di FOLDER |
| `mulai`, `selesai` | kosongkan, kecuali pemilik minta dipotong atau mata merem di awal terlalu lama |
| `hook` | `["BARIS 1", "BARIS 2"]` |
| `kata` | nama file dari `dengar.py`, atau `[[mulai, selesai, "kata"], ...]` |
| `ganti_kata` | `{"salah": "benar"}` untuk membetulkan ejaan |
| `penting` | kata terkuat, 1 sampai 4 per video. Stabilonya menetap dan gambar ikut mendekat |
| `punya_subtitle` | `true` kalau video sudah ada subtitlenya |
| `adegan` | `[[detik, "penuh"]]`, lihat bawah. Boleh kosong. `utuh` ke `utuh` dengan `"lama": 1.1` = kotaknya melebar atau menyempit pelan, tidak meloncat |
| `wajah` | `[[detik, "kiri"\|"kanan"\|0-1]]`, siapa yang diikuti kamera kalau orangnya lebih dari satu |
| `zoom` | kosongkan = otomatis. Atau `[[detik, besar, lama], ...]`, contoh `[4.2, 1.07, 1.0]`. Yang terlalu cepat ditolak |
| `broll` | `[{"dari", "sampai", "file", "bentuk", "ambil", "x", "y"}]`. `bentuk`: `penuh`, `jauh` (kotak dengan latar gelap, untuk video lebar supaya tidak terpotong jadi dekat), atau `belah` (b-roll di atas, orangnya tetap terlihat; bisa di `penuh` maupun `utuh`, tapi kepalanya harus muat di bawah panel, kalau tidak jadi `penuh`). Panjangnya minimal 1,2 detik, 0,6 detik terakhir dipakai zoom keluar. `ambil` = mulai dari detik berapa di video b-roll. `lambat` = 0,5 sampai 1, gerak lambat yang tetap halus, wajib lewat `mulus.py` (`capcut.md`). `x`, `y` = 0 sampai 1, bagian yang diperlihatkan |
| `besar` | `[{"dari", "sampai", "teks"}]`, menggantikan subtitle selama tampil, jadi waktunya harus pas dengan ucapannya. `"belakang": true` = di belakang orangnya, hanya kalau ada ruang di atas kepala |
| `angka` | `[{"dari", "sampai", "ke": 1000000, "awalan": "Rp"}]`, angka berjalan naik |
| `banding` | `{"dari", "kiri": [JUDUL, besar, kecil, uang], "kanan": [...]}`. Dua kartu di atas orangnya, yang kanan distabilo. Taruh saat orangnya mulai menyimpulkan. Angkanya harus dari ucapan di klip |
| `tutup` | `"hitam"` otomatis. `"asli"` hanya kalau pemilik minta |
| `mata_dicek` | `[[dari, sampai]]`, bagian yang ditandai merem oleh mesin padahal matanya terbuka (wajah kecil atau menyamping). Hanya diisi sesudah **setiap** gambar di bagian itu diperbesar dan dilihat, dan matanya tertutup kurang dari 0,3 detik |
| `sampul` | detik untuk gambar sampul (di dalam 3 detik pertama), kalau yang otomatis tulisannya setengah pudar |
| `transisi` | `[{"saat", "jenis"}]`. `kilat` = cahaya, `sapu` = geser cepat, paling banyak 3. Boleh kosong: zoom keluar b-roll dan sambungan lembut sudah otomatis. Untuk pembicara tenang, kosongkan |
| `warna` | `bersih` (umum), `hangat` (cerita, podcast), `sinema` (serius), `asli` |
| `fokus` | 0 sampai 1, kosong = mati. Orangnya sedikit lebih terang, latarnya lebih gelap dan lembut. Aturan di `capcut.md` |
| `label`, `ajakan` | tulisan kecil di atas, dan ajakan di 2,6 detik terakhir. Hanya kalau campaign memintanya |
| `sub_y`, `hook_y` | tinggi tulisan, hanya kalau letak otomatisnya kurang pas |
| `efek_suara` | `true`, wajib kalau ada b-roll. Suaranya di `alat/sfx/`, bebas pakai (CC0) |
| `susun` | `[["kecil atas", "besar", "kecil bawah"], ...]`. Semua kata yang diucapkan harus masuk, berurutan. Baris boleh `""`. Untuk daftar barang, `"=Nama"` di baris atas menetap selama kata besarnya berganti. Wajah dekat yang dagunya rendah: `sub_y` 1340 sampai 1420. Tidak bisa bersama `besar` atau isi `kartu`; tulis `"kartu": []`. Contoh utuh: `contoh/susun-isi.json` |
| `pindah` | `{"masuk": "BokehDissolve", "keluar": "BokehDissolve", "lama": 0.4, "atur": {"threshold": 1.0}}`. Ada 501 efek di `~/.cache/clippo/glt/transitions`. Lihat dulu di gambar aslinya: `$P alat/pindah.py DARI.png KE.png HASIL.png NAMA NAMA`. `atur` = nama `uniform` di berkas efeknya |
| `kalimat_utuh` | `true` kalau pembukaannya sengaja dimulai dari awal kalimat, misalnya "seperti yang kita tahu, ...". Inti hook boleh diucapkan sampai detik 2 |
| `pancing` | `{"dari", "teks": ["baris 1", "baris 2"]}`, tampil di tempat hook sampai sebelum layar hitam |
| `catatan` | alasan kalau ada bagian yang sengaja dikosongkan |
| `orang_min` | bagian video yang harus memperlihatkan orangnya, 0 sampai 1, kalau brief memintanya. Contoh `0.85`. B-roll `penuh` dan `jauh` menguranginya, `belah` tidak |

## Bentuk adegan

- `penuh`: memenuhi layar, kamera mengikuti wajah. Pilihan utama.
- `utuh`: kotak di tengah dengan latar buram. Untuk video yang sudah ada subtitlenya, atau wajah yang terlalu dekat. Tambah `{"area": [x, y, lebar, tinggi]}` kalau subtitle bawaannya terpotong. Pakai area sesempit mungkin supaya gambarnya besar.
- `dua`: dua orang, atas dan bawah. `{"tengah": [0.25, 0.75], "y": 0.4}` = letak wajahnya. Baru boleh setelah detik 3.

### Podcast lebar tanpa subtitle

1. Pakai `utuh` dengan `"area": [x, 0, 600, 720]` untuk mentah 1280x720 (atau 900x1080 untuk 1920x1080), `"y": 980`, `"hook_y": 365`, `"jangkar": 0.25`, `sub_y` 1340. Hook setinggi itu karena halaman profil TikTok memotong gambar di atas y 240; lebih tinggi, baris pertamanya hilang di sana. Orangnya besar, ruang hitamnya sedikit, dan masih cukup tajam.
2. `x` dipilih supaya wajahnya di tengah. Beda kamera, beda `x`: ganti `adegan` **tepat di gambar pergantian kameranya**.
3. `banding` pakai `"turun": 205`, supaya kartunya tidak menutup rambut.
4. Orangnya merem lebih dari 2 detik sesudah detik 0: taruh b-roll di situ, asal ucapannya nyambung.
5. Kata pendek yang tampil kurang dari 0,3 detik ("oke", "gitu"): gabung dengan kata sebelahnya dengan menghapus koma atau titik di file katanya.
6. **Potongan yang posenya jauh berbeda jangan dilebur**, wajahnya jadi dobel (QC `Wajah tidak dobel di sambungan`). Mulai `adegan` baru tepat di potongan itu dengan lebar `area` yang **sama** (beda paling banyak 3%, lebih dari itu orangnya terlihat melompat), atau tutup dengan b-roll. Kalau matanya merem di gambar pertama, tutup dengan b-roll pendek.
7. **Cek tiap detik di `sambung` satu per satu**, 0,2 detik sebelum sampai sesudahnya. Kalau tangannya sedang bergerak, tangannya bisa terlihat dobel dan QC mesin tidak menangkapnya. Tutup dengan b-roll yang mulai minimal 0,5 detik sebelumnya.

### Video lebar yang subtitlenya sudah menempel

1. Ukur dulu kata bawaan yang paling lebar. `area` harus memuatnya, dan kotak setinggi mungkin: lebar area 900 sampai 1100 titik, `"y": 848`, supaya tidak banyak ruang hitam.
2. Kata bawaan yang terlalu lebar ditutup b-roll `penuh`, lalu katanya ditulis lagi dengan `besar` atau `angka`, supaya tidak ada subtitle yang hilang.
3. B-roll masuk **sebelum** kata bawaan itu muncul dan keluar **setelah** hilang. `besar` selesai 0,2 detik sebelum b-roll habis. Kalau tidak, dua tulisan bertumpuk.
4. Ganti `area` dengan `"lama"` 3 detik atau lebih (yang lebih cepat ditolak QC `Zoom pelan`), mulai sebelum kata lebarnya muncul. Jangan ditaruh di zoom yang sedang bergerak.
5. Bekas potongan di mentah dilebur otomatis, tulisannya tidak ikut dilebur.

## B-roll

1. Cari dengan WebSearch, `allowed_domains: ["pexels.com"]`, kata kunci bahasa Inggris yang **menggambarkan bendanya dan jaraknya**, contoh `pexels video tired man working at desk night wide shot`. Hindari `close up`.
2. Ambil angka di ujung alamatnya, lalu `$P alat/pexels.py FOLDER ID ID ID`. Lihat gambarnya, pilih yang paling nyambung dan orang atau bendanya terlihat utuh. Gambar yang hanya memperlihatkan jari atau setengah benda ditolak.
3. Calonnya banyak: `bash alat/pasang-cocok.sh` sekali per sesi, lalu `~/.cache/clippo/c/bin/python alat/cocok.py "apa yang terlihat, bahasa Inggris" FOLDER`. Hasilnya urutan video dan detik mulainya. Ini hanya menyaring: yang dipakai tetap dilihat dulu, termasuk isi layar HP atau laptop di dalam gambarnya.
4. Beri jeda beberapa detik di antara dua b-roll, jangan berdempetan.
5. Tidak ada stok yang cocok: buat ilustrasi bergerak sendiri dan tulis kecil "ilustrasi" di gambarnya. Jangan memakai gambar yang terlihat seperti kejadian asli padahal bukan.
6. Jangan pakai b-roll yang sama di dua video. Jangan pakai potongan video orang lain.

Suara dan wajah orangnya tidak diubah.
