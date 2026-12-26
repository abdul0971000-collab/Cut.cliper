# Link YouTube

Pemilik mengirim link di chat, atau menaruhnya di tab **Link** di halaman "Markas klip" (cari lewat `list_artifacts`; datanya di `link/ID`, yang `status` = `antre` belum dikerjakan). Ia bilang "cek link" = kerjakan semua yang antre.

| Siapa | Tugas | Jatah |
|---|---|---|
| Claude | Memutuskan, mengedit, QC | sekitar 85% |
| Gemini | Menonton link, lewat `alat/tonton.py` | sekitar 15%, paling banyak 3 link sehari, satu kali panggil per link |
| ChatGPT | Pendapat kedua soal hook, dibuka pemilik sendiri dari Markas klip | 0% di sini. API-nya berbayar terpisah dari langganan |
| CapCut | Sentuhan akhir oleh pemilik di HP | 0%, belum ada sambungan resmi untuk Claude |

1. **Jenisnya.** Podcast atau bahan campaign: `momen`. "Edit kayak gini", "contoh": `gaya`. Tidak jelas: `momen`.
2. `$P alat/tonton.py momen|gaya LINK HASIL.json "catatan"`. Gagal: baca pesannya, jangan diulang terus, dan jangan mengarang isi video yang tidak ditonton.
3. **`momen`:** cocokkan dengan `pelajaran.md` dan video yang sudah naik, buang yang membandingkan negara atau kelompok, lalu kirim paling banyak 3 ke pemilik: menit, kalimat pertama, hook, alasannya. `skor` itu dugaan Gemini, bukan jumlah view.
4. **`gaya`:** bandingkan dengan `gaya.md`. Ambil paling banyak 2 hal yang belum kita punya, buat **satu contoh** dulu, baru dipakai setelah pemilik setuju.
5. Dari halaman: tulis balik ke dokumen yang sama lewat `db_write` `merge`: `{status: "jadi", judul, ringkas, momen}` atau `{…, gaya}`. Gagal: `{status: "gagal", ringkas: sebabnya}`.
6. **Videonya sendiri tidak diunduh dari YouTube.** Minta mentahannya: dari Clippo, Drive, atau potongan yang ia unggah. Setelah ada, lanjut ke Alur edit. Hanya video yang boleh diklip menurut campaign-nya.

Jumlah view video orang lain: cari lewat WebSearch, sebut sumbernya. Tidak ketemu = bilang tidak ketemu.

## Sambungan antar aplikasi (dicek 26 Desember 2026)

- **CapCut:** sambungan resminya hanya untuk ChatGPT dan Codex. Halaman resminya menulis "US only" (capcut.com/mcp/chatgpt), tapi pemilik melihat CapCut muncul di ChatGPT-nya; belum terbukti jalan sampai satu video dicoba. Dipakai untuk potong kasar video panjang saja: subtitle, zoom, b-roll, dan QC tetap di sini. Perintah siap salinnya di tab CapCut di Markas klip. Potong kasar gratis, subtitle dan pembuatan gambar atau video di sana memakai kredit. Di web dan HP hanya potong kasar dan cari template, lalu drafnya dibuka di CapCut. Pembuat sambungan lain (VectCutAPI dan turunannya) menulis draf untuk CapCut di komputer, jadi tidak cocok untuk pemilik yang hanya punya HP. Jangan pakai layanan yang meminta login CapCut di browser milik orang lain.
- **ChatGPT dan Gemini lewat Vercel AI Gateway:** satu pintu, bisa dipanggil dari alat Vercel di sesi ini (teks saja, tidak bisa mengirim video). Jatah gratisnya baru jalan setelah pemilik memasang kartu kredit, jadi tidak dipakai kecuali ia memintanya.
