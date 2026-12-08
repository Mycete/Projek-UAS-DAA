# 03 - Arsitektur dan Desain Solusi (D03)

## 1. Struktur Data & Pemetaan Komponen
- **Node Pengunjung (`Pengunjung`):** Menampung `id`, `nama`, `tipe_tiket`, `waktu_masuk`, `tier_vip`, dan `priority_score` ($O(1)$).
- **Antrean VIP (`MinHeapVIP`):** Binary Min-Heap berbasis array/list ($O(\log n)$).
- **Antrean Reguler (`FIFOQueueReguler`):** Double-ended queue (`deque`) berprinsip FCFS ($O(1)$).
- **Kereta Wahana:** Dynamic list berkapasitas $K$ kursi per kloter ($O(1)$).

## 2. Pseudocode Alur Eksekusi Dispatcher
```text
FUNCTION ProsesKloter(antreanVIP, antreanReguler, config):
    IF antreanVIP.isEmpty() AND antreanReguler.isEmpty() THEN RETURN IDLE
    
    // Evaluasi Keadilan (Aging Check)
    IF agingCounter >= config.thresholdAging AND NOT antreanReguler.isEmpty() THEN
        jatahVIP <- 0
        jatahReguler <- config.kapasitasWahana
        agingCounter <- 0
    ELSE
        jatahVIP <- config.rasioVIP
        jatahReguler <- config.rasioReguler
    END IF

    // Pengisian Kursi Utama (Dispatching)
    Ambil maksimal jatahVIP dari antreanVIP ke keretaWahana
    Ambil maksimal jatahReguler dari antreanReguler ke keretaWahana

    // Pengalihan Kursi Kosong (Cross-Filling)
    WHILE len(keretaWahana) < config.kapasitasWahana AND (NOT antreanVIP.isEmpty() OR NOT antreanReguler.isEmpty()):
        Ambil dari antrean yang masih tersedia ke keretaWahana
    END WHILE

    // Pembaruan Status (State Update)
    IF NOT antreanReguler.isEmpty() THEN
        agingCounter <- agingCounter + 1
    ELSE
        agingCounter <- 0
    END IF
    RETURN keretaWahana
END FUNCTION
```
