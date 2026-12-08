# 05 - Analisis Komparatif dan Kontribusi Algoritma (D07)

## 1. Evaluasi Kontribusi Masing-Masing Algoritma
- **Min-Heap VIP:** Menjamin pengunjung dengan *tier* VIP tertinggi dan waktu kedatangan paling awal selalu diproses lebih dulu dalam waktu logaritmik.
- **FIFO Reguler:** Menjaga keadilan urutan antrean standar tanpa *overhead* pengurutan.
- **Aging + Cross-Filling:** Menjadi penyeimbang utama yang mencegah kelaparan antrean (*starvation*) sekaligus menjaga utilisasi kursi wahana tetap 100%.

## 2. Perbandingan Performa (Dengan vs Tanpa Aging)
- **Tanpa Aging (Strict Ratio 4:1):** Pada skenario 12 VIP & 4 Reguler, pengunjung Reguler ke-4 baru berangkat pada kloter ke-4. Jika datang 40 VIP, pengunjung Reguler ke-4 tertahan hingga kloter ke-10.
- **Dengan Aging (Threshold = 2):** Maksimal penundaan dibatasi hanya 2 siklus; pada kloter ke-3 seluruh sisa antrean Reguler langsung diprioritaskan.

## 3. Kondisi Kurang Tepat & Keterbatasan
- Jika rasio kedatangan VIP sangat ekstrem secara konstan, aktivasi *Mode Keadilan* 100% Reguler dapat menurunkan kepuasan pelanggan VIP pada kloter tersebut.
