# 02 — Matriks Masalah, Pemilihan Algoritma & Justifikasi Teknis

## 1. Dekomposisi Submasalah Sistem
Untuk menyelesaikan persoalan penjadwalan antrean dua kelas dengan jaminan anti-*starvation* dan utilitas kursi maksimal, sistem didekomposisi menjadi lima submasalah algoritmik yang saling terintegrasi:
1. **Manajemen Antrean Prioritas VIP Dinamis** (`src/algorithms/min_heap_vip.py`)
2. **Manajemen Antrean Sekuensial Reguler** (`src/algorithms/fifo_queue_reguler.py`)
3. **Penjadwalan Kloter & Pencegahan Starvation** (`src/algorithms/aging_dispatcher.py`)
4. **Optimasi Pengisian Kursi Sisa (*Cross-Filling*)** (`src/algorithms/aging_dispatcher.py`)
5. **Pemodelan Algoritma Pembanding (*Baseline*)** (`src/simulator.py`)

---

## 2. Matriks Keputusan Pemilihan Algoritma & Struktur Data

| No | Submasalah Sistem | Modul Kode | Pilihan Terpilih | Alternatif yang Dibandingkan | Kompleksitas Operasi | Alasan Pemilihan Berdasarkan Karakteristik Data |
| :- | :- | :- | :--- | :--- | :---: | :--- |
| 1 | Antrean Prioritas VIP | `src/algorithms/min_heap_vip.py` (`VIPMinHeapQueue`) | **Binary Min-Heap** (`heapq`) dengan *tie-breaker tuple* `(priority_score, waktu_masuk, id)` | 1. *Sorted Array / List* (`bisect.insort`)<br>2. *Unsorted List* + `min()`<br>3. *Balanced BST* | Enqueue: **$O(\log n_V)$**<br>Dequeue: **$O(\log n_V)$**<br>Peek: **$O(1)$** | Kedatangan VIP terjadi secara inkremental di setiap menit dengan skor prioritas bervariasi ($1..10$). *Sorted list* memerlukan pergeseran elemen $O(n_V)$ saat penyisipan, sedangkan *unsorted list* memerlukan pencarian linear $O(n_V)$ saat pengambilan. Binary Min-Heap memberikan performa logaritmik $O(\log n_V)$ pada kedua operasi dengan *overhead* memori array yang minimal. |
| 2 | Antrean Pengunjung Reguler | `src/algorithms/fifo_queue_reguler.py` (`RegulerFIFOQueue`) | **Doubly-Ended Queue** (`collections.deque`) berbasis FIFO | 1. Python Built-in `list` (`append` + `pop(0)`)<br>2. *Circular Array* manual | Enqueue: **$O(1)$**<br>Dequeue: **$O(1)$**<br>Peek: **$O(1)$** | Pengunjung Reguler dilayani murni berdasarkan urutan kedatangan tanpa pengurutan ulang. Pada Python `list`, `pop(0)` memicu pergeseran seluruh pointer elemen sisa dengan biaya **$O(n_R)$**. `collections.deque` menggunakan struktur *doubly-linked list of fixed-size blocks* yang menjamin `append()` dan `popleft()` berjalan dalam **$O(1)$** sejati. |
| 3 | Pencegahan *Starvation* Jalur Reguler | `src/algorithms/aging_dispatcher.py` (`AgingBatchDispatcher`) | **Batch-Level Aging Counter** (`aging_counter` vs `threshold_aging`) | 1. *Item-Level Dynamic Aging* (menurunkan skor tiap item per kloter)<br>2. *Strict Priority* tanpa aging | Evaluasi: **$O(1)$**<br>Update: **$O(1)$** | *Item-level aging* mengharuskan pembaruan kunci dan *re-heapify* seluruh elemen antrean setiap kloter dengan biaya $O(n \log n)$. Dengan *Batch-Level Aging*, sistem cukup memelihara satu penghitung kloter skalar (`aging_counter`) dalam **$O(1)$**; begitu mencapai ambang $T=3$, 100% kursi kloter berikutnya (`0 VIP : 10 Reguler`) dialihkan ke jalur Reguler. |
| 4 | Pemanfaatan Kursi Kosong Tersisa | `src/algorithms/aging_dispatcher.py` (`dispatch_batch`) | **Two-Way Greedy Cross-Filling** | 1. *Fixed Quota Reservation* (kursi sisa dibiarkan kosong)<br>2. *Backtracking / Knapsack* | Alokasi Sisa: **$O(K \log n_V)$** (dengan $K=10$ konstan $\rightarrow O(\log n_V)$) | Karena kapasitas wahana bersifat diskrit per kloter dan tidak dapat disimpan untuk kloter berikutnya (*perishable seat capacity*), strategi *greedy* mengisi sisa kursi dari antrean lawan secara langsung terbukti optimal secara global dalam memaksimalkan *Seat Utilization Rate*. |
| 5 | Model Pembanding Objektif | `src/simulator.py` (`SingleFIFOSimulator`) | **Single Standard FIFO Queue** (`collections.deque`) | *Random Dispatch* | Total Simulasi: **$O(N)$** | Merepresentasikan sistem antrean taman hiburan tradisional satu jalur tanpa jalur VIP, sehingga menjadi tolok ukur akurat untuk mengukur penurunan waktu tunggu VIP dan dampak keadilan sistem. |

---

## 3. Analisis Mendalam Mekanisme Kunci

### 3.1 Desain Kunci Komparasi Tuple pada `VIPMinHeapQueue`
Dalam implementasi `heapq` di Python, struktur data disusun sebagai *Binary Min-Heap* (elemen terkecil selalu berada pada indeks `0`). Apabila dua pengunjung VIP memiliki `priority_score` yang sama, Python akan membandingkan elemen berikutnya di dalam tuple. Jika elemen kedua langsung berupa objek `Visitor` (yang tidak mendefinisikan operator `<`), akan terjadi `TypeError`.
Oleh karena itu, setiap entri pada `VIPMinHeapQueue` disimpan sebagai tuple empat elemen:
```python
(visitor.priority_score, visitor.waktu_masuk, visitor.id, visitor)
```
Desain tuple ini memberikan tiga jaminan sekaligus:
1. **Prioritas Utama (`priority_score`):** Pengunjung dengan skor terkecil (misalnya skor `1`) selalu diproses lebih dulu dibanding skor `2`, `3`, dan seterusnya.
2. **Stabilitas Kedatangan (`waktu_masuk`):** Jika dua pengunjung VIP memiliki skor prioritas yang sama (misalnya sama-sama skor `2`), pengunjung yang tiba lebih awal (`waktu_masuk` lebih kecil) akan diberangkatkan lebih dulu.
3. **Determinisme Mutlak (`id`):** Jika skor dan menit kedatangan identik, urutan leksikografis `id` (misalnya `"V08"` sebelum `"V12"`) menjadi pemutus seri (*tie-breaker*) sehingga objek `Visitor` di indeks ke-3 tidak pernah perlu dibandingkan secara langsung.

### 3.2 Sinergi Rasio Normal `7:3`, *Batch-Level Aging*, dan *Greedy Cross-Filling*
- **Pada Kondisi Normal:** Rasio `7 VIP : 3 Reguler` memberikan 70% kapasitas wahana kepada pemegang tiket VIP sambil tetap mengalirkan minimal 3 pengunjung Reguler pada setiap pemberangkatan.
- **Pada Kondisi *VIP Flood*:** Jika pengunjung VIP datang lebih dari 7 orang per kloter dan pengunjung Reguler berjumlah lebih dari 3 orang per kloter, antrean Reguler akan menyisakan pengunjung tertahan. Setiap kloter yang menyisakan pengunjung Reguler menaikkan `aging_counter += 1`. Pada kloter ke-$(T+1)$ (setelah `aging_counter == 3`), sistem mengaktifkan **`MODE_KEADILAN (AGING ACTIVE)`** dengan kuota `0 VIP : 10 Reguler` untuk menguras antrean Reguler yang tertahan.
- **Pada Kondisi Ketimpangan Kursi:** Jika saat `MODE_KEADILAN` aktif ternyata pengunjung Reguler yang tersisa hanya 1 orang (seperti pada Kloter 04 dataset `visitors_vip_flood.json`), mekanisme **Greedy Cross-Filling** segera mengambil 9 kursi kosong yang tersisa dan mengisinya dengan pengunjung VIP dari `VIPMinHeapQueue`. Dengan demikian, keadilan Reguler terpenuhi tanpa mengorbankan satu pun kursi kosong bagi pengunjung VIP.
