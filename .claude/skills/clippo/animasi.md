# Animasi 3D dan telinga

Dipasang 30 Desember 2026 atas permintaan pemilik: "bisa dengerin audio dengan jelas" dan "animasi 3hd bagus kayak di komputer tapi ini hp". Pemilik cukup menyuruh lewat chat, komputer awan yang bekerja.

**Jangan membuat gambar atau video animasi sebelum pemilik bilang "buat".** Cerita milik pemilik tidak ditaruh di repo ini, karena repo ini terbuka untuk umum.

## Pasang

`bash alat/pasang.sh`, lalu `bash alat/pasang-3d.sh`. `B=~/.cache/clippo/blender/bin/python`.

## Alat

| Untuk | Perintah |
|---|---|
| Bunyi apa di detik berapa, sejernih apa | `$P alat/telinga.py FILE` |
| Buang dengung dan bising | `$P alat/telinga.py FILE bersih KELUAR.wav`. Jangan di suara Leo kecuali diminta |
| Suara jadi gerak mulut | `$P alat/mulut.py SUARA.wav mulut.json` |
| Tokoh bergerak, bicara, berkedip | `alat/tokoh3d.py`, dipanggil dari skrip Blender (`$B adegan.py`) |

## Tokoh

- **Kartun (KayKit, CC0):** Knight, Barbarian, Mage, Rogue, Rogue_Hooded, 76 gerakan. Mulut dan kelopak ditambahkan oleh `tokoh3d.py`. Mulut Knight tertutup helm, pakai `helm=False` kalau ia bicara.
- **Orang (Microsoft Rocketbox, MIT):** 4 tentara, 33 gerakan terpasang dari 115 tokoh dan 400-an gerakan. Bendera, nama, dan lambang satuan di seragam sudah dihapus `seragam.py`. Tokoh berseragam lain wajib dihapus lambangnya dulu. Tulis "Microsoft Rocketbox (MIT)" di keterangan video.

## Yang sudah diukur

- Penggambar `BLENDER_EEVEE` jalan tanpa kartu grafis: sekitar 14 detik per gambar 1920x1080 dengan tiga tokoh. `CYCLES` 28 detik, hasilnya hampir sama. Pakai EEVEE.
- Jadi 4 menit dengan 12 gambar per detik = 2.880 gambar, sekitar 11 jam. Buat per adegan, simpan tiap bagian.
- Pembersih suara: latar 3,30 jadi 4,23 dari 5 pada contoh yang sengaja dibuat bising. Semua kata tetap sama, tapi nilai suaranya turun sedikit (3,58 jadi 3,36). Jangan dipakai kalau suaranya sudah bersih.
- Pengenal bunyi diuji dengan desis, nada, kucing, tepukan, dan sirene: semuanya tertebak. Ia tidak bisa membedakan suara AI dari suara asli.
