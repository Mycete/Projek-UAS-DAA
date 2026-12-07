# 04 — Trace Eksekusi Detail, Pembuktian Invariant & Analisis Kompleksitas

## 1. Trace Eksekusi Skenario Normal (`data/visitors_normal.json`)
Dataset `visitors_normal.json` terdiri dari **17 pengunjung** (`7 VIP` dan `10 REGULER`) yang datang pada `waktu_masuk = 0` (10 orang) dan `waktu_masuk = 1` (7 orang).

- **Kloter 01 (`waktu_batas = 0`):**
  - Pengunjung masuk: 4 VIP (`V01[p=1]`, `V02[p=2]`, `V03[p=3]`, `V04[p=2]`) dan 6 Reguler (`R01` s.d. `R06`).
  - Evaluasi Aging: `aging_counter = 0 < 3` $\rightarrow$ **`MODE_NORMAL`** (`kuota_vip = 7`, `kuota_reguler = 3`).
  - Pemuatan Utama: Seluruh 4 VIP diambil dari `VIPMinHeapQueue` dengan urutan skor prioritas: `V01 (1), V02 (2), V04 (2), V03 (3)`. Kemudian 3 Reguler (`R01, R02, R03`) diambil dari `RegulerFIFOQueue`.
  - *Greedy Cross-Filling:* Tersisa $10 - 7 = 3$ kursi kosong. Karena `VIPMinHeapQueue` kosong dan `RegulerFIFOQueue` masih memiliki 3 orang, sistem mengalihkan 3 kursi tersebut ke Reguler (`R04, R05, R06` berlabel `CROSS_FILL_REG`).
  - Status Akhir Kloter 01: Muatan `10/10` kursi penuh, `sisa_vip = 0`, `sisa_reguler = 0`, `aging_counter` tetap `0`.

- **Kloter 02 (`waktu_batas = 1`):**
  - Pengunjung masuk: 3 VIP (`V05[p=1]`, `V06[p=3]`, `V07[p=2]`) dan 4 Reguler (`R07` s.d. `R10`).
  - Evaluasi Aging: **`MODE_NORMAL`** (`kuota_vip = 7`, `kuota_reguler = 3`).
  - Pemuatan Utama & *Cross-Filling*: 3 VIP berangkat sesuai urutan skor (`V05, V07, V06`), 3 Reguler (`R07, R08, R09`) mengisi kuota utama, dan `R10` mengisi 1 kursi melalui `CROSS_FILL_REG`. Total muatan `7/7` (seluruh sisa pengunjung terangkut tanpa menunggu).

---

## 2. Trace Eksekusi Skenario Ekstrem VIP Flood (`data/visitors_vip_flood.json`)
Dataset `visitors_vip_flood.json` menguji ketahanan sistem terhadap gelombang masuk **34 pengunjung** (`24 VIP` dan `10 REGULER`), di mana setiap menit datang 7 pengunjung VIP sekaligus.

| Kloter | Mode Operasi | Counter (`Awal -> Akhir`) | VIP Terangkut (Urutan Min-Heap) | Reguler Terangkut | Cross-Fill | Sisa Antrean Akhir |
| :---: | :--- | :---: | :--- | :--- | :---: | :---: |
| **01** | `MODE_NORMAL` | `0 -> 1` | **7:** `V01(1), V02(2), V03(2), V04(3), V05(3), V06(4), V07(4)` | **3:** `R01, R02, R03` | `0` | `VIP=0, REG=2` (`R04, R05`) |
| **02** | `MODE_NORMAL` | `1 -> 2` | **7:** `V08(2), V12(2), V09(3), V13(3), V10(4), V14(4), V11(5)` | **3:** `R04, R05, R06` | `0` | `VIP=0, REG=2` (`R07, R08`) |
| **03** | `MODE_NORMAL` | `2 -> 3` | **7:** `V15(2), V19(2), V16(3), V20(3), V17(4), V21(4), V18(5)` | **3:** `R07, R08, R09` | `0` | `VIP=0, REG=1` (`R10`) |
| **04** | `MODE_KEADILAN (AGING ACTIVE)` | `3 -> 0` | **3:** `V22(2), V23(3), V24(4)` *(via Cross-Filling)* | **1:** `R10` | `CF->VIP: 3` | `VIP=0, REG=0` *(Habis)* |

### Analisis Titik Kritis pada Trace VIP Flood:
1. **Pengurutan Prioritas Dinamis di Kloter 02 & 03:** Perhatikan pada Kloter 02 bahwa `V12` (`priority_score=2`) otomatis diangkat oleh *Binary Min-Heap* mendahului `V09` (`priority_score=3`), `V10` (`priority_score=4`), dan `V11` (`priority_score=5`) meskipun `V12` memiliki indeks ID lebih besar. Hal yang sama terjadi pada `V19` (`priority_score=2`) di Kloter 03.
2. **Aktivasi Mekanisme *Aging* di Kloter 04:** Pada akhir Kloter 03, masih tersisa 1 pengunjung Reguler (`R10`), sehingga `aging_counter` naik dari `2` menjadi `3` (menyentuh `threshold_aging = 3`). Saat Kloter 04 dimulai, `evaluate_quota()` mendeteksi `aging_counter >= 3` dan segera mengaktifkan **`MODE_KEADILAN (AGING ACTIVE)`** (`kuota_vip = 0, kuota_reguler = 10`) sambil mereset `aging_counter` ke `0`.
3. **Sinergi *Greedy Cross-Filling* di Kloter 04:** Setelah `R10` masuk mengisi 1 kursi utama Reguler, masih tersisa 9 kursi kosong. Mekanisme *Greedy Cross-Filling* segera menarik ketiga VIP yang baru tiba (`V22, V23, V24`) melalui jalur `CROSS_FILL_VIP` sehingga tidak ada satu pun VIP yang tertunda ke Kloter 05.
4. **Distribusi Waktu Tunggu (`waiting_kloter`):**
   - Seluruh 24 pengunjung VIP berangkat pada kloter kedatangannya ($W_i = 0$ kloter).
   - Pada jalur Reguler, 5 pengunjung (`R01, R02, R03, R06, R09`) berangkat langsung ($W_i = 0$) dan 5 pengunjung (`R04, R05, R07, R08, R10`) hanya menunggu tepat $1$ kloter ($W_i = 1$). Tidak ada satu pun pengunjung yang menunggu melebihi ambang $T = 3$ kloter.

---

## 3. Pembuktian Formal Invariant Sistem

### Teorema 1: Invariant *Bounded Waiting* (Jaminan Bebas Starvation)
> **Pernyataan:** Untuk setiap pengunjung Reguler $r$ yang masuk pada kloter $k_0$, waktu tunggu maksimum hingga diberangkatkan memenuhi $W(r) \le T + \lceil |Q_R(k_0)| / K \rceil$ kloter, dengan batas tunggu per siklus kloter tertahan tidak pernah melampaui $T = 3$ kloter berturut-turut.

**Bukti:**
Misalkan pada akhir kloter $t$, antrean Reguler tidak kosong ($|Q_R(t)| > 0$). Berdasarkan aturan `update_aging_counter()`, nilai `aging_counter` bertambah secara monoton sebesar $+1$ setiap kali $|Q_R(t)| > 0$. Karena `aging_counter` bernilai bilangan bulat non-negatif, setelah paling banyak $T$ kloter berturut-turut di mana antrean Reguler menyisakan pengunjung, kondisi `aging_counter >= T` pasti terpenuhi pada awal kloter ke-$(t + T)$. Pada kloter tersebut, `evaluate_quota()` menetapkan `kuota_vip = 0` dan `kuota_reguler = K`, sehingga hingga $K$ pengunjung Reguler terdepan pada FIFO Deque wajib diberangkatkan tanpa dapat didahului oleh kedatangan VIP baru sebanyak apa pun. $\blacksquare$

### Teorema 2: Invariant *Work-Conserving Dispatch* (Utilitas Kursi Maksimal)
> **Pernyataan:** Pada setiap kloter $t$, jumlah penumpang yang diberangkatkan $M_t$ selalu memenuhi $M_t = \min(K, |H_V(t)| + |Q_R(t)|)$.

**Bukti:**
Misalkan $v_{\text{ambil}} = \min(\text{kuota\_vip}, |H_V|)$ dan $r_{\text{ambil}} = \min(\text{kuota\_reguler}, |Q_R|)$, dengan $\text{kuota\_vip} + \text{kuota\_reguler} = K$. Setelah pemuatan utama, sisa kursi adalah $s = K - (v_{\text{ambil}} + r_{\text{ambil}}) \ge 0$. Tahap *Greedy Cross-Filling* mengambil $\min(s, |Q_R'|)$ dari sisa antrean Reguler dan kemudian $\min(s', |H_V'|)$ dari sisa antrean VIP. Apabila setelah kedua langkah tersebut masih terdapat $s'' > 0$, maka haruslah $|Q_R'| = 0$ dan $|H_V'| = 0$, yang berarti seluruh pengunjung yang mengantre di kedua jalur telah terangkut seluruhnya. Sebaliknya, jika total pengunjung mengantre $\ge K$, maka $s'' = 0$ dan $M_t = K$. $\blacksquare$

---

## 4. Analisis Kompleksitas Waktu & Ruang Asimtotik
Misalkan $N = N_V + N_R$ adalah total seluruh pengunjung, dengan $N_V$ pengunjung VIP, $N_R$ pengunjung Reguler, dan $K = 10$ kapasitas wahana konstan:

| Tahap / Operasi Algoritma | Struktur Data / Fungsi | Kompleksitas Per Operasi | Frekuensi Eksekusi | Total Biaya Asimtotik |
| :--- | :--- | :---: | :---: | :---: |
| Pengurutan awal kedatangan (`pool`) | Timsort (`sorted`) | $O(N \log N)$ | $1\times$ di awal | $O(N \log N)$ *(atau $O(N)$ jika input sudah terurut waktu)* |
| Penyisipan VIP (`VIPMinHeapQueue.push`) | Binary Min-Heap (`heapq`) | $O(\log N_V)$ | $N_V$ kali | $O(N_V \log N_V)$ |
| Penyisipan Reguler (`RegulerFIFOQueue.push`) | Doubly-Ended Queue (`deque`) | $O(1)$ | $N_R$ kali | $O(N_R)$ |
| Evaluasi & Update Aging (`AgingBatchDispatcher`) | Variabel skalar `aging_counter` | $O(1)$ | $B = \lceil N/K \rceil$ kloter | $O(N / K) = O(N)$ |
| Pemuatan VIP (`VIPMinHeapQueue.pop`) | Binary Min-Heap (`heapq`) | $O(\log N_V)$ | $N_V$ kali | $O(N_V \log N_V)$ |
| Pemuatan Reguler (`RegulerFIFOQueue.pop`) | Doubly-Ended Queue (`deque`) | $O(1)$ | $N_R$ kali | $O(N_R)$ |

- **Kompleksitas Waktu Total (Fase Antrean & Dispatching):**
  $$T_{\text{dispatch}}(N_V, N_R) = O(N_V \log N_V + N_R) = O(N \log N_V)$$
  - *Best-Case ($\Omega(N)$):* Terjadi apabila seluruh pengunjung bertipe Reguler ($N_V = 0$), sehingga seluruh operasi antrean menggunakan `deque` dalam waktu $O(1)$.
  - *Worst-Case ($O(N \log N)$):* Terjadi apabila seluruh pengunjung bertipe VIP ($N_V = N$), sehingga setiap penyisipan dan ekstraksi memicu penyeimbangan pohon *Binary Min-Heap* setinggi $\lfloor \log_2 N \rfloor$.
- **Kompleksitas Ruang (*Space Complexity*):**
  $$S(N) = O(N_V) + O(N_R) + O(B) = \Theta(N)$$
  Seluruh struktur data hanya menyimpan referensi objek `Visitor` secara linear terhadap jumlah total pengunjung $N$.
