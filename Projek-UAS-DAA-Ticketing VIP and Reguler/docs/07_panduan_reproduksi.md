# 07 — Panduan Reproduksi, Instalasi & Eksekusi Simulasi

## 1. Spesifikasi Lingkungan & Prasyarat Sistem
- **Bahasa Pemrograman:** Python **3.9** atau lebih baru (telah diverifikasi berjalan mulus pada Python 3.10 dan 3.11).
- **Pustaka Standar Python (*Built-in*):** Seluruh algoritma inti pada paket `src/` dan `main.py` hanya menggunakan pustaka standar Python (`heapq`, `collections.deque`, `dataclasses`, `json`, `copy`, `time.perf_counter`, `unittest`) sehingga dapat langsung dijalankan tanpa memerlukan koneksi internet maupun instalasi paket pihak ketiga.
- **Dependensi Opsional Pengujian:** `pytest >= 7.0.0` (tercantum pada `requirements.txt`).

---

## 2. Langkah Instalasi & Persiapan Lingkungan

1. **Ekstrak Arsip Proyek & Masuk ke Direktori Root:**
   ```bash
   unzip UAS-DAA-DualQueue-Aging-v3.zip
   cd UAS-DAA-DualQueue-Aging-v2
   ```

2. **(Opsional) Membuat & Mengaktifkan Virtual Environment (`venv`):**
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt
     ```
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     pip install -r requirements.txt
     ```

---

## 3. Menjalankan Simulasi Utama & Memeriksa Output

Jalankan perintah berikut dari direktori root proyek:
```bash
python main.py
```

### Apa yang Dilakukan `main.py`?
1. Memuat dataset skenario seimbang dari `data/visitors_normal.json` (17 pengunjung) dan skenario gelombang ekstrem dari `data/visitors_vip_flood.json` (34 pengunjung).
2. Menjalankan kedua dataset menggunakan **Algoritma Utama (`DualQueueAgingSimulator`)** dengan parameter `kapasitas_wahana=10`, `rasio_vip=7`, `rasio_reguler=3`, dan `threshold_aging=3`.
3. Menjalankan dataset yang sama menggunakan **Algoritma Pembanding (`SingleFIFOSimulator`)**.
4. Mencetak rincian manifest per kloter serta tabel perbandingan 9 metrik kinerja di terminal.
5. Menyimpan seluruh log detail dan rekapitulasi metrik dalam format JSON terstruktur ke file **`data/output_simulation_log.json`**.

---

## 4. Menjalankan Suite Pengujian Otomatis (*Automated Testing*)

Anda dapat memverifikasi seluruh 7 skenario pengujian (*unit, boundary, edge-case,* dan *regression test*) menggunakan salah satu dari dua perintah berikut:

- **Menggunakan `pytest` (jika terpasang):**
  ```bash
  python -m pytest -v
  ```
- **Menggunakan `unittest` bawaan Python (tanpa dependensi tambahan):**
  ```bash
  python tests/test_simulation.py
  ```

Keluaran yang diharapkan apabila seluruh pengujian berhasil:
```text
Ran 7 tests in 0.004s

OK
```

---

## 5. Panduan Kustomisasi Eksperimen & Dataset
1. **Mengubah Parameter Algoritma:** Buka `main.py` pada fungsi `run_scenario()` dan ubah parameter konstruktor `DualQueueAgingSimulator`:
   ```python
   dq_sim = DualQueueAgingSimulator(
       kapasitas_wahana=12,   # Ubah kapasitas kursi kereta per kloter
       rasio_vip=8,           # Ubah kuota normal VIP (harus rasio_vip + rasio_reguler == kapasitas_wahana)
       rasio_reguler=4,       # Ubah kuota normal Reguler
       threshold_aging=2,     # Ubah ambang kloter aktivasi Mode Keadilan
   )
   ```
2. **Menambahkan Dataset Pengunjung Baru:** Buat file JSON baru di dalam folder `data/` mengikuti skema objek berikut:
   ```json
   [
     {
       "id": "V01",
       "nama": "Nama Pengunjung",
       "tipe_tiket": "VIP",
       "waktu_masuk": 0,
       "priority_score": 1
     }
   ]
   ```
