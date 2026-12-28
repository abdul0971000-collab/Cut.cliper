# Link YouTube

Pemilik mengirim link di chat, atau menaruhnya di tab **Link** di halaman "Markas klip" (cari lewat `list_artifacts`; datanya di `link/ID`, yang `status` = `antre` belum dikerjakan). Ia bilang "cek link" = kerjakan semua yang antre.

Susunan dari pemilik (26 Desember 2026): pemilik = bos, Claude = bos kedua yang membagi kerja dan mengecek hasilnya.

| Bagian | Pemegang menurut pemilik | Kalau ia belum bisa dipanggil |
|---|---|---|
| Menonton link YouTube, mengusulkan potongan (menit mulai dan selesai) | Gemini, lewat `alat/tonton.py`. Paling banyak 3 link sehari, satu panggilan per link | Tanpa kunci: ia menekan **Suruh Gemini** di tab Link, menempel perintahnya di aplikasi Gemini, lalu mengirim jawabannya ke chat. Jangan menyuruhnya mengurus kunci lagi kecuali ia yang bertanya. Jangan mengarang isi video |
| Memilih detik yang bikin betah | ChatGPT | Belum bisa dipanggil dari sini tanpa bayar: Claude yang memilih, dari ucapan yang sudah didengarkan |
| Mengedit halus seperti profesional | CapCut | Tidak bisa disuruh dari sini: alat edit kita sendiri, termasuk `alat/mulus.py` |
| QC akhir | Claude | Selalu Claude, juga untuk hasil yang datang dari ChatGPT atau CapCut |

**Jangan mengaku** Gemini, ChatGPT, atau CapCut sudah bekerja kalau yang mengerjakan Claude. Sebutkan siapa yang benar-benar mengerjakan.

**QC berlaku untuk siapa pun yang membuatnya.** Usulan potongan dicek: kalimatnya utuh, menitnya cocok dengan ucapan di video mentah. Video jadi: `periksa.py` dan dilihat sendiri. Belum profesional = balik ke pembuatnya, tidak dikirim ke pemilik.

1. **Jenisnya.** Podcast atau bahan campaign: `momen`. "Edit kayak gini", "contoh": `gaya`. Tidak jelas: `momen`.
2. **Lihat dulu bagian yang paling sering diputar ulang:** `bash alat/pasang-cocok.sh`, lalu `~/.cache/clippo/c/bin/python alat/ulang.py LINK`. Itu pilihan penonton sungguhan, jadi didahulukan di atas tebakan. Ditolak YouTube atau belum ada grafiknya: minta pemilik menggeser garis waktu di aplikasi YouTube dan mengirim screenshot grafiknya.
3. `$P alat/tonton.py momen|gaya LINK HASIL.json "catatan"`. Gagal: baca pesannya, jangan diulang terus, dan jangan mengarang isi video yang tidak ditonton.
4. **`momen`:** cocokkan dengan `pelajaran.md` dan video yang sudah naik, buang yang membandingkan negara atau kelompok, lalu kirim paling banyak 3 ke pemilik: menit, kalimat pertama, hook, alasannya. `skor` itu dugaan Gemini, bukan jumlah view.
5. **`gaya`:** bandingkan dengan `gaya.md`. Ambil paling banyak 2 hal yang belum kita punya, buat **satu contoh** dulu, baru dipakai setelah pemilik setuju.
6. Dari halaman: tulis balik ke dokumen yang sama lewat `db_write` `merge`: `{status: "jadi", judul, ringkas, momen}` atau `{…, gaya}`. Gagal: `{status: "gagal", ringkas: sebabnya}`.
7. **Videonya sendiri tidak diunduh dari YouTube.** Minta mentahannya: dari Clippo, Drive, atau potongan yang ia unggah. Setelah ada, lanjut ke Alur edit. Hanya video yang boleh diklip menurut campaign-nya.

Jumlah view video orang lain: cari lewat WebSearch, sebut sumbernya. Tidak ketemu = bilang tidak ketemu.

## Sambungan antar aplikasi (dicek 26 Desember 2026)

- **CapCut:** sambungan resminya hanya untuk ChatGPT dan Codex. Halaman resminya menulis "US only" (capcut.com/mcp/chatgpt), tapi pemilik melihat CapCut muncul di ChatGPT-nya; belum terbukti jalan sampai satu video dicoba. Dipakai untuk potong kasar video panjang saja: subtitle, zoom, b-roll, dan QC tetap di sini. Perintah siap salinnya di tab CapCut di Markas klip. Potong kasar gratis, subtitle dan pembuatan gambar atau video di sana memakai kredit. Di web dan HP hanya potong kasar dan cari template, lalu drafnya dibuka di CapCut. Pembuat sambungan lain (VectCutAPI dan turunannya) menulis draf untuk CapCut di komputer, jadi tidak cocok untuk pemilik yang hanya punya HP. Jangan pakai layanan yang meminta login CapCut di browser milik orang lain.
- **ChatGPT dan Gemini lewat Vercel AI Gateway:** satu pintu, bisa dipanggil dari alat Vercel di sesi ini (teks saja, tidak bisa mengirim video). Jatah gratisnya baru jalan setelah pemilik memasang kartu kredit, jadi tidak dipakai kecuali ia memintanya.
