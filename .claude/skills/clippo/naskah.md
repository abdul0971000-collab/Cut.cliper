# Naskah

Naskah = rencana seluruh video, detik per detik, ditulis dan dicek **sebelum** videonya dibuat. Memperbaiki naskah cuma hitungan detik; memperbaiki video jadi 15 sampai 25 menit.

Pemilik cukup mengirim video. Yang lain dikerjakan di sini tanpa bertanya: hook, tulisan, kartu, b-roll, zoom, caption, lagu, dan jam tayang. Yang boleh ditanya cuma dua: campaign yang benar-benar tidak jelas, dan izin menyalin file Drive.

## Urutan menulis

1. **Dengarkan** seluruh ucapan, lalu tulis satu kalimat: *apa yang bikin orang mau menonton ini sampai habis?* Tidak ketemu, atau isinya kembar dengan yang sudah tayang: jangan diedit, bilang ke pemilik.
2. **Awal.** Mulai dari kalimat yang memuat inti hook, sebelum detik 1,5. Pengantar dibuang, artinya tetap.
3. **Hook** satu baris (dua hanya kalau tidak muat) dari kata yang memang diucapkan (`gaya.md`).
4. **Gambar.** Tandai tiap 2 sampai 4 detik: orangnya, b-roll, atau kartu. Tidak ada bagian sepi lebih dari 5 detik, dan orangnya tetap terlihat minimal 80 sampai 85%.
5. **Kata besar** satu saja, di kalimat terkuat dekat akhir.
6. **Akhir.** Kata terakhir selesai dulu, baru hitam.
7. **Cek**, betulkan, cek lagi sampai `NASKAH LULUS`. Baca tabelnya dari atas sebagai penonton: detik mana kamu mau pergi? Ubah di situ.

## Memilih kartu

| Ucapannya | Pakai |
|---|---|
| Menyebut dua atau tiga hal ("akun film, akun podcast") | kartu `pilihan`: gambar kecil yang menyala saat disebut |
| Sesuatu bertambah ("makin banyak penontonnya") | kartu `batang`: batang tumbuh saat disebut |
| Satu kata atau kalimat paling kuat | `besar`: dua baris paling banyak |
| Benda atau kegiatan yang bisa dilihat | b-roll video |
| Perasaan, cerita sedih | jangan pakai kartu, biarkan wajahnya terlihat |

Kartu paling banyak dua per video. Kartu tidak boleh menambah angka atau klaim yang tidak diucapkan.

## Isian tambahan

Semua isian di `gaya.md` tetap berlaku. Isian `kartu` (boleh `[]`) menyalakan gaya kartu. Contoh lengkap: `contoh/naskah-leo.json`.

```json
"kartu": [
  {"dari": 1.24, "sampai": 4.86, "jenis": "pilihan", "isi": [
    {"nama": "Akun film", "ikon": "film", "kata": "film"},
    {"nama": "Akun podcast", "ikon": "mik", "kata": "podcast"}]}
]
```

- `kata` = kata yang diucapkan di antara `dari` dan `sampai`; di saat itu isinya menyala.
- `ikon`: film, mik, orang, hp, uang, jam, kerja, ide, play, centang, silang, akar, dahan, batang, daun.
- `besar`: `teks` harus memuat semua kata yang diucapkan selama ia tampil.
- `isi` di `broll`: keterangan singkat gambarnya, supaya tabel naskah enak dibaca.
- `sub_y` dan `hook_y` tidak perlu diisi. Subtitle 2 sampai 4 kata dibagi otomatis; tanda baca di `kata.json` memutus baris.

## Perintah

`P=~/.cache/clippo/v/bin/python`, semua dari folder kerja sementara.

```bash
$P alat/naskah.py cek ISIAN.json FOLDER
$P alat/naskah.py jadi ISIAN.json FOLDER HASIL.mp4
$P alat/naskah.py lihat ISIAN.json FOLDER 1.2,3.4
```

- `cek` mencetak tabel naskah dan menyimpannya di `ISIAN-naskah.md`.
- `jadi` mengecek dulu, lalu menghaluskan, membuat gambar dasar, menggambar tulisan, menggabung, dan QC. Jalankan di latar. Yang berubah cuma tulisan (`hook`, `kartu`, `besar`): gambar dasarnya dipakai lagi, jadi cuma sekitar 5 menit.
- `lihat` memotret detik tertentu tanpa membuat video, sesudah `jadi` pernah jalan.
- `Tidak menyinggung` berstatus `LIHAT`: baca kalimatnya. Membandingkan negara, bangsa, atau kelompok orang = jangan dipakai.

`NASKAH LULUS` belum berarti videonya lulus. QC, buka gambar QC, dan `pemeriksa` tetap wajib.
Video yang **sudah punya subtitle** tidak memakai cara ini: ikuti `rakit.py` di Alur edit.
