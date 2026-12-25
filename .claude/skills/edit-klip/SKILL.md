---
name: edit-klip
description: Use when pemilik mengirim video mentah, potongan podcast, atau link Google Drive untuk dijadikan klip, atau menyebut tiktok, ig, instagram, reels, shorts, potong video, edit, rapikan subtitle, hook, caption, hashtag, gaya gelap, efek, b-roll, atau campaign Clippo.
---

# Edit klip

Pemilik cukup mengirim video dan satu kata: **tiktok**, **ig**, atau **shorts**. Sisanya dikerjakan sendiri sampai video jadi. Balas dalam bahasa Indonesia yang singkat, tanpa istilah teknis.

## Pilih platform dulu

| Kata pemilik | Baca | Ukuran |
|---|---|---|
| tiktok, atau tidak menyebut apa pun | `tiktok.md` | 1200×720 mendatar |
| ig, instagram, reels | `instagram.md` | 1080×1920 tegak |
| shorts, youtube | `shorts.md` | 1080×1920 tegak |

Baca **satu** file saja, dan jangan campur gayanya. Lalu cari campaign-nya di `campaign.md`. Kalau campaign melarang platform yang diminta, katakan sebelum mengedit.

**Shorts selalu memakai Gaya Gelap** di `efek.md`. Untuk TikTok dan Instagram, baca `efek.md` hanya kalau pemilik menyebut gaya gelap, efek, atau b-roll.

Kalau aturan bertabrakan: aturan campaign, lalu permintaan terbaru pemilik, lalu skill ini, lalu file gaya lama di repo.

## Aturan tetap

Semua ini berasal dari koreksi pemilik.

- **WAJIB: di detik 0 mata pembicara terbuka jelas.** Berlaku untuk TikTok, Instagram, dan Shorts. Tertutup, setengah tertutup, atau sedang berkedip tidak boleh. Kalau tertutup, geser awal `adegan` pertama ke gambar yang matanya terbuka tanpa memotong kata pertama. Kalau kata pertama ikut terpotong, pilih kalimat pembuka lain.
- Hook hilang **tepat setelah 2 detik**, dan setelah itu tidak ada judul yang mengulang isi subtitle.
- Video yang **sudah punya subtitle**: subtitlenya tetap ada dan utuh, cukup dirapikan.
- Suara asli tidak diganti. Kalimat pertama dan terakhir utuh.
- Klip harus punya tambahan nyata (hook, zoom, subtitle rapi, potongan yang padat). Video yang hanya dipotong ukurannya bisa dianggap tidak orisinal dan tidak masuk FYP.
- Gaya yang belum pernah disetujui: kirim **satu contoh** dulu. Gaya yang sudah disetujui: langsung kerjakan, jangan tanya soal gaya.
- Angka penghasilan ditulis sebagai ucapan pembicara, bukan janji.

## Langkah

1. **Ambil video** (lihat bawah). Sambil menunggu, jalankan `bash skrip/siapkan.sh` di latar belakang, sekitar 2 menit. Python-nya nanti di `~/.cache/klip-alat/v/bin/python`, di bawah ini ditulis `PYTHON`. Pakai itu untuk **semua** skrip, termasuk `shorts.py`. Alamat `skrip/` dan `contoh/` dihitung dari folder skill ini.
2. **Ubah ke teks:** `PYTHON skrip/teks.py VIDEO id`. Video Malaysia pakai `ms`, Inggris pakai `en`.
3. **Lihat gambarnya:** buat lembar gambar, catat posisi wajah, pergantian kamera, dan subtitle asli paling bawah.
4. **Pilih momen.** Ambil yang paling banyak memenuhi: kalimat pertamanya sudah bikin penasaran, ada angka atau pernyataan berani, satu ide selesai tanpa perlu konteks, dan penutupnya kuat. Panjang wajar 30-50 detik, tetapi ikuti isi.
5. **Isi file JSON** sesuai file platform, jalankan mode `uji`, lalu lihat lembar gambarnya.
6. **Buat videonya** dengan mode `jadi`.
7. **Cek:** `PYTHON skrip/cek.py HASIL.mp4 UKURAN`, buka gambar `-awal.png` (detik 0, pastikan matanya terbuka) dan `-cek.png`, lalu jalankan `teks.py` pada **video jadi** dan cocokkan dengan subtitle. Perbaiki semua yang GAGAL.
8. **Kirim** videonya dengan caption dan hashtag dalam satu blok yang tinggal disalin. Sebut satu kalimat isi klip dan apa yang dirapikan. Aturan campaign yang belum ada di `campaign.md`: minta fotonya di akhir, jangan menahan pekerjaan.

## Mengambil video

| Asal | Cara |
|---|---|
| Diunggah ke chat | langsung pakai |
| Drive, sampai 10 MB | alat unduh Google Drive |
| Drive, lebih besar, sudah dibagikan lewat link | `curl -sSL "https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t"`, lalu pastikan ukurannya cocok |
| Muncul "Quota exceeded", atau file pribadi yang besar | **minta izin dulu**: salin satu file itu ke Drive pemilik, buka salinannya lewat link, unduh, langsung pindahkan salinannya ke sampah |
| Link YouTube, TikTok, atau IG | tidak bisa diunduh dari sini. Minta filenya |

Jangan mengubah atau menghapus file asli di Drive.

## Kesalahan yang pernah terjadi

| Terjadi | Cegah dengan |
|---|---|
| Suara mati setelah 3 detik padahal gambarnya bagus | jalankan `cek.py` dan `teks.py` pada video jadi |
| Subtitle asli terpotong saat gambar di-zoom | cari baris subtitle paling bawah, pilih area potong yang memuatnya |
| Kata di video mentah sudah terpotong di tepi | tutup lalu tulis ulang utuh (`tambal` dan `tulis`) |
| Subtitle adegan lama ikut pindah menutupi wajah | akhiri subtitle sebelum pergantian adegan |
| Video terbuka dengan mata pembicara tertutup | lihat `-awal.png` ukuran besar, jangan hanya lembar kecil |
| Gambar macet di tengah padahal suaranya lanjut | `cek.py` membandingkan panjang gambar dan video. Jangan kirim kalau GAGAL |
| Kalimat berikutnya keburu masuk di ujung | isi `akhir`, dan `ruang` untuk suara ruangan |

Repo ini publik: jangan simpan video, email, nama akun pribadi, penghasilan, atau kunci.
