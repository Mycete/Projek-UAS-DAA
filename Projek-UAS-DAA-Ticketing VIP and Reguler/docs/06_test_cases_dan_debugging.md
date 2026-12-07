# 06 — Rencana Pengujian Otomatis (Test Cases) & Log Debugging

## 1. Strategi & Cakupan Pengujian (`tests/test_simulation.py`)
Untuk memastikan kebenaran fungsional, ketahanan terhadap kasus batas (*boundary & edge cases*), serta pencegahan regresi kode, seluruh modul algoritma diuji menggunakan kerangka `unittest` (kompatibel penuh dengan `pytest`) yang mencakup lima kategori pengujian:
- **Unit Testing Struktur Data:** Menguji isolasi `VIPMinHeapQueue` dan `RegulerFIFOQueue`.
- **Functional Testing:** Menguji rasio pemuatan normal `7 VIP : 3 Reguler`.
- **Boundary Testing:** Menguji transisi tepat saat `aging_counter == threshold_aging` ($T=3$).
- **Edge-Case Testing:** Menguji *Greedy Cross-Filling* dua arah saat salah satu antrean kosong.
- **Regression & Negative Validation Testing:** Menguji reset `aging_counter` saat antrean Reguler kosong dan penolakan input ilegal.

---

## 2. Matriks Spesifikasi Kasus Uji Otomatis

| ID Uji | Nama Fungsi Pengujian | Skenario & Input Uji | Keluaran yang Diharapkan (*Expected*) | Status |
| :--- | :--- | :--- | :--- | :---: |
| **UT-01** | `test_min_heap_vip_priority_order` | Menyisipkan 3 VIP (`V02[p=3]`, `V01[p=1]`, `V03[p=2]`) ke `VIPMinHeapQueue` secara acak. | Urutan `pop()` adalah `["V01", "V03", "V02"]` sesuai `priority_score` terkecil. | **PASS** |
| **UT-02** | `test_fifo_queue_reguler_order` | Menyisipkan `R01` lalu `R02` ke `RegulerFIFOQueue`. | Urutan `pop()` adalah `["R01", "R02"]` sesuai disiplin FIFO ketat. | **PASS** |
| **TC-01** | `test_normal_dispatch_7_3_tc01` | Simulasi 10 VIP + 10 Reguler tiba bersamaan pada `waktu_masuk=0`. | Kloter 1 berjalan dalam `MODE_NORMAL`, mengangkut `(7 VIP, 3 Reguler)`, sisa 7 Reguler menaikkan `aging_counter` menjadi `1`. | **PASS** |
| **TC-02** | `test_aging_activation_on_vip_flood_tc02` | Gelombang *VIP Flood* (21 VIP + 15 Reguler pada `waktu_masuk=0`) selama 4 kloter. | Setelah Kloter 3 mencapai `aging_counter == 3`, Kloter 4 mengaktifkan `MODE_KEADILAN (AGING ACTIVE)` dengan kuota `(0 VIP, 10 Reguler)` dan mereset counter ke `0`. | **PASS** |
| **TC-03 & TC-04** | `test_cross_filling_both_directions_tc03_tc04` | (a) 2 VIP + 12 Reguler;<br>(b) 12 VIP + 1 Reguler. | (a) 5 kursi VIP kosong diisi Reguler (`2 VIP, 8 REG, CF->REG=5`);<br>(b) 2 kursi Reguler kosong diisi VIP (`9 VIP, 1 REG, CF->VIP=2`). | **PASS** |
| **REG-01** | `test_aging_counter_reset_when_reguler_empty_regression` | Kloter 1 menyisakan 1 Reguler (`counter=1`), Kloter 2 mengangkut habis sisa Reguler (`sisa_reg=0`), Kloter 3 kedatangan gelombang baru. | `aging_counter` di akhir Kloter 2 wajib di-reset ke `0` sehingga Kloter 3 dimulai dengan `aging_counter_awal = 0`. | **PASS** |
| **TC-06** | `test_validation_guards_tc06` | Inisialisasi rasio tidak valid (`6 + 3 != 10`) dan pembuatan `Visitor` dengan `tipe_tiket="VVIP"`. | Sistem melempar `ValueError` pada kedua kasus input ilegal. | **PASS** |

---

## 3. Catatan Debugging & Resolusi Bug Selama Pengembangan

### Bug #1: Kegagalan Aktivasi Aging pada Batas Ambang (*Off-by-One Counter*)
- **Gejala:** Pada prototipe awal, penghitung `aging_counter` dinaikkan sebelum pemanggilan fungsi kebijakan kloter. Akibatnya, pada skenario *VIP Flood*, `MODE_KEADILAN` terpicu satu kloter terlalu dini pada Kloter 03 (`aging_counter` baru mencapai 2 kloter tertahan).
- **Akar Masalah:** Urutan pembaruan *state* tertukar dengan evaluasi kebijakan kloter.
- **Perbaikan:** Memisahkan siklus eksekusi kloter pada `src/simulator.py` dan `src/algorithms/aging_dispatcher.py` menjadi urutan eksplisit:
  1. `evaluate_quota()` di awal kloter (memeriksa `self.aging_counter >= self.threshold_aging`).
  2. `dispatch_batch()` untuk memuat penumpang.
  3. `update_aging_counter()` di akhir kloter setelah kursi terisi.

### Bug #2: Akumulasi `aging_counter` Palsu Saat Antrean Reguler Sempat Kosong
- **Gejala:** Ketika antrean Reguler sempat habis seluruhnya pada sebuah kloter lalu pengunjung Reguler baru datang beberapa kloter kemudian, sisa nilai `aging_counter` lama masih tersimpan dan memicu `MODE_KEADILAN` secara prematur.
- **Akar Masalah:** Method `update_aging_counter()` hanya memiliki blok `if len(reg_queue) > 0: self.aging_counter += 1` tanpa cabang `else`.
- **Perbaikan:** Menambahkan cabang `else: self.aging_counter = 0` di `AgingBatchDispatcher.update_aging_counter()` serta mengunci perilaku tersebut melalui *regression test* `test_aging_counter_reset_when_reguler_empty_regression`.

### Bug #3: `ModuleNotFoundError: No module named 'src'` Saat Eksekusi Langsung
- **Gejala:** Menjalankan `python tests/test_simulation.py` dari direktori root gagal menemukan paket `src` karena direktori kerja skrip berada di dalam subfolder `tests/`.
- **Perbaikan:** Menambahkan penyisipan `ROOT_DIR` ke `sys.path` pada bagian header `tests/test_simulation.py` dan `main.py` sehingga proyek dapat dieksekusi dari direktori mana pun tanpa konfigurasi `PYTHONPATH` tambahan.
