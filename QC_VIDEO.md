# QC Video: cek wajib sebelum video dikirim

Video **belum boleh dikirim atau disimpan** sebelum semua poin wajib lolos.
Ada yang gagal: perbaiki, lalu cek ulang dari awal. Ada yang tidak bisa dicek: tulis apa adanya, jangan dibilang lolos.

**Kalau aturan bertabrakan, urutannya:** aturan campaign → permintaan terbaru pemilik → file ini → panduan gaya lama.

## 1. Sebelum mulai

- [ ] Foto aturan campaign sudah dibaca: platform, ukuran, durasi, hashtag, akun yang di-tag, minimal tayangan, tanggal berakhir.
- [ ] Aturannya belum ada: tanya dulu, jangan menebak.
- [ ] Bahannya video asli. Bukan video buatan AI.
- [ ] Bahannya masih mendatar dan belum ada teks yang menempel.

## 2. Ukuran

| Untuk | Ukuran |
|---|---|
| **TikTok** | **1200×720, mendatar** (disetujui pemilik, menggantikan 1080×720 di panduan lama) |
| Instagram Reels / YouTube Shorts | 1080×1920, ikuti file `Khusus Ig dan yutub` |

- [ ] Ukuran tepat sesuai tabel. Video TikTok **jangan** dibuat 9:16, kecuali campaign mewajibkan.
- [ ] Gambar dipotong di sisi, **tidak ditarik** sampai gepeng.
- [ ] Wajah pembicara tidak terpotong di pinggir.

## 3. Kata dan suara

- [ ] Kata pertama dan kata terakhir terdengar utuh.
- [ ] Kalimat penutup selesai, lalu ada jeda sekitar setengah detik.
- [ ] Suara asli pembicara tidak diganti. Yang diatur hanya volumenya, sekitar -14 LUFS.
- [ ] Sambungan potongan tidak mengubah arti ucapan.

## 4. Teks di layar

- [ ] Judul besar muncul di 3 detik pertama, maksimal 2 baris.
- [ ] Subtitle sama dengan ucapan. Nama orang dan merek dieja benar.
- [ ] Tidak ada huruf yang terpotong di pinggir.
- [ ] Teks tidak menutupi wajah, terutama mulut, dan tidak saling menumpuk. Cek khusus 5 detik pertama.
- [ ] Tidak ada janji penghasilan atau klaim kesehatan yang tidak diucapkan.

## 5. Caption dan hashtag

- [ ] Hashtag dan tag akun **disalin dari halaman campaign**, bukan dari catatan lama. Hashtag campaign bisa berubah.
- [ ] Caption cocok dengan isi video dan ditutup satu pertanyaan.

## 6. Sebelum disimpan

- [ ] Perintah cek di bawah sudah dijalankan pada **file jadi**, bukan file mentah.
- [ ] Lembar gambar (30 gambar) sudah dilihat satu per satu.
- [ ] Nama file jelas, contoh: `cara-nemu-momen-viral-1200x720.mp4`.
- [ ] Repo ini publik: tidak ada email, kata sandi, atau kunci API.
- [ ] Hasil QC dilaporkan ke pemilik: lolos, gagal, dan yang tidak bisa dicek.

## Saran (belum wajib)

Dari riset TikTok 24 Desember 2026, belum dipastikan pemilik:

- Durasi 40–50 detik.
- Teks putih besar, 1–3 kata sekali muncul, satu kata diberi warna.
- Hiasan dan video selingan sedikit saja.

## Perintah cek

```bash
qc() {
  f="$1"; ukuran="${2:-1200x720}"
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  u=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$f")
  fps=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$f")
  a=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$f")
  l=$(ffmpeg -hide_banner -nostats -i "$f" -af ebur128 -f null - 2>&1 | awk '$1=="I:"{v=$2} END{print v}')
  j=$(ffmpeg -hide_banner -nostats -i "$f" -af silencedetect=noise=-35dB:d=0.1 -f null - 2>&1 |
      awk -v d="$d" '/silence_start/{s=$NF} /silence_end/{e=$5} END{if(e!="" && e>=d-0.15) printf "%.2f",e-s; else print 0}')
  echo "== $f"
  [ "$u" = "$ukuran" ] && echo "LOLOS ukuran $u" || echo "GAGAL ukuran $u, harusnya $ukuran"
  [ "$fps" = "30/1" ] && echo "LOLOS 30 fps" || echo "GAGAL fps $fps"
  [ -n "$a" ] && echo "LOLOS ada suara" || echo "GAGAL tidak ada suara"
  awk -v l="$l" 'BEGIN{print (l>=-15 && l<=-13 ? "LOLOS" : "GAGAL") " volume " l " LUFS"}'
  awk -v j="$j" 'BEGIN{print (j>=0.3 ? "LOLOS" : "GAGAL") " jeda akhir " j " detik"}'
  awk -v d="$d" 'BEGIN{print (d>=40 && d<=50 ? "SESUAI" : "DI LUAR") " saran durasi: " d " detik"}'
  ffmpeg -v error -y -i "$f" -vf "fps=30/$d,scale=400:-2,tile=6x5" -frames:v 1 "${f%.mp4}-cek.png"
}
qc nama-video.mp4            # TikTok
# qc nama-video.mp4 1080x1920  # Reels / Shorts
```

Lembar gambar tersimpan di `nama-video-cek.png`. Lihat untuk mengecek poin 2 dan 4. File ini tidak perlu ikut disimpan ke GitHub.
