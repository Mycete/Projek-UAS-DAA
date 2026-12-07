from collections import deque
from copy import deepcopy
from typing import Deque, Dict, List, Tuple

from src.algorithms.aging_dispatcher import AgingBatchDispatcher
from src.algorithms.fifo_queue_reguler import RegulerFIFOQueue
from src.algorithms.min_heap_vip import VIPMinHeapQueue
from src.models import BatchLog, Visitor


class DualQueueAgingSimulator:
    """Orkestrator simulasi Dual-Queue (Min-Heap VIP + FIFO Reguler) dengan Batch-Level Aging."""

    def __init__(
        self,
        kapasitas_wahana: int = 10,
        rasio_vip: int = 7,
        rasio_reguler: int = 3,
        threshold_aging: int = 3,
    ) -> None:
        self.kapasitas_wahana = kapasitas_wahana
        self.rasio_vip = rasio_vip
        self.rasio_reguler = rasio_reguler
        self.threshold_aging = threshold_aging

    def run(self, visitors: List[Visitor]) -> Tuple[List[BatchLog], List[Visitor]]:
        if not visitors:
            return [], []

        vip_heap = VIPMinHeapQueue()
        reg_queue = RegulerFIFOQueue()
        dispatcher = AgingBatchDispatcher(
            kapasitas_wahana=self.kapasitas_wahana,
            rasio_vip=self.rasio_vip,
            rasio_reguler=self.rasio_reguler,
            threshold_aging=self.threshold_aging,
        )

        pool = sorted(deepcopy(visitors), key=lambda v: (v.waktu_masuk, v.id))
        idx = 0
        total = len(pool)
        kloter = 1
        logs: List[BatchLog] = []
        completed: List[Visitor] = []

        while idx < total or not vip_heap.is_empty() or not reg_queue.is_empty():
            if vip_heap.is_empty() and reg_queue.is_empty() and idx < total:
                if pool[idx].waktu_masuk > kloter - 1:
                    kloter = pool[idx].waktu_masuk + 1

            waktu_batas = kloter - 1
            while idx < total and pool[idx].waktu_masuk <= waktu_batas:
                v = pool[idx]
                v.kloter_masuk = kloter
                if v.tipe_tiket == "VIP":
                    vip_heap.push(v)
                else:
                    reg_queue.push(v)
                idx += 1

            if vip_heap.is_empty() and reg_queue.is_empty():
                kloter += 1
                continue

            counter_awal = dispatcher.aging_counter
            mode, k_vip, k_reg = dispatcher.evaluate_quota(reg_queue)
            penumpang, vip_cnt, reg_cnt, cf_vip, cf_reg = dispatcher.dispatch_batch(
                vip_heap, reg_queue, k_vip, k_reg
            )

            for p in penumpang:
                p.kloter_berangkat = kloter
                completed.append(p)

            sisa_vip = len(vip_heap)
            sisa_reg = len(reg_queue)

            dispatcher.update_aging_counter(reg_queue)
            counter_akhir = dispatcher.aging_counter

            logs.append(
                BatchLog(
                    kloter=kloter,
                    mode_operasi=mode,
                    aging_counter_awal=counter_awal,
                    kuota_vip=k_vip,
                    kuota_reguler=k_reg,
                    penumpang=penumpang,
                    vip_terangkut=vip_cnt,
                    reguler_terangkut=reg_cnt,
                    cross_fill_ke_vip=cf_vip,
                    cross_fill_ke_reguler=cf_reg,
                    sisa_vip=sisa_vip,
                    sisa_reguler=sisa_reg,
                    aging_counter_akhir=counter_akhir,
                )
            )
            kloter += 1

        return logs, completed


class SingleFIFOSimulator:
    """Algoritma pembanding (Baseline): antrean tunggal FIFO tanpa pemisahan jalur maupun aging."""

    def __init__(self, kapasitas_wahana: int = 10) -> None:
        if kapasitas_wahana <= 0:
            raise ValueError("kapasitas_wahana harus lebih besar dari 0.")
        self.kapasitas_wahana = kapasitas_wahana

    def run(self, visitors: List[Visitor]) -> Tuple[List[BatchLog], List[Visitor]]:
        if not visitors:
            return [], []

        pool = sorted(deepcopy(visitors), key=lambda v: (v.waktu_masuk, v.id))
        queue: Deque[Visitor] = deque()
        idx = 0
        total = len(pool)
        kloter = 1
        logs: List[BatchLog] = []
        completed: List[Visitor] = []

        while idx < total or len(queue) > 0:
            if len(queue) == 0 and idx < total and pool[idx].waktu_masuk > kloter - 1:
                kloter = pool[idx].waktu_masuk + 1

            waktu_batas = kloter - 1
            while idx < total and pool[idx].waktu_masuk <= waktu_batas:
                v = pool[idx]
                v.kloter_masuk = kloter
                queue.append(v)
                idx += 1

            if len(queue) == 0:
                kloter += 1
                continue

            ambil = min(self.kapasitas_wahana, len(queue))
            penumpang: List[Visitor] = []
            vip_cnt = 0
            reg_cnt = 0
            for _ in range(ambil):
                p = queue.popleft()
                p.kloter_berangkat = kloter
                p.jalur_kursi = "SINGLE_FIFO"
                penumpang.append(p)
                completed.append(p)
                if p.tipe_tiket == "VIP":
                    vip_cnt += 1
                else:
                    reg_cnt += 1

            logs.append(
                BatchLog(
                    kloter=kloter,
                    mode_operasi="SINGLE_FIFO_BASELINE",
                    aging_counter_awal=0,
                    kuota_vip=0,
                    kuota_reguler=self.kapasitas_wahana,
                    penumpang=penumpang,
                    vip_terangkut=vip_cnt,
                    reguler_terangkut=reg_cnt,
                    sisa_vip=sum(1 for x in queue if x.tipe_tiket == "VIP"),
                    sisa_reguler=sum(1 for x in queue if x.tipe_tiket == "REGULER"),
                    aging_counter_akhir=0,
                )
            )
            kloter += 1

        return logs, completed


def evaluate_metrics(
    logs: List[BatchLog],
    visitors: List[Visitor],
    kapasitas_wahana: int = 10,
    threshold_aging: int = 3,
) -> Dict[str, float]:
    """Menghitung metrik evaluasi AWT, MWT, Starvation Violations, Seat Utilization, dan Jain's Index."""
    if not logs or not visitors:
        return {
            "total_kloter": 0,
            "awt_vip": 0.0,
            "awt_reguler": 0.0,
            "mwt_vip": 0,
            "mwt_reguler": 0,
            "starvation_violations": 0,
            "seat_utilization_pct": 0.0,
            "jains_fairness_index": 1.0,
        }

    vip_waits = [v.waiting_kloter for v in visitors if v.tipe_tiket == "VIP"]
    reg_waits = [v.waiting_kloter for v in visitors if v.tipe_tiket == "REGULER"]

    awt_vip = sum(vip_waits) / len(vip_waits) if vip_waits else 0.0
    awt_reg = sum(reg_waits) / len(reg_waits) if reg_waits else 0.0
    mwt_vip = max(vip_waits) if vip_waits else 0
    mwt_reg = max(reg_waits) if reg_waits else 0
    starvation_violations = sum(1 for w in reg_waits if w > threshold_aging)

    total_passengers = sum(len(log.penumpang) for log in logs)
    total_capacity = len(logs) * kapasitas_wahana
    seat_utilization_pct = (total_passengers / total_capacity) * 100.0 if total_capacity > 0 else 0.0

    scores = [1.0 / (1.0 + v.waiting_kloter) for v in visitors]
    n = len(scores)
    sum_x = sum(scores)
    sum_x2 = sum(x * x for x in scores)
    jains_index = (sum_x ** 2) / (n * sum_x2) if sum_x2 > 0 else 1.0

    return {
        "total_kloter": len(logs),
        "awt_vip": round(awt_vip, 3),
        "awt_reguler": round(awt_reg, 3),
        "mwt_vip": mwt_vip,
        "mwt_reguler": mwt_reg,
        "starvation_violations": starvation_violations,
        "seat_utilization_pct": round(seat_utilization_pct, 2),
        "jains_fairness_index": round(jains_index, 4),
    }
