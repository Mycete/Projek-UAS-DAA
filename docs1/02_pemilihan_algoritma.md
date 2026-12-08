# 02 - Matriks Pemilihan Algoritma (D02)

| Sub-Masalah | Algoritma Terpilih | Alternatif Dipertimbangkan | Alasan Pemilihan |
| :--- | :--- | :--- | :--- |
| Pemrosesan Prioritas Tiket VIP | **Min-Heap Priority Queue** | Sorted Array / Unsorted List | Kompleksitas *enqueue* dan *dequeue* $O(\log n)$, efisien untuk data dinamis dengan kombinasi bobot tier VIP & waktu datang. |
| Pemrosesan Antrean Reguler | **Standard Queue (FIFO)** | Priority Queue | Pengunjung reguler hanya dibedakan berdasarkan urutan kedatangan (*FCFS*), sehingga FIFO memberikan operasi optimal $O(1)$. |
| Pencegahan Starvation & Optimasi Kursi | **Aging Scheduling + Greedy Cross-Filling** | Round-Robin Statis / Strict Priority | Mencegah *starvation* jalur Reguler via `agingCounter` sekaligus memaksimalkan kursi kosong secara *greedy*. |
