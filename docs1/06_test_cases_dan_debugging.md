# 06 - Test Cases dan Debugging (D08)

## 1. Tabel Test Case
| Test ID | Kategori | Skenario Input | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | Normal | 3 VIP, 3 Reguler, Kapasitas 5 | 5 kursi terisi sesuai rasio + cross-filling | 5 kursi terisi | PASS |
| TC-02 | Boundary | Banjir 12 VIP, 4 Reguler, Threshold 2 | Kloter ke-3 mengaktifkan Mode Keadilan (100% Reguler) | `mode_aging_aktif = True` | PASS |
| TC-03 | Boundary | Antrean VIP kosong, Reguler 5 | Seluruh 5 kursi terisi Reguler via Cross-Filling | 5 kursi Reguler | PASS |
| TC-04 | Invalid | Tipe tiket `"VVIP"` tidak dikenal | Raise `ValueError` | `ValueError` raised | PASS |

## 2. Dokumentasi Perbaikan Bug / Edge Case
1. **Bug 1 — Infinite Aging Trigger saat Antrean Reguler Kosong:**
   - *Penyebab:* Pengecekan awal `agingCounter >= thresholdAging` belum memvalidasi keberadaan antrean reguler (`not antrean_reguler.is_empty()`), sehingga jatah VIP sempat di-nol-kan meski tidak ada reguler yang mengantre.
   - *Perbaikan:* Menambahkan kondisi `and not antrean_reguler.is_empty()` sebelum mengaktifkan Mode Keadilan.
2. **Bug 2 — Pembalikan Urutan Prioritas pada Min-Heap:**
   - *Penyebab:* Operator perbandingan pada `_sift_up` sempat menggunakan `>` sehingga `priority_score` terbesar (waktu datang paling akhir) naik ke *root*.
   - *Perbaikan:* Mengubah operator menjadi `<` agar *tier* VIP tertinggi dan waktu kedatangan paling awal berada di *root*.
