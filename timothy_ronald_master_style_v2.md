# TIMOTHY RONALD MASTER EDITING BLUEPRINT (V2 — ZERO-OMISSION EDITION)

> **Sumber Referensi:** `clipperclip_video_no_watermark_hd.mp4` (`57.97s`, `1080×720`, `30fps`)  
> **Tujuan:** Panduan wajib yang harus diikuti 100% tanpa ada elemen yang terlewat setiap kali membuat video klip bergaya Timothy Ronald (`@clipperclip388`) di GitHub / pipeline FFmpeg / Labs Studio / CapCut / Premiere.

---

## 1. Spesifikasi Teknis & Audio

| Parameter | Nilai Wajib | Catatan |
|---|---|---|
| **Resolusi / Rasio** | `1080×720` (`3:2`) atau `1280×720` (`16:9`) | Referensi asli memakai **`3:2` (`1080×720`)** — sedikit lebih tinggi di layar HP dibanding `16:9` |
| **Frame Rate** | `30 fps` konstan | Semua B-roll & talking head wajib dikonversi ke `30fps` |
| **Durasi Ideal** | `20–60 detik` | Potong seluruh jeda sunyi/napas panjang (`silencedetect -34dB`) |
| **Audio Mean Volume** | **`-13.7 dB`** (target `-14 LUFS`) | Suara vokal harus tebal, jernih, dan menonjol |
| **Audio Peak** | **`0.0 dB`** (limiter di `-0.5 s/d -1.5 dB`) | Jangan pelan, jangan clipping |
| **BGM / Atmosfer** | Musik gelap/dramatis/tension tipis di bawah vokal | Boleh tambah *whoosh* halus saat masuk B-roll & *boom/thud* saat angka besar/hook muncul |
| **Codec Export** | `H.264 (yuv420p)` + `AAC 128–192kbps 48kHz stereo` | Tambah `-movflags +faststart` agar ringan & cepat diputar di HP |

---

## 2. Tipografi & Gaya Subtitle (Wajib Presisi — Jangan Ada yang Tertinggal)

### A. Jenis Font & Casing
- **Font:** **Tall Condensed Extra Bold / Black Sans-Serif** — contoh: **`Bebas Neue`**, **`Oswald Bold`**, **`Anton`**, atau **`DIN Condensed Bold`** *(bukan font lebar/bulat!)*.
- **Casing:** **100% HURUF BESAR (`ALL CAPS`)**.
- **Spasi & Proporsi:** Tinggi, rapat, tegas, ukuran besar agar langsung terbaca di layar HP tanpa zoom.

### B. Sistem Warna & Efek Glow (WAJIB!)
1. **Teks Utama (Netral):** Putih murni **`#FFFFFF`** + *drop shadow / outer glow* hitam lembut di belakangnya agar selalu tajam di atas B-roll terang maupun gelap.
2. **Kata Kunci / Emosi / Angka / Hook:** Merah menyala **`#FF1F1F`** (atau `#EF4444`) **DENGAN SOFT RED OUTER GLOW / BLOOM** (bukan merah flat!) — buat dengan menduplikasi layer teks merah + blur halus (Gaussian blur 6–12px) di belakang teks tajam.
3. **Outline:** Tipis & bersih (hitam `1.5–3px`) atau mengandalkan soft black shadow tebal supaya efek glow merah tetap bersinar alami.

### C. 4 Pola Animasi & Penempatan Subtitle
| Pola | Kapan Dipakai | Detail Visual |
|---|---|---|
| **1. Hook Angka/Kata Raksasa (Center Chest)** | `0.00s` pembukaan & penutup | Satu kata/angka raksasa merah menyala (`2027`, `DUIT?`, `INTROVERT`) tepat di tengah dada pembicara, pop-in cepat (`115% → 100%` dalam ~180ms). |
| **2. Stacked Dual-Line (Fade-Up & Dim)** | Talking head & B-roll kalimat panjang | Baris 1 muncul putih → saat baris 2 masuk di bawahnya, baris 1 **tetap sedikit terlihat tapi meredup/turun opacity/blur** sehingga terasa mengalir dan berlapis. |
| **3. Giant Red Overlap (Punch Override)** | Kata penekanan kuat (*"MENINGKAT"*, *"DI 2026"*) | Kata kunci merah ukuran lebih besar **menimpa tepat di tengah** di atas baris teks putih sebelumnya yang diblur/diredam. |
| **4. Asymmetric Negative-Space (Rata Kiri)** | Saat subjek/wajah ada di sisi kanan frame (contoh: *reaction shot* film atau tangan pembicara menunjuk ke kiri) | Teks merah **rata kiri (`left-aligned`)** di ruang gelap kosong di sebelah kiri frame — **JANGAN** menutupi wajah/mata subjek. |

---

## 3. Struktur Visual & Jenis B-Roll (100% Wajib Video Bergerak / Motion)

**Aturan Emas:** **DILARANG** pakai foto diam yang asal tempel. Semua B-roll wajib **video bergerak / animasi halus**, berwarna **Hitam-Putih (Monokrom) Kontras Tinggi** (`hue=s=0`, kontras `1.20–1.28`, vignette gelap).

### 4 Kategori B-Roll yang Dipakai di Video Referensi:
1. **B-Roll Simbolik / Literal Gelap (B&W):**
   - Menyesuaikan **persis kata demi kata** yang sedang diucapkan saat itu (bukan acak/tebing generik!).
   - Contoh dari referensi:
     - *"tahun yang berat"* → siluet kawanan gagak terbang & bulu jatuh
     - *"fenomena"* → pusaran badai/vortex hitam-putih
     - *"PHK meningkat"* → kerumunan orang gelap motion-blur
     - *"ga punya kerjaan"* → pria duduk sendirian di kursi gudang gelap di bawah **satu lampu gantung**
     - *"AI / kecerdasan buatan"* → otak 3D transparan + DNA helix + percikan saraf
     - *"ga punya kerjaan lagi"* → siluet pria ber-hoodie menghadap laut gelap
     - *"lari lebih cepet"* → sosok/serigala berlari kencang dengan motion-blur
2. **Motion Background Geometris Gelap:**
   - Garis cahaya vertikal bergerak & grid abstrak (`#0A0A0A`) saat masuk ke kalimat transisi / janji video (*"dan gua bikin video ini biar lu semua bisa siapin diri lu"*).
3. **B-Roll Pop-Culture / Film Reaction (B&W):**
   - Potongan ekspresi film ikonik (contoh referensi: Tobey Maguire / Spider-Man hitam menoleh tenang) untuk daftar poin emosional yang menampar (*"orang tua lu semakin tua / tabungan tipis / gaji tetep sama"*).
4. **Layar Grid Gelap (`#090909`):**
   - Kanvas hitam dengan garis grid tipis (`48×48px` `#1E1E1E`) + vignette untuk analogi/logika/punchline tajam (*"bukan treadmill / lari lebih cepet biar ga mundur"*).

---

## 4. Peta Timeline Detik-demi-Detik (Referensi Asli `57.97s`)

| Waktu | Layer Visual | Teks / Subtitle | Warna & Posisi |
|---|---|---|---|
| `00:00` | Talking head langsung (tanpa intro kosong) | **`2027`** | Merah glow raksasa, tengah dada |
| `00:01–00:02` | B&W gagak terbang + bulu jatuh | `MENURUT GUA BAKAL JADI` / **`TAHUN YANG BERAT`** | Putih atas + merah glow bawah |
| `00:03–00:05` | Garis cahaya vertikal gelap bergerak | **`DAN GUA BIKIN VIDIO INI`** → `BIAR LU SEMUA BISA SIAPIN DIRI LU` | Merah glow lalu blur-swap ke putih |
| `00:06–00:10` | Talking head | `GUA ADA LIAT FENOMENA` / `YANG MENARIK YA` / **`DI 2027 INI`** | Condensed putih stack + merah akhir |
| `00:11` | B&W vortex/pusaran badai | **`FENOMENA APA ITU?`** | Merah glow tengah |
| `00:12–00:14` | B&W kerumunan gelap motion-blur | `KITA LIHAT SEKARANG PHK TUH MULAI` → **`MENINGKAT`** | Putih → ditimpa merah raksasa |
| `00:15–00:17` | B&W pria di kursi bawah 1 lampu gantung | `JADI JUMLAH ORANG YANG GA PUNYA KERJAAN` → **`DI 2026`** | Putih + angka besar merah tumpuk |
| `00:18–00:20` | Talking head | `DAN KALO KITA LIHAT` / `PERKEMBANGAN DARI SISI TEKNOLOGI` | Condensed putih stack |
| `00:21–00:24` | B&W otak 3D + DNA + saraf bercahaya | **`YAITU AI`** → `KECERDASAN BUATAN ITU` / **`SIGNIFIKAN DAN LUAR BIASA`** | Merah → putih + merah |
| `00:25–00:28` | Talking head | `KETIKA GUA COBAIN YA` ... **`GPT INI 6,3 ASTRA`** | Putih → merah glow |
| `00:29–00:30` | B&W pria hoodie hadap laut gelap | `GUA TAU KEBANYAKAN` → **`BAKAL GA PUNYA KERJAAN LAGI`** | Putih → merah glow |
| `00:31–00:35` | B&W *reaction shot* film (wajah kanan) | **`ORANG TUA LU...` / `TABUNGAN LU...` / `DAN GAJI LU...`** | **Merah glow, rata kiri** |
| `00:36–00:39` | Talking head (tangan gerak kanan) | **`SETIAP BULAN`** → **`SETIAP MINGGU`** | **Merah glow, rata kiri** |
| `00:40–00:43` | B&W lari motion-blur + siluet jalan | `LU AKAN NGERASA LU HARUS` → `LARI LEBIH` **`CEPET GITU`** | Putih → putih + merah glow |
| `00:44–00:48` | Kanvas grid gelap `#090909` | `UNTUK BUKAN CUMAN DIEM YA` → **`JADI BUKAN TREADMILL`** → **`GA MUNDUR BANGET`** | Putih + merah glow tengah |
| `00:49–00:55` | Talking head | `DAN BAKAL BANYAK...` → **`DAN 2 TAHUN LALU`** → `YA DARI 2025` / `SETAHUN INI 2026` | Stacked putih + merah |
| `00:56–00:57` | **Talking head di-BLUR (Gaussian)** | `DAN AKAN TERJADI DI TAHUN` / **`2027`** | Putih tajam + **merah raksasa tajam** (loop ke `00:00`!) |

---

## 5. Resep FFmpeg Siap Pakai (Untuk GitHub / Script Otomatis)

### Grading B-Roll Monokrom Kontras Tinggi
```bash
hue=s=0,eq=contrast=1.22:brightness=-0.10:gamma=0.95,vignette=PI/4
```
*(Kalau klip sumber sudah gelap seperti mic/studio, naikkan `brightness=0.04–0.06` dan `gamma=1.25–1.45` agar tekstur tetap jelas.)*

### Gaussian Blur Penutup (Loop ke Opening Hook)
```bash
gblur=sigma=12
```
*(Aktifkan hanya pada `1.2–1.8 detik` terakhir sebelum teks penutup tajam ditampilkan di atasnya.)*

### Efek Audio Standar Timothy Style
```bash
loudnorm=I=-14:TP=-1.5:LRA=11
```

---

## 6. Checklist Wajib Sebelum Render / Upload

- [ ] Pembukaan `0.00s` langsung wajah & suara pembicara + **1 kata/angka hook merah besar**?
- [ ] Semua B-roll **video bergerak asli** (bukan foto diam), monokrom kontras tinggi, **persis sesuai kata yang diucapkan**?
- [ ] Tidak ada wajah/mata yang ketutup teks (pakai rata kiri/negative space saat subjek di kanan)?
- [ ] Font **tall condensed bold ALL CAPS** dengan **soft black shadow** (putih) + **soft red outer glow** (merah)?
- [ ] Ada minimal 1 **layar grid gelap `#090909`** untuk punchline/analogi?
- [ ] Penutup ada **blur talking head + kata kunci merah tajam** (loop mulus ke awal) atau **fade to black** bersih?
- [ ] Loudness audio di kisaran **`-14 LUFS`** dan file MP4 ringan untuk HP?
