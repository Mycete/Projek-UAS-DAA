# UAS-DAA-DualQueue-Aging-v2

Implementasi dan Analisis Algoritma **Dual-Queue (Binary Min-Heap VIP & FIFO Queue Reguler) dengan Batch-Level Aging dan Greedy Cross-Filling** untuk sistem antrean wahana bermain berkapasitas terbatas.

- **Mata Kuliah:** INF203 — Desain dan Analisis Algoritma (Universitas Pembangunan Jaya)
- **Tim Penyusun:** Luthfi Asefi (2025071011) & Daniyal Suharya Rosyid (2025072026)

## Struktur Direktori Proyek

```text
UAS-DAA-DualQueue-Aging-v2/
├── data/
│   ├── output_simulation_log.json       # Output JSON log simulasi & perbandingan metrik
│   ├── visitors_normal.json             # Dataset skenario kedatangan normal (17 pengunjung)
│   └── visitors_vip_flood.json          # Dataset skenario lonjakan VIP Flood (34 pengunjung)
├── docs/
│   ├── 01_analisis_kasus.md             # Analisis domain, stakeholder, entitas data & batasan sistem
│   ├── 02_pemilihan_algoritma.md        # Matriks pemilihan Min-Heap, Deque FIFO, Aging & Cross-Filling
│   ├── 03_arsitektur_dan_desain.md      # Arsitektur modular src/algorithms/, diagram alir & pseudocode
│   ├── 04_trace_dan_kompleksitas.md     # Trace per kloter, pembuktian invariant & kompleksitas Big-O
│   ├── 05_analisis_komparatif.md        # Perbandingan Dual-Queue + Aging vs Single FIFO & Strict Priority
│   ├── 06_test_cases_dan_debugging.md   # Daftar test case (UT-01 s.d. TC-06) & analisis bug/regresi
│   └── 07_panduan_reproduksi.md         # Langkah instalasi, menjalankan simulasi & kustomisasi
├── src/
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── aging_dispatcher.py          # Algoritma inti Batch-Level Aging & Greedy Cross-Filling
│   │   ├── fifo_queue_reguler.py        # Struktur data FIFO Queue Reguler (collections.deque, O(1))
│   │   └── min_heap_vip.py              # Struktur data Priority Queue VIP (heapq Min-Heap, O(log n_V))
│   ├── __init__.py
│   ├── models.py                        # Model dataclass Visitor & BatchLog
│   └── simulator.py                     # Orkestrator DualQueueAgingSimulator, SingleFIFOSimulator & metrik
├── tests/
│   ├── __init__.py
│   └── test_simulation.py               # Suite pengujian otomatis unit, boundary & regression test
├── main.py                              # Entry point eksekusi simulasi & ekspor output JSON
├── README.md                            # Dokumentasi utama repositori
└── requirements.txt                     # Dependensi pengujian (pytest)
```

## Cara Menjalankan

```bash
# 1. Jalankan simulasi (menghasilkan output terminal & data/output_simulation_log.json)
python main.py

# 2. Jalankan automated tests
python -m pytest -v
# atau tanpa dependensi eksternal:
python tests/test_simulation.py
```
# Projek-Desain-dan-Analisis-Algortima
