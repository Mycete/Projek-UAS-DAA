# 01 — Analisis Kasus Nyata & Spesifikasi Sistem Antrean Wahana Bermain

## 1. Konteks Domain & Latar Belakang Masalah Nyata
Taman hiburan modern (*theme park*) umumnya menyediakan fasilitas jalur cepat (*Fast-Track / VIP*) di samping jalur antrean standar (*Reguler*) pada wahana-wahana populer yang memiliki kapasitas kereta terbatas ($K$ kursi per pemberangkatan/kloter). Pada setiap siklus operasi wahana (satu kloter keberangkatan), petugas gerbang (*ride dispatch operator*) harus memutuskan kombinasi pengunjung dari kedua jalur tersebut untuk mengisi $K$ kursi yang tersedia.

Dalam praktik operasional di lapangan, manajemen taman hiburan menghadapi konflik kepentingan tiga arah (*three-way operational trade-off*):
1. **Ekspektasi Pemegang Tiket VIP:** Pengunjung VIP membayar tarif tiket premium untuk memperoleh prioritas pemuatan kursi secara signifikan lebih cepat dibandingkan pengunjung Reguler, sekaligus dibedakan berdasarkan tingkat urgensi atau paket prioritas internal (`priority_score`).
2. **Hak Layanan & Keadilan Pengunjung Reguler:** Pengunjung Reguler harus dilayani secara adil berdasarkan urutan kedatangan (*First-In, First-Out* / FIFO). Apabila gelombang pengunjung VIP datang berturut-turut dalam jumlah besar (*VIP Flood*), jalur Reguler tidak boleh terhenti total (*starvation*) hingga berjam-jam.
3. **Efisiensi Kapasitas Wahana (*Work-Conserving Utilization*):** Setiap kursi kosong yang ikut diberangkatkan saat masih ada pengunjung yang mengantre di peron merupakan pemborosan kapasitas (*throughput loss*) yang menurunkan kepuasan pengunjung secara keseluruhan.

---

## 2. Identifikasi Pemangku Kepentingan (*Stakeholders*) & Kebutuhan Fungsional

| Pemangku Kepentingan | Peran dalam Sistem | Kebutuhan & Sasaran Utama |
| :--- | :--- | :--- |
| **Operator Gerbang Wahana** (*Ride Dispatch Operator*) | Mengatur buka-tutup gerbang jalur VIP dan Reguler pada setiap kloter pemberangkatan | Aturan alokasi kuota yang deterministik, otomatis beralih ke mode prioritas Reguler saat batas waktu tunggu tercapai, dan otomatis mengisi kursi kosong dari jalur lain. |
| **Manajer Operasional Taman** (*Park Operations Manager*) | Mengevaluasi *Service Level Agreement* (SLA), okupansi wahana, dan kepuasan pelanggan | Memastikan *Starvation Violations* = 0 kasus, *Seat Utilization Rate* mendekati 100%, serta skor keadilan (*Jain's Fairness Index*) tetap tinggi di atas 0,90. |
| **Pengunjung VIP** (*Fast-Track Pass*) | Mengakses wahana melalui jalur khusus dengan tingkat prioritas `priority_score` ($1..10$) | Mendapatkan waktu tunggu rata-rata (*Average Waiting Time*) mendekati $0$ kloter serta penghormatan urutan skor prioritas. |
| **Pengunjung Reguler** (*Standard Ticket*) | Mengantre pada jalur umum berdasarkan waktu kedatangan fisik | Jaminan batas atas waktu tunggu maksimum (*Bounded Waiting*) $\le T + 1$ kloter meskipun terjadi lonjakan pengunjung VIP. |

---

## 3. Rumusan Masalah & Kegagalan Pendekatan Konvensional
Permasalahan utama yang diselesaikan dalam proyek ini adalah:
> *"Bagaimana merancang algoritma penjadwalan pemberangkatan kloter pada wahana berkapasitas $K$ kursi yang mampu memberikan prioritas berbasis skor bagi pengunjung VIP, mencegah terjadinya starvation pada jalur Reguler saat terjadi VIP Flood, serta memaksimalkan tingkat keterisian kursi pada setiap kloter?"*

Apabila sistem menggunakan pendekatan konvensional tunggal, muncul kelemahan struktural berikut:
- **Kegagalan *Strict Priority Queue* Murni:** Seluruh kursi selalu diberikan kepada VIP selama antrean VIP tidak kosong. Pada skenario *VIP Flood* (misalnya 7–10 VIP baru datang setiap kloter), pengunjung Reguler mengalami *indefinite postponement* (*starvation*) dan tidak pernah berangkat.
- **Kegagalan *Single FIFO Queue* Murni:** Seluruh pengunjung digabung dalam satu antrean tunggal berdasarkan waktu datang. Pendekatan ini menghapus sepenuhnya keunggulan tiket VIP karena pengunjung VIP yang datang 1 menit setelah rombongan besar Reguler harus ikut mengantre di belakang.
- **Kegagalan *Static Ratio Dispatch* Tanpa *Cross-Filling*:** Mengunci kursi secara kaku (misalnya 7 kursi hanya boleh untuk VIP dan 3 kursi hanya untuk Reguler). Jika hanya ada 2 VIP dan 10 Reguler di peron, 5 kursi VIP dibiarkan berangkat kosong padahal pengunjung Reguler mengantre.

---

## 4. Spesifikasi Entitas Data, Input & Output Sistem

### 4.1 Model Entitas Pengunjung (`Visitor` pada `src/models.py`)
Setiap pengunjung yang memasuki sistem direpresentasikan sebagai objek `Visitor` dengan atribut dan kontrak validasi berikut:

| Nama Atribut | Tipe Data | Keterangan & Aturan Validasi |
| :--- | :--- | :--- |
| `id` | `str` | Kode unik identitas pengunjung (contoh: `"V01"` untuk VIP, `"R01"` untuk Reguler). |
| `nama` | `str` | Nama lengkap pengunjung untuk pelacakan manifest penumpang kloter. |
| `tipe_tiket` | `str` | Kategori tiket, dinormalisasi ke huruf kapital dan divalidasi hanya bernilai `"VIP"` atau `"REGULER"`. |
| `waktu_masuk` | `int` | Menit/satuan waktu kedatangan pengunjung ke area antrean wahana ($\ge 0$). |
| `priority_score` | `int` | Tingkat urgensi tiket VIP ($1..10$, nilai **lebih kecil** berarti **prioritas lebih tinggi**). Untuk tiket Reguler diisi nilai default `99`. |
| `kloter_masuk` | `int` | Nomor kloter pertama kali pengunjung terdaftar masuk ke struktur antrean wahana. |
| `kloter_berangkat` | `Optional[int]` | Nomor kloter saat pengunjung berhasil naik ke kereta wahana (`None` selama masih mengantre). |
| `jalur_kursi` | `str` | Label mekanisme pemuatan kursi (`"VIP_UTAMA"`, `"REG_UTAMA"`, `"CROSS_FILL_VIP"`, `"CROSS_FILL_REG"`, atau `"SINGLE_FIFO"`). |
| `waiting_kloter` | `int` *(property)* | Metrik waktu tunggu individual yang dihitung sebagai $\max(0, \text{kloter\_berangkat} - \text{kloter\_masuk})$. |

### 4.2 Parameter Konfigurasi Sistem (`AgingBatchDispatcher` & `DualQueueAgingSimulator`)
- **`kapasitas_wahana` ($K = 10$):** Jumlah total kursi tersedia dalam satu kali pemberangkatan kereta wahana.
- **`rasio_vip` ($R_V = 7$):** Alokasi kursi standar untuk jalur VIP pada `MODE_NORMAL` (70% kapasitas).
- **`rasio_reguler` ($R_R = 3$):** Alokasi kursi standar untuk jalur Reguler pada `MODE_NORMAL` (30% kapasitas), dengan invarian $R_V + R_R = K$.
- **`threshold_aging` ($T = 3$):** Batas maksimum jumlah kloter berturut-turut di mana antrean Reguler boleh menyisakan pengunjung tertahan sebelum sistem mengaktifkan `MODE_KEADILAN (AGING ACTIVE)`.

### 4.3 Spesifikasi Output Sistem (`BatchLog` & `data/output_simulation_log.json`)
Pada setiap kloter $t$, sistem menghasilkan catatan snapshot `BatchLog` yang menyimpan:
- Metadata kloter: `kloter`, `mode_operasi`, `aging_counter_awal`, `aging_counter_akhir`, `kuota_vip`, dan `kuota_reguler`.
- Rincian muatan: `vip_terangkut`, `reguler_terangkut`, `cross_fill_ke_vip`, `cross_fill_ke_reguler`, `sisa_vip`, `sisa_reguler`, serta daftar manifest `penumpang`.
- Rekapitulasi akhir pada `data/output_simulation_log.json` berisi perbandingan 9 metrik utama antara **Dual-Queue + Aging** dan **Baseline Single FIFO**.

---

## 5. Batasan Sistem (*Constraints*) & Kriteria Keberhasilan
1. **Jaminan Bebas Starvation (*Zero Starvation*):** Tidak boleh ada satu pun pengunjung Reguler yang menunggu lebih dari $T + 1$ kloter (`starvation_violations == 0`).
2. **Penjadwalan *Work-Conserving*:** Kereta wahana tidak boleh menyisakan kursi kosong selama total pengunjung yang mengantre di kedua jalur masih berjumlah $\ge K$.
3. **Efisiensi Kompleksitas Algoritma:** Setiap penyisipan/pengambilan pada jalur VIP harus berjalan dalam waktu logaritmik $O(\log n_V)$ dan jalur Reguler dalam waktu konstan $O(1)$.
4. **Integritas Data & Validasi Input:** Sistem wajib menolak parameter rasio yang tidak berjumlah sama dengan $K$, kapasitas $\le 0$, atau tipe tiket di luar `{"VIP", "REGULER"}` dengan melempar `ValueError`.
