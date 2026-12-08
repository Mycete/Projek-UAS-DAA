# 04 - Trace Algoritma dan Analisis Kompleksitas (D06)

## 1. Analisis Kompleksitas Waktu & Ruang
- **Min-Heap VIP:**
  - *Enqueue (`_sift_up`):* $O(\log V)$
  - *Dequeue (`_sift_down`):* $O(\log V)$
  - *Space:* $O(V)$
- **FIFO Reguler:**
  - *Enqueue & Dequeue:* $O(1)$
  - *Space:* $O(R)$
- **Aging & Cross-Filling per Kloter ($K$ kursi):**
  - *Time:* $O(K \log V)$ pada kasus terburuk seluruh kursi diisi dari VIP.
  - *Total Simulasi ($N = V + R$ pengunjung):* $O(N \log V)$.

## 2. Trace Langkah Kerja (Skenario Kapasitas $K=5$, Rasio $4:1$, Threshold $=2$)
| Kloter | Aging Counter Awal | Mode Keadilan | Penumpang Terangkut | Sisa VIP | Sisa Reguler | Aging Counter Akhir |
| :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| 1 | 0 | False | V03, V06, V09, V12, R01 | 8 | 3 | 1 |
| 2 | 1 | False | V01, V02, V04, V05, R02 | 4 | 2 | 2 |
| 3 | 2 | **True** | R03, R04, V07, V08, V10 *(Cross-fill)* | 1 | 0 | 0 |
| 4 | 0 | False | V11 *(Cross-fill)* | 0 | 0 | 0 |
