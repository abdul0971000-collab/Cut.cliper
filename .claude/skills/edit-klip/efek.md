# Efek

Kemampuan tambahan milik kita sendiri untuk TikTok, Instagram, dan Shorts. Alatnya `skrip/efek.py`.

**Belum disetujui pemilik.** Pakai hanya kalau pemilik meminta efek atau gaya "gelap sinematik", dan kirim **satu contoh pendek** dulu. Kalau sudah disetujui, tulis keputusannya di sini. Tanpa permintaan itu, tetap pakai gaya di file platform.

## Pilih efek dari ucapannya

| Yang diucapkan | Efek | Isian |
|---|---|---|
| Kalimat pembuka | Zoom keluar cepat | `adegan` dengan `"mundur"` |
| Penjelasan panjang | Zoom masuk pelan | `"maju"` |
| Kata yang ditekan | Zoom mendadak | `{"gerak": "hentak", "saat": detik}` |
| Kata inti kalimat | Satu kata besar, kata lain kecil di atas atau bawahnya | `kata` |
| Pindah topik | Kilat oranye | `kilat` |
| Istilah atau angka penting | Poster putih dengan lingkaran merah | `poster` |
| Benda atau tempat yang disebut | Gambar sisipan | `sisip` |
| Kalimat penutup | Layar buram, kutipan diketik | `kutipan` |

Pilih 2 sampai 4 efek untuk satu klip. Kilat paling banyak satu kali, poster satu kali, kata besar sekitar satu per kalimat.

## Cocok atau tidak

- **Belum ada subtitle:** semua efek boleh.
- **Sudah ada subtitle** (misalnya Leo): hanya zoom, `warna`, `pinggir`, `kilat`, dan `hook`. Jangan pakai `kata` atau `kutipan` karena menumpuk dengan subtitlenya. Isi `jaga` dengan kotak subtitle itu supaya zoom tidak memotongnya, dan `pinggir` paling besar 0.35.
- **Campaign:** kalau campaign melarang ubah warna atau tambah gambar, aturan campaign yang menang.
- **Gambar sisipan:** buat sendiri atau pakai kiriman pemilik. Jangan mengambil dari video orang lain.
- **Musik:** tidak ditambahkan.

## Isian

Contoh lengkap: `contoh/efek-tegak.json`. Semua waktu memakai detik video mentah. `sumber`, `akhir`, `ruang`, `terang` sama seperti di `tiktok.md`.

| Isian | Arti |
|---|---|
| `ukuran` | `1200x720` untuk TikTok, `1080x1920` untuk Reels dan Shorts |
| `adegan` | `[mulai, selesai, [x, y, lebar, tinggi], gerak]`. Area harus sebanding dengan `ukuran`. Gerak: `diam`, `mundur`, `maju`, `hentak`. Bisa diatur: `{"gerak": "maju", "kuat": 0.02, "pusat": [0.5, 0.38]}` |
| `warna` | `"hangat"`, `"tipis"`, atau angka 0 sampai 1 |
| `pinggir` | seberapa gelap pinggir dan bawah, 0 sampai 1 |
| `jaga` | `[kiri, atas, kanan, bawah]` di video mentah, selalu terlihat utuh |
| `hook`, `hook_y` | dua baris, hilang tepat 2 detik. Tegak: `hook_y` menurunkan teks (Reels 100). Mendatar: tinggi tengah kotak, biasanya 418 |
| `kata` | `dari`, `sampai`, `besar`, `atas` dan `bawah` `[[detik, "KATA"]]`, `masuk` (`naik`, `acak`, `robek`, `kedip`), `merah`, `y` (letak, 0 atas sampai 1 bawah) |
| `poster` | `dari`, `sampai`, `judul`, `kecil`, dan `angka` atau `gambar` (PNG tanpa latar) |
| `sisip` | `dari`, `sampai`, `gambar` |
| `kilat` | daftar detik, taruh tepat di pergantian adegan |
| `kutipan` | `dari`, `sampai`, `teks`, `selesai_ucap` |
| `efek_suara` | `true` menambah suara angin, dentum, dan ketikan. **Kosongkan**, kecuali pemilik minta: ia pernah bilang suaranya jangan diubah |

Untuk Reels, `y` kata besar paling rendah 0.6 supaya tidak tertutup tombol. Kata besar tidak boleh menutupi mulut atau mata: lihat lembar gambar, lalu geser `y`.

```bash
PYTHON skrip/efek.py ISIAN.json uji  FOLDER
PYTHON skrip/efek.py ISIAN.json jadi FOLDER HASIL.mp4
```

Setelah itu cek seperti biasa di `SKILL.md`, termasuk mata terbuka di detik 0. Waktu tiap kata diambil dari baris `KATA` di hasil `teks.py`. Baris itu hanya bisa dipakai untuk bahasa Indonesia dan Melayu. Untuk bahasa Inggris hasilnya kacau, jadi jalankan `teks.py VIDEO en MULAI SELESAI` per 3 sampai 5 detik dan pakai batas kalimatnya.
