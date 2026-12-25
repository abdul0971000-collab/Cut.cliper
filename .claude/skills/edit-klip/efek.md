# Gaya Gelap

Gaya milik kita sendiri: warna gelap hangat, zoom bergerak, kata besar, b-roll, dan efek. Alatnya `skrip/efek.py`.

| Platform | Status |
|---|---|
| Shorts | **Disetujui pemilik pada 25 Desember 2026**, lewat `contoh/efek-tegak.json`. **Gaya utama untuk semua Shorts.** Langsung kerjakan, jangan tanya soal gaya |
| TikTok, Instagram | belum pernah dilihat pemilik. Kirim satu contoh dulu, lalu tulis keputusannya di sini |

Shorts selalu memakai gaya ini, kecuali pemilik minta "gaya lama". TikTok dan Instagram hanya kalau pemilik menyebut gaya gelap, efek, atau b-roll.

## Susunan yang disetujui

1. Detik 0: wajah, mata terbuka, zoom keluar cepat, hook 2 detik.
2. Setiap frasa punya satu kata besar dan kata kecil di atas atau bawahnya. Satu frasa terpenting merah, sisanya putih.
3. B-roll 0.7 sampai 1.6 detik tepat saat bendanya disebut, lalu kembali ke wajah.
4. Zoom mendadak di kata yang ditekan.
5. Satu poster putih untuk istilah atau angka, keluar dengan kilat oranye.
6. Penutup: layar buram dan kutipan pendek yang diketik.
7. `warna` `"hangat"`, `pinggir` 0.8, suara asli tanpa efek suara dan tanpa musik.

## Podcast dengan beberapa orang

- Gambar lebar semua orang: dua kotak, tamu di atas dan host di bawah. Dua host: satu di atas, satu di bawah. Isi `adegan` dengan dua area berbanding 9:8. Teks otomatis pindah ke tengah.
- Kalimat host: `"siapa": "host"`, tulisannya kuning. Tamu putih atau merah.
- Pembuka tetap satu wajah besar dengan mata terbuka.

## Pilih efek dari ucapannya

| Yang diucapkan | Efek | Isian |
|---|---|---|
| Kalimat pembuka | Zoom keluar cepat | `adegan` dengan `"mundur"` |
| Penjelasan panjang | Zoom masuk pelan | `"maju"` |
| Kata yang ditekan | Zoom mendadak | `{"gerak": "hentak", "saat": detik}` |
| Kata inti kalimat | Satu kata besar, kata lain kecil di atas atau bawahnya | `kata` |
| Pindah topik | Kilat oranye | `kilat` |
| Istilah atau angka penting | Poster putih dengan lingkaran merah | `poster` |
| Benda atau tempat yang disebut | B-roll: potongan video atau gambar, 0.7 sampai 2 detik | `sisip` |
| Kalimat penutup | Layar buram, kutipan diketik | `kutipan` |

Pakai hanya efek yang cocok dengan ucapannya, jangan dipaksakan. Kilat paling banyak satu kali, poster satu kali, kutipan hanya di akhir.

## Cocok atau tidak

- **Belum ada subtitle:** semua efek boleh.
- **Sudah ada subtitle** (misalnya Leo): hanya zoom, `warna`, `pinggir`, `kilat`, dan `hook`. Jangan pakai `kata` atau `kutipan` karena menumpuk dengan subtitlenya. Isi `jaga` dengan kotak subtitle itu supaya zoom tidak memotongnya, dan `pinggir` paling besar 0.35.
- **Campaign:** kalau campaign melarang ubah warna atau tambah gambar, aturan campaign yang menang.
- **B-roll:** ambil dari bagian lain video campaign itu sendiri (suasana studio, orang yang sedang mendengarkan), buat dengan `skrip/broll.py`, atau pakai kiriman pemilik. Jangan mengambil dari video orang lain. Wajah pembicara tetap yang utama: detik 0 selalu wajah, dan b-roll paling banyak sekitar sepertiga video. Jangan memakai reaksi host dari momen lain seolah-olah menanggapi kalimat ini.
- **Musik:** tidak ditambahkan.

## Isian

Contoh lengkap: `contoh/efek-tegak.json`. Semua waktu memakai detik video mentah. `sumber`, `akhir`, `ruang`, `terang` sama seperti di `tiktok.md`.

| Isian | Arti |
|---|---|
| `ukuran` | `1200x720` untuk TikTok, `1080x1920` untuk Reels dan Shorts |
| `adegan` | `[mulai, selesai, [x, y, lebar, tinggi], gerak]`. Area harus sebanding dengan `ukuran`. Dua kotak: `[mulai, selesai, [[area atas], [area bawah]]]`, tanpa gerak. Gerak: `diam`, `mundur`, `maju`, `hentak`. Bisa diatur: `{"gerak": "maju", "kuat": 0.02, "pusat": [0.5, 0.38]}` |
| `warna` | `"hangat"`, `"tipis"`, atau angka 0 sampai 1 |
| `pinggir` | seberapa gelap pinggir dan bawah, 0 sampai 1 |
| `jaga` | `[kiri, atas, kanan, bawah]` di video mentah, selalu terlihat utuh |
| `hook`, `hook_y` | dua baris, hilang tepat 2 detik. Tegak: `hook_y` menurunkan teks (Reels 100). Mendatar: tinggi tengah kotak, biasanya 418 |
| `label`, `ajakan` | teks kecil di atas setelah hook hilang, dan pita merah di 3,5 detik terakhir. Isi sesuai campaign. Yugen wajib memakai keduanya, teksnya sama seperti di `gaya/shorts-yugen/GAYA.md` |
| `kata` | `dari`, `sampai`, `besar`, `atas` dan `bawah` `[[detik, "KATA"]]`, `masuk` (`naik`, `acak`, `robek`, `kedip`), `merah`, `siapa` (`host` untuk kuning), `y` (letak, 0 atas sampai 1 bawah) |
| `poster` | `dari`, `sampai`, `judul`, `kecil`, dan `angka` atau `gambar` (PNG tanpa latar) |
| `sisip` | `dari`, `sampai`, lalu salah satu: `gambar`; `video` dengan `ambil` (detik mulai); atau hanya `ambil` untuk mengambil dari video mentah yang sama. Boleh ditambah `area` `[x, y, lebar, tinggi]` dan `kuat` (zoom pelan, misalnya 0.06). Suara b-roll tidak pernah dipakai |
| `kilat` | daftar detik, taruh tepat di pergantian adegan |
| `kutipan` | `dari`, `sampai`, `teks`, `selesai_ucap` |
| `efek_suara` | `true` menambah suara angin, dentum, dan ketikan. **Kosongkan**, kecuali pemilik minta: ia pernah bilang suaranya jangan diubah |

B-roll buatan sendiri, dibuat sebelum `efek.py` dan disimpan di FOLDER video:

```bash
PYTHON skrip/broll.py piringan FOLDER/piringan.mp4 1.4 1080x1920   # album, lagu, musik
PYTHON skrip/broll.py bioskop  FOLDER/bioskop.mp4  1.8 1080x1920   # film, rilis, tayang
```

Untuk topik lain, tambahkan gambar baru di `broll.py` dengan cara yang sama. Hindari kata merah di atas gambar yang merah.

Untuk Reels, `y` kata besar paling rendah 0.6 supaya tidak tertutup tombol. Kata besar tidak boleh menutupi mulut atau mata: lihat lembar gambar, lalu geser `y`.

```bash
PYTHON skrip/efek.py ISIAN.json uji  FOLDER
PYTHON skrip/efek.py ISIAN.json jadi FOLDER HASIL.mp4
```

Setelah itu cek seperti biasa di `SKILL.md`, termasuk mata terbuka di detik 0. Waktu tiap kata diambil dari baris `KATA` di hasil `teks.py`. Baris itu hanya bisa dipakai untuk bahasa Indonesia dan Melayu. Untuk bahasa Inggris hasilnya kacau, jadi jalankan `teks.py VIDEO en MULAI SELESAI` per 3 sampai 5 detik dan pakai batas kalimatnya.
