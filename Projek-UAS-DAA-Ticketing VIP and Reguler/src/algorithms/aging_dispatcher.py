from typing import List, Tuple

from src.algorithms.fifo_queue_reguler import RegulerFIFOQueue
from src.algorithms.min_heap_vip import VIPMinHeapQueue
from src.models import Visitor


class AgingBatchDispatcher:
    """
    Algoritma Inti Penjadwalan Kloter:
    1. Batch-Level Aging: mencegah starvation jalur Reguler dengan memantau berapa kloter
       berturut-turut antrean Reguler tersisa. Saat mencapai threshold_aging, 100% kuota
       kloter dialihkan ke Reguler (Mode Keadilan).
    2. Greedy Cross-Filling: mengalokasikan sisa kursi kosong secara otomatis ke antrean
       yang masih memiliki pengunjung agar utilitas kursi selalu maksimal (work-conserving).
    """

    def __init__(
        self,
        kapasitas_wahana: int = 10,
        rasio_vip: int = 7,
        rasio_reguler: int = 3,
        threshold_aging: int = 3,
    ) -> None:
        if kapasitas_wahana <= 0:
            raise ValueError("kapasitas_wahana harus lebih besar dari 0.")
        if rasio_vip < 0 or rasio_reguler < 0:
            raise ValueError("rasio_vip dan rasio_reguler tidak boleh negatif.")
        if rasio_vip + rasio_reguler != kapasitas_wahana:
            raise ValueError(
                f"Jumlah rasio_vip ({rasio_vip}) + rasio_reguler ({rasio_reguler}) "
                f"harus sama dengan kapasitas_wahana ({kapasitas_wahana})."
            )
        if threshold_aging <= 0:
            raise ValueError("threshold_aging harus lebih besar dari 0.")

        self.kapasitas_wahana = kapasitas_wahana
        self.rasio_vip = rasio_vip
        self.rasio_reguler = rasio_reguler
        self.threshold_aging = threshold_aging
        self.aging_counter: int = 0

    def evaluate_quota(self, reg_queue: RegulerFIFOQueue) -> Tuple[str, int, int]:
        """Menentukan mode operasi kloter (Mode Normal vs Mode Keadilan / Aging Active)."""
        if self.aging_counter >= self.threshold_aging and len(reg_queue) > 0:
            self.aging_counter = 0
            return "MODE_KEADILAN (AGING ACTIVE)", 0, self.kapasitas_wahana
        return "MODE_NORMAL", self.rasio_vip, self.rasio_reguler

    def dispatch_batch(
        self,
        vip_heap: VIPMinHeapQueue,
        reg_queue: RegulerFIFOQueue,
        kuota_vip: int,
        kuota_reguler: int,
    ) -> Tuple[List[Visitor], int, int, int, int]:
        """Memuat penumpang sesuai kuota dan melakukan Greedy Cross-Filling bila kursi tersisa."""
        penumpang: List[Visitor] = []
        vip_count = 0
        reg_count = 0
        cross_to_vip = 0
        cross_to_reg = 0

        # 1. Alokasi kursi utama VIP dari Min-Heap
        for _ in range(min(kuota_vip, len(vip_heap))):
            v = vip_heap.pop()
            v.jalur_kursi = "VIP_UTAMA"
            penumpang.append(v)
            vip_count += 1

        # 2. Alokasi kursi utama Reguler dari FIFO Queue
        for _ in range(min(kuota_reguler, len(reg_queue))):
            r = reg_queue.pop()
            r.jalur_kursi = "REG_UTAMA"
            penumpang.append(r)
            reg_count += 1

        # 3. Greedy Cross-Filling untuk kursi sisa
        sisa_kursi = self.kapasitas_wahana - len(penumpang)
        if sisa_kursi > 0 and len(reg_queue) > 0:
            for _ in range(min(sisa_kursi, len(reg_queue))):
                r = reg_queue.pop()
                r.jalur_kursi = "CROSS_FILL_REG"
                penumpang.append(r)
                reg_count += 1
                cross_to_reg += 1
            sisa_kursi = self.kapasitas_wahana - len(penumpang)

        if sisa_kursi > 0 and len(vip_heap) > 0:
            for _ in range(min(sisa_kursi, len(vip_heap))):
                v = vip_heap.pop()
                v.jalur_kursi = "CROSS_FILL_VIP"
                penumpang.append(v)
                vip_count += 1
                cross_to_vip += 1

        return penumpang, vip_count, reg_count, cross_to_vip, cross_to_reg

    def update_aging_counter(self, reg_queue: RegulerFIFOQueue) -> None:
        """Memperbarui aging_counter di akhir kloter keberangkatan."""
        if len(reg_queue) > 0:
            self.aging_counter += 1
        else:
            self.aging_counter = 0
