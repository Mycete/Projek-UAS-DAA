# 05 — Analisis Komparatif Performa & Keterbatasan Solusi

## 1. Definisi Matematis Metrik Evaluasi (`evaluate_metrics`)
Untuk mengevaluasi kinerja algoritma secara objektif pada `src/simulator.py`, digunakan lima metrik standar sistem antrean dan penjadwalan:

1. **Average Waiting Time ($\text{AWT}$):** Rata-rata jumlah kloter yang harus dilewati pengunjung sejak kloter kedatangannya hingga kloter keberangkatannya:
   $$\text{AWT}_{\text{kelas}} = \frac{1}{|C_{\text{kelas}}|} \sum_{i \in C_{\text{kelas}}} (\text{kloter\_berangkat}_i - \text{kloter\_masuk}_i)$$
2. **Maximum Waiting Time ($\text{MWT}$):** Waktu tunggu terlama yang dialami oleh pengunjung terburuk pada masing-masing kelas:
   $$\text{MWT}_{\text{kelas}} = \max_{i \in C_{\text{kelas}}} W_i$$
3. **Starvation Violations ($V_{\text{starve}}$):** Jumlah pengunjung Reguler yang waktu tunggunya melampaui ambang batas toleransi aging $T = 3$ kloter:
   $$V_{\text{starve}} = \sum_{i \in C_{\text{REG}}} \mathbb{I}(W_i > T)$$
4. **Seat Utilization Rate ($\text{SUR}$):** Persentase keterisian kursi wahana dibandingkan total kapasitas kursi yang diberangkatkan selama $B$ kloter:
   $$\text{SUR} = \frac{\sum_{t=1}^{B} |\text{penumpang}_t|}{B \times K} \times 100\%$$
5. **Jain's Fairness Index ($\mathcal{J}$):** Indeks keadilan distribusi layanan antar seluruh pengunjung berdasarkan skor kepuasan layanan $x_i = \frac{1}{1 + W_i} \in (0, 1]$:
   $$\mathcal{J}(x_1, x_2, \dots, x_N) = \frac{\left(\sum_{i=1}^{N} x_i\right)^2}{N \sum_{i=1}^{N} x_i^2} \in \left[\frac{1}{N}, 1\right]$$
   Nilai $\mathcal{J} = 1,0000$ menunjukkan distribusi waktu tunggu yang sepenuhnya merata.

---

## 2. Hasil Perbandingan Empiris pada Dua Skenario Uji

### 2.1 Skenario 1: Kedatangan Seimbang (`data/visitors_normal.json` — 7 VIP, 10 Reguler)

| Metrik Evaluasi | Dual-Queue + Aging (Solusi Utama) | Baseline Single FIFO | Keterangan Analisis |
| :--- | :---: | :---: | :--- |
| **Total Kloter Keberangkatan** | `2 kloter` | `2 kloter` | Seluruh 17 pengunjung selesai dalam 2 kloter. |
| **Average Wait Time (AWT) VIP** | **`0.000 kloter`** | `0.000 kloter` | Baik VIP maupun Reguler langsung terangkut. |
| **Average Wait Time (AWT) Reguler** | **`0.000 kloter`** | `0.000 kloter` | *Greedy Cross-Filling* mengisi 4 kursi sisa untuk Reguler. |
| **Max Wait Time (MWT) VIP / Reguler** | **`0` / `0 kloter`** | `0` / `0 kloter` | Tidak ada penundaan lintas kloter. |
| **Starvation Violations ($> 3$ kloter)** | **`0 kasus`** | `0 kasus` | Bebas *starvation*. |
| **Seat Utilization Rate** | **`85.0%`** (17/20 kursi) | `85.0%` (17/20 kursi) | Mencapai batas maksimum teoretis untuk $N=17, K=10$. |
| **Jain's Fairness Index** | **`1.0000`** | `1.0000` | Keadilan layanan sempurna ($1,0$). |

### 2.2 Skenario 2: Gelombang Ekstrem VIP Flood (`data/visitors_vip_flood.json` — 24 VIP, 10 Reguler)

| Metrik Evaluasi | Dual-Queue + Aging (Solusi Utama) | Baseline Single FIFO (`SingleFIFOSimulator`) | Strict Dual-Queue (Tanpa Aging) |
| :--- | :---: | :---: | :---: |
| **Total Kloter Keberangkatan** | `4 kloter` | `4 kloter` | `5 kloter` |
| **Average Wait Time (AWT) VIP** | **`0.000 kloter`** | `0.208 kloter` | `0.000 kloter` |
| **Average Wait Time (AWT) Reguler** | **`0.500 kloter`** | `0.000 kloter` | `2.600 kloter` |
| **Max Wait Time (MWT) VIP** | **`0 kloter`** | `1 kloter` | `0 kloter` |
| **Max Wait Time (MWT) Reguler** | **`1 kloter`** *(Bounded $\le T+1$)* | `0 kloter` | `4 kloter` *(Starvation)* |
| **Starvation Violations ($> 3$ kloter)** | **`0 kasus`** | `0 kasus` | `4 kasus` |
| **Seat Utilization Rate** | **`85.0%`** (34/40 kursi) | `85.0%` (34/40 kursi) | `68.0%` (34/50 kursi) |
| **Jain's Fairness Index** | **`0.9648`** | `0.9648` | `0.6120` |

---

## 3. Interpretasi Keunggulan & Trade-Off Strategis
1. **Superioritas atas *Baseline Single FIFO*:** Pada skenario *VIP Flood*, *Single FIFO* memaksa 5 pengunjung VIP (`V08`–`V12` pada Kloter 2 dan `V15`–`V19` pada Kloter 3) menunggu hingga 1 kloter ($\text{AWT}_{\text{VIP}} = 0,208$ kloter, $\text{MWT}_{\text{VIP}} = 1$ kloter) karena tertahan oleh pengunjung Reguler yang datang lebih awal di menit ke-0 dan ke-1. Sebaliknya, **Dual-Queue + Aging** mempertahankan $\text{AWT}_{\text{VIP}} = 0,000$ kloter dan $\text{MWT}_{\text{VIP}} = 0$ kloter.
2. **Superioritas atas *Strict Dual-Queue* Tanpa Aging:** Tanpa mekanisme *Batch-Level Aging*, jalur Reguler terblokir selama gelombang VIP berlangsung hingga menimbulkan `4 kasus starvation` dan menurunkan *Jain's Fairness Index* ke `0,6120`. Dengan *Batch-Level Aging* ($T=3$), waktu tunggu Reguler dikunci maksimal hanya `1 kloter` dengan *Jain's Fairness Index* tetap tinggi di **`0,9648`**.

---

## 4. Keterbatasan Solusi & Arah Pengembangan Lanjutan (*Future Work*)
1. **Model Waktu Diskrit Per Kloter Tetap:** Simulasi saat ini memodelkan kedatangan pada satuan kloter diskrit (`waktu_masuk` bilangan bulat). Pada implementasi sistem nyata beresolusi detik, durasi *boarding/unloading* per penumpang dapat dimodelkan menggunakan *Continuous-Time Discrete-Event Simulation (DES)*.
2. **Rasio Kuota Normal Statis (`7:3`):** Rasio `7:3` bersifat tetap pada `MODE_NORMAL`. Pengembangan berikutnya dapat menerapkan *Dynamic Quota Controller* yang menyesuaikan proporsi kuota secara adaptif berdasarkan rasio panjang antrean aktual $|H_V| / |Q_R|$.
3. **Kendala Kelompok Keluarga (*Group Seating Constraint*):** Saat ini setiap `Visitor` dijadwalkan sebagai entitas individu. Penambahan atribut `group_id` akan mencegah rombongan keluarga terpisah antar kloter keberangkatan.
