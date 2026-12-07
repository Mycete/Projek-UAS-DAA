# 03 — Arsitektur Perangkat Lunak Modular & Desain Algoritma

## 1. Arsitektur Modular & Struktur Direktori
Proyek `UAS-DAA-DualQueue-Aging-v2` dirancang menggunakan prinsip *Separation of Concerns* dengan memisahkan lapisan **Model Data (`src/models.py`)**, lapisan **Algoritma & Struktur Data Inti (`src/algorithms/`)**, lapisan **Orkestrator Simulasi & Metrik (`src/simulator.py`)**, serta lapisan **Pengujian Otomatis (`tests/test_simulation.py`)**.

```text
UAS-DAA-DualQueue-Aging-v2/
├── data/
│   ├── visitors_normal.json             # Dataset skenario kedatangan seimbang (17 pengunjung)
│   ├── visitors_vip_flood.json          # Dataset skenario lonjakan VIP Flood (34 pengunjung)
│   └── output_simulation_log.json       # Artefak hasil simulasi & perbandingan metrik (JSON)
├── docs/                                # Dokumentasi teknis lengkap (01 s.d. 07)
├── src/
│   ├── algorithms/                      # Paket khusus implementasi algoritma & struktur data
│   │   ├── __init__.py
│   │   ├── min_heap_vip.py              # Class VIPMinHeapQueue (Binary Min-Heap)
│   │   ├── fifo_queue_reguler.py        # Class RegulerFIFOQueue (FIFO Deque)
│   │   └── aging_dispatcher.py          # Class AgingBatchDispatcher (Aging + Cross-Filling)
│   ├── __init__.py
│   ├── models.py                        # Dataclass Visitor & BatchLog
│   └── simulator.py                     # DualQueueAgingSimulator, SingleFIFOSimulator & evaluate_metrics
├── tests/
│   ├── __init__.py
│   └── test_simulation.py               # 7 unit, boundary, edge-case, dan regression tests
├── main.py                              # Entry point eksekusi simulasi & penyimpanan log JSON
├── README.md                            # Ringkasan dokumentasi repositori
└── requirements.txt                     # Spesifikasi dependensi pengujian (pytest)
```

---

## 2. Diagram Alur Kerja Sistem (4 Tahap Per Kloter)

```text
                        [ Pool Pengunjung Terurut (waktu_masuk, id) ]
                                             │
                                             ▼
                 ┌───────────────────────────────────────────────────────┐
                 │  TAHAP 1: ARRIVAL INGESTION & QUEUE ROUTING           │
                 │  • Jika antrean kosong & pool[idx].waktu_masuk > t-1: │
                 │    lompatkan kloter t = pool[idx].waktu_masuk + 1     │
                 │  • Masukkan pengunjung dengan waktu_masuk <= t - 1:   │
                 │    - VIP     ──► VIPMinHeapQueue.push()   [O(log n_V)]│
                 │    - REGULER ──► RegulerFIFOQueue.push()  [O(1)]      │
                 └───────────────────────────┬───────────────────────────┘
                                             │
                                             ▼
                 ┌───────────────────────────────────────────────────────┐
                 │  TAHAP 2: EVALUASI KEBIJAKAN AGING (evaluate_quota)   │
                 │  • Cek: aging_counter >= threshold_aging (T=3)        │
                 │         AND len(reg_queue) > 0 ?                      │
                 │    ├── YA    ──► MODE_KEADILAN (AGING ACTIVE)         │
                 │    │             kuota_vip = 0, kuota_reguler = 10    │
                 │    │             reset aging_counter = 0              │
                 │    └── TIDAK ──► MODE_NORMAL                          │
                 │                  kuota_vip = 7, kuota_reguler = 3     │
                 └───────────────────────────┬───────────────────────────┘
                                             │
                                             ▼
                 ┌───────────────────────────────────────────────────────┐
                 │  TAHAP 3: DISPATCH & GREEDY CROSS-FILLING             │
                 │  1. Pop hingga kuota_vip dari VIPMinHeapQueue         │
                 │     (jalur_kursi = "VIP_UTAMA")                       │
                 │  2. Pop hingga kuota_reguler dari RegulerFIFOQueue    │
                 │     (jalur_kursi = "REG_UTAMA")                       │
                 │  3. Hitung sisa_kursi = K - len(penumpang)            │
                 │     • Jika sisa_kursi > 0 & len(reg_queue) > 0:       │
                 │       isi dari reg_queue ("CROSS_FILL_REG")           │
                 │     • Jika sisa_kursi > 0 & len(vip_heap) > 0:        │
                 │       isi dari vip_heap ("CROSS_FILL_VIP")            │
                 └───────────────────────────┬───────────────────────────┘
                                             │
                                             ▼
                 ┌───────────────────────────────────────────────────────┐
                 │  TAHAP 4: PEMBARUAN STATE & LOGGING                   │
                 │  • Set p.kloter_berangkat = t untuk semua penumpang   │
                 │  • Jika len(reg_queue) > 0: aging_counter += 1        │
                 │    Else                   : aging_counter = 0         │
                 │  • Simpan snapshot ke BatchLog, lanjut ke kloter t+1  │
                 └───────────────────────────────────────────────────────┘
```

---

## 3. Kontrak Kelas & Validasi (*Design by Contract*)
1. **`VIPMinHeapQueue` (`src/algorithms/min_heap_vip.py`):**
   - `push(visitor)`: Memvalidasi `visitor.tipe_tiket == "VIP"` lalu menyisipkan tuple `(priority_score, waktu_masuk, id, visitor)` ke `self._heap` menggunakan `heapq.heappush`.
   - `pop()`: Mengangkat elemen akar *Min-Heap* dengan biaya $O(\log n_V)$ dan melempar `IndexError` jika antrean kosong.
   - `peek()`: Mengembalikan objek `Visitor` berprioritas tertinggi tanpa menghapusnya ($O(1)$).
2. **`RegulerFIFOQueue` (`src/algorithms/fifo_queue_reguler.py`):**
   - `push(visitor)`: Memvalidasi `visitor.tipe_tiket == "REGULER"` lalu menambahkan ke ujung kanan `collections.deque` ($O(1)$).
   - `pop()`: Mengeluarkan elemen paling depan via `popleft()` ($O(1)$).
3. **`AgingBatchDispatcher` (`src/algorithms/aging_dispatcher.py`):**
   - Menerapkan *guard clauses* pada `__init__`: menolak `kapasitas_wahana <= 0`, rasio negatif, `rasio_vip + rasio_reguler != kapasitas_wahana`, atau `threshold_aging <= 0`.
   - Memisahkan logika kebijakan (`evaluate_quota`), eksekusi pemuatan (`dispatch_batch`), dan transisi *state* (`update_aging_counter`) agar setiap tahap dapat diuji secara terisolasi.

---

## 4. Pseudocode Formal Algoritma Utama

```text
ALGORITHM DualQueueAgingSimulation(visitors, K=10, ratio_vip=7, ratio_reg=3, T=3)
INPUT : visitors (daftar objek Visitor), K (kapasitas kereta), ratio_vip, ratio_reg, T (ambang aging)
OUTPUT: logs (daftar BatchLog), completed (daftar Visitor yang telah diberangkatkan)

1.  IF visitors IS EMPTY THEN RETURN [], []
2.  vip_heap   <- NEW VIPMinHeapQueue()
3.  reg_queue  <- NEW RegulerFIFOQueue()
4.  dispatcher <- NEW AgingBatchDispatcher(K, ratio_vip, ratio_reg, T)
5.  pool       <- SORT(COPY(visitors), KEY = (waktu_masuk, id))
6.  idx <- 0; total <- LENGTH(pool); kloter <- 1
7.  logs <- []; completed <- []

8.  WHILE idx < total OR NOT vip_heap.is_empty() OR NOT reg_queue.is_empty() DO
9.      IF vip_heap.is_empty() AND reg_queue.is_empty() AND idx < total THEN
10.         IF pool[idx].waktu_masuk > kloter - 1 THEN
11.             kloter <- pool[idx].waktu_masuk + 1
12.         END IF
13.     END IF
14.
15.     waktu_batas <- kloter - 1
16.     WHILE idx < total AND pool[idx].waktu_masuk <= waktu_batas DO
17.         v <- pool[idx]; v.kloter_masuk <- kloter
18.         IF v.tipe_tiket == "VIP" THEN vip_heap.push(v) ELSE reg_queue.push(v)
19.         idx <- idx + 1
20.     END WHILE
21.
22.     counter_awal <- dispatcher.aging_counter
23.     mode, k_vip, k_reg <- dispatcher.evaluate_quota(reg_queue)
24.     penumpang, vip_cnt, reg_cnt, cf_vip, cf_reg <- dispatcher.dispatch_batch(vip_heap, reg_queue, k_vip, k_reg)
25.
26.     FOR EACH p IN penumpang DO
27.         p.kloter_berangkat <- kloter
28.         APPEND p TO completed
29.     END FOR
30.
31.     dispatcher.update_aging_counter(reg_queue)
32.     APPEND BatchLog(kloter, mode, counter_awal, k_vip, k_reg, penumpang, ...) TO logs
33.     kloter <- kloter + 1
34. END WHILE
35. RETURN logs, completed
```
