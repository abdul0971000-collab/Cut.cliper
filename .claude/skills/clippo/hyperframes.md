# HyperFrames

Dua jalan. Panel efek HyperFrames (konektor HeyGen) tidak bisa dipakai dari Claude Code: pemilik harus membukanya di chat biasa claude.ai. Versi terbukanya (Apache 2.0, gratis) bisa dijalankan sendiri di sini dan tidak mengirim video ke mana pun.

Untuk klip bicara, semuanya sudah otomatis lewat `naskah.md`. Langkah di bawah hanya untuk kartu khusus, misalnya video produk.

## Cara menjalankan

1. Di folder kerja sementara, bukan di repo: `npm install --ignore-scripts hyperframes`, lalu `hyperframes init . --example blank --skip-skills --non-interactive`. Setel `HYPERFRAMES_NO_TELEMETRY=1`.
2. Cari efek: `hyperframes catalog --json`. Pasang: `hyperframes add <nama>`.
3. Contoh yang sudah jadi: `contoh/hyperframes-produk.html`. Taruh video, suara, huruf, dan `gsap.min.js` di `assets/` (gsap diambil dari npm, bukan dari internet saat render).
4. `hyperframes check --json`, lalu `hyperframes snapshot --at ...` dan lihat gambarnya, baru `hyperframes render -f 30 --crf 15 --video-frame-format png --sdr`. Video 30 detik butuh sekitar 2 menit; jalankan di latar.
5. Suara akhirnya diambil utuh dari versi yang sudah beres, bukan dari hasil render.

## Pelajaran

- Render dulu video dasar tanpa kartu yang akan digambar HyperFrames, supaya tulisan tidak dobel.
- Daftar bahan: kotak subtitle melebar menjadi kartu, tiap baris dicentang saat disebut, lalu mengecil lagi menjadi subtitle. Subtitle bahan dimatikan selama kartu tampil.
- Jangan menganimasikan `clipPath` langsung: sudutnya mendadak kotak. Animasikan variabel CSS (`--a`, `--b`).
- Kartu penutup harus habis satu gambar sebelum layar hitam.
- Kilau cukup sekali lewat dan tipis. Kartu pembuka sudah utuh di detik 0 dan hilang di detik 2.
- Subtitle dengan stabilo yang meluncur dari kata ke kata: huruf putih di bawah, salinan huruf gelap di dalam stabilo, posisi dan lebarnya variabel CSS (`--x`, `--w`). Beri jarak antar kata 1,5 kali biasa supaya stabilonya tidak menyentuh kata sebelah.
- Cerita dua orang ("kukira bapaknya, ternyata anaknya"): kartu dengan dua sosok dan tanda yang berpindah tepat saat namanya disebut. Kata "ternyata" boleh memenuhi layar sekitar 0,6 detik, sekaligus menutup pergantian kamera dan mata yang merem.
- Mata orang di b-roll juga harus terbuka. Lihat dari dekat, bukan dari lembar kecil: kacamata yang memantulkan laptop kelihatan seperti merem.
- B-roll berbaju atau berlatar putih: beri bayangan gelap tipis di belakang subtitle.
- Render HyperFrames dimulai hanya setelah video dasarnya benar-benar baru. Cek jam filenya, jangan mengandalkan tulisan di log.
- Sambungan jeda yang tangannya berbayang: suaranya tetap, gambarnya dipotong di saat tangan diam dan mata terbuka (cari dua gambar yang paling mirip), lalu dihaluskan ulang.
- Saat menggabung suara, jangan pakai `-shortest`: satu gambar hitam terakhir ikut hilang.

Status: contoh ProtaBumin dan contoh Leo (cerita anak bawa bapaknya) dikirim 26 Desember 2026, menunggu jawaban pemilik. Video Leo kedua (fokus dua topik) dikirim 27 Desember 2026, juga belum dijawab tegas. Pemilik bilang tidak cocok: kembali ke `rakit.py`, tinggal hapus isian `kartu`.
