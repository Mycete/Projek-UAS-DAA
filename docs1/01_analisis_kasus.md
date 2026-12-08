# 01 - Analisis Kasus (D01)

## 1. Konteks & Pengguna
- **Studi Kasus:** Manajemen Antrean Wahana Bermain (Theme Park Ride Queue Management).
- **Pengguna:** Operator wahana dan pengelola taman hiburan.

## 2. Problem Statement
Pada wahana dengan jalur Fast-Track (VIP) dan Reguler, lonjakan pengunjung VIP menyebabkan antrean Reguler mengalami *starvation* (waktu tunggu tak terbatas), sementara alokasi rasio kaku menyisakan kursi kosong saat salah satu antrean sepi.

## 3. Input, Output, Batasan & Kriteria Keberhasilan
- **Input:** Daftar pengunjung (`id`, `nama`, `tipe_tiket`, `waktu_masuk`, `tier_vip`) serta parameter wahana (`kapasitas_wahana`, `rasio_vip`, `rasio_reguler`, `threshold_aging`).
- **Output:** Log manifest penumpang per kloter keberangkatan, status aktivasi *Aging*, dan metrik waktu tunggu.
- **Batasan:** Kapasitas kereta tetap $K$ kursi per kloter; tidak ada pembatalan antrean di tengah jalan.
- **Kriteria Keberhasilan:** Okupansi kursi 100% selama total antrean $\ge K$, dan tidak ada pengunjung Reguler yang tertahan melebihi `threshold_aging` siklus penuh.
