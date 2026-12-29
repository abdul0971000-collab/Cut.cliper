# Cek setiap hari

Pemilik minta dicek tiap 24 jam, dan yang salah langsung diperbaiki. Singkat: baca angka, cari satu sebab, ubah satu hal. **Tidak mengedit atau mengunggah video.**

1. **Ambil angka view.** Utama: Firecrawl, `alexandria_library_read` dengan `scrapecreators` / `tiktok/user-videos` (`handle` akun yang dipantau, `sort_by: latest`, `region: ID`, `trim: true`), lalu halaman kedua dengan `max_cursor`. Isinya view, suka, komentar, dibagikan, detik, dan jam naik tiap video. Baca hasilnya lewat `workspaceId`, jangan diambil ulang. Paling banyak 3 kredit tiap cek. Metricool cuma cadangan, karena angkanya pernah berhenti berhari-hari. Kalau dipakai, **hanya alat baca**: `getBrandSettings`, lalu `getAnalyticsDataByMetrics` 30 hari terakhir dengan `TKPO02` waktu (UTC, tambah 7 jam untuk WIB), `TKPO03` link, `TKPO05` caption, `TKPO06` detik, `TKPO07` view, `TKPO08` suka, `TKPO09` komentar, `TKPO10` dibagikan. Jangan memakai alat Metricool yang membuat, menjadwalkan, mengubah, atau menghapus. Lama ditonton dan asal penonton kosong untuk akun pribadi; kosong bukan nol.
   **Foto profil dari pemilik = data.** Kalau ia mengirim foto daftar videonya, tanpa ditanya langsung catat ke papan: `data/team/foto/TANGGAL-JAM` = `{waktu, view: "idvideo:view,…"}`. Video yang belum punya topik diberi `data/team/info/IDVIDEO` = `{topik}` (pakai nama topik yang sudah ada; tambah `judul`, `waktu`, `detik` kalau belum muncul di Metricool). Nomor videonya belum diketahui: pakai nomor sementara `TANGGAL-judul-pendek`, tanpa titik dua dan koma. Begitu nomor aslinya muncul di Metricool, ganti nomor sementaranya di `foto` dan `info`, supaya view-nya tidak terhitung dua kali.
   Pemilik punya lebih dari satu akun dan Metricool hanya berisi satu. Akun lain: dari foto yang ia kirim. Jangan membuka TikTok otomatis: robots.txt-nya melarang AI. Tidak ada angka: katakan belum ada data, jangan mengarang.
2. **Bandingkan dengan catatan kemarin** di percakapan dan `scratchpad/view/TANGGAL.json`, bukan di repo. Simpan angka hari ini di sana juga. Bandingkan video yang sama lewat nomor videonya, karena video lama keluar dari jendela 30 hari: naik berapa, video mana yang paling naik, mana yang diam. Video dinilai setelah umurnya 24 jam, dengan video lain di umur yang mirip.
3. **Hitung juga reaksinya:** suka dan dibagikan tiap 100 view. Pembagian TikTok ikut reaksi, bukan jumlah pengikut.
   **Cari sebab** yang sepi: gambar pertama, hook, topik, panjang, jam unggah. Pisahkan fakta dari dugaan.
   **Grafik bertahan dibaca lebih dulu** kalau ada (papan pantau pemilik, dari screenshot Analitik TikTok). Cari detik orang paling banyak pergi, lihat apa yang diucapkan dan terlihat di detik itu, lalu pakai tabel "Dari grafik ke perbaikan". Belum ada: katakan belum ada, jangan menebak detiknya.
4. **Langsung ubah satu hal** untuk video berikutnya, tulis di "Hari ke hari" di `pelajaran.md` tanpa nama akun, jumlah view, atau penghasilan, lalu simpan ke `main`. Tiap hari satu perubahan, dari riset siang; satu video cukup membawa satu perubahan baru, supaya kelihatan mana yang berhasil. Permintaan pemilik yang tetap tidak boleh diubah.
5. Video yang sudah tayang tidak bisa diubah dan tidak dihapus. Yang diperbaiki adalah video berikutnya.

   **Target mingguan** ada di papan: `data/team/target/TANGGAL-MULAI` = `{mulai, sampai, awal, target}`. Sebutkan tambahan view minggu ini dan kurangnya. Minggunya sudah lewat: buat dokumen baru untuk 7 hari berikutnya, `awal` = total view saat itu, `target` 20000.
   **Riset siang** (`tim.md` nomor 1 sampai 9) dicatat di `riset.md`. Di cek malam, bandingkan dengan video kita: apa satu hal yang mereka punya dan kita belum.

6. **Teruskan ke anak buah** yang mengerjakannya: penulis (hook, caption), editor (gambar, potongan jeda, b-roll), pemeriksa (memastikan perubahannya benar ada). Caranya lewat "Hari ke hari" di `pelajaran.md`, yang mereka baca sebelum bekerja.

## Dari grafik ke perbaikan

| Orang banyak pergi di | Biasanya karena | Yang diubah |
|---|---|---|
| Detik 0 sampai 3 | Gambar pertama atau hook tidak menarik | Penulis: hook lain. Editor: `mulai` dari kalimat yang paling bikin penasaran, mata terbuka |
| Tengah, turun tajam di satu titik | Jeda, kalimat berputar, atau b-roll tidak nyambung | Editor: rapatkan jeda, ganti atau pindahkan b-roll di detik itu |
| Tengah, turun pelan terus | Gambar terlalu lama sama | Editor: tambah satu perubahan gambar yang nyambung dengan ucapan |
| Beberapa detik terakhir | Isinya sudah selesai tapi video masih jalan | Editor: `selesai` tepat setelah kata penting terakhir |

Bagian yang garisnya datar berarti orang betah: catat apa isinya, lalu tiru di video berikutnya. Satu video belum cukup jadi aturan; tunggu pola yang sama di 3 video.

Laporan paling banyak 6 baris: total naik berapa, paling ramai, paling sepi, sebabnya, dan apa yang diubah. Riset viral dan rencana 15 video tetap di `mingguan.md`.
