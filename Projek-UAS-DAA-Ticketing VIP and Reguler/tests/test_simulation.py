import os
import sys
import unittest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.algorithms.aging_dispatcher import AgingBatchDispatcher
from src.algorithms.fifo_queue_reguler import RegulerFIFOQueue
from src.algorithms.min_heap_vip import VIPMinHeapQueue
from src.models import Visitor
from src.simulator import DualQueueAgingSimulator


def _make_visitors(n_vip: int, n_reg: int, waktu_masuk: int = 0):
    vips = [
        Visitor(
            id=f"V{i:02d}",
            nama=f"VIP-{i}",
            tipe_tiket="VIP",
            waktu_masuk=waktu_masuk,
            priority_score=(i % 5) + 1,
        )
        for i in range(1, n_vip + 1)
    ]
    regs = [
        Visitor(id=f"R{i:02d}", nama=f"Reg-{i}", tipe_tiket="REGULER", waktu_masuk=waktu_masuk)
        for i in range(1, n_reg + 1)
    ]
    return vips + regs


class TestDualQueueAgingV2(unittest.TestCase):
    def test_min_heap_vip_priority_order(self) -> None:
        heap = VIPMinHeapQueue()
        heap.push(Visitor(id="V02", nama="B", tipe_tiket="VIP", waktu_masuk=0, priority_score=3))
        heap.push(Visitor(id="V01", nama="A", tipe_tiket="VIP", waktu_masuk=0, priority_score=1))
        heap.push(Visitor(id="V03", nama="C", tipe_tiket="VIP", waktu_masuk=0, priority_score=2))
        self.assertEqual([heap.pop().id, heap.pop().id, heap.pop().id], ["V01", "V03", "V02"])

    def test_fifo_queue_reguler_order(self) -> None:
        fifo = RegulerFIFOQueue()
        fifo.push(Visitor(id="R01", nama="A", tipe_tiket="REGULER", waktu_masuk=0))
        fifo.push(Visitor(id="R02", nama="B", tipe_tiket="REGULER", waktu_masuk=0))
        self.assertEqual([fifo.pop().id, fifo.pop().id], ["R01", "R02"])

    def test_normal_dispatch_7_3_tc01(self) -> None:
        visitors = _make_visitors(n_vip=10, n_reg=10, waktu_masuk=0)
        sim = DualQueueAgingSimulator(kapasitas_wahana=10, rasio_vip=7, rasio_reguler=3, threshold_aging=3)
        logs, _ = sim.run(visitors)
        self.assertEqual(logs[0].mode_operasi, "MODE_NORMAL")
        self.assertEqual((logs[0].vip_terangkut, logs[0].reguler_terangkut), (7, 3))
        self.assertEqual(logs[0].aging_counter_akhir, 1)

    def test_aging_activation_on_vip_flood_tc02(self) -> None:
        visitors = _make_visitors(n_vip=21, n_reg=15, waktu_masuk=0)
        sim = DualQueueAgingSimulator(kapasitas_wahana=10, rasio_vip=7, rasio_reguler=3, threshold_aging=3)
        logs, _ = sim.run(visitors)
        self.assertEqual(logs[2].aging_counter_akhir, 3)
        self.assertIn("MODE_KEADILAN", logs[3].mode_operasi)
        self.assertEqual((logs[3].kuota_vip, logs[3].kuota_reguler, logs[3].aging_counter_akhir), (0, 10, 0))

    def test_cross_filling_both_directions_tc03_tc04(self) -> None:
        sim = DualQueueAgingSimulator(kapasitas_wahana=10, rasio_vip=7, rasio_reguler=3, threshold_aging=3)
        logs_vip_low, _ = sim.run(_make_visitors(n_vip=2, n_reg=12))
        self.assertEqual((logs_vip_low[0].vip_terangkut, logs_vip_low[0].reguler_terangkut, logs_vip_low[0].cross_fill_ke_reguler), (2, 8, 5))

        logs_reg_low, _ = sim.run(_make_visitors(n_vip=12, n_reg=1))
        self.assertEqual((logs_reg_low[0].vip_terangkut, logs_reg_low[0].reguler_terangkut, logs_reg_low[0].cross_fill_ke_vip), (9, 1, 2))

    def test_aging_counter_reset_when_reguler_empty_regression(self) -> None:
        visitors = (
            _make_visitors(n_vip=7, n_reg=4, waktu_masuk=0)
            + [Visitor(id=f"V1{i}", nama=f"VIP1-{i}", tipe_tiket="VIP", waktu_masuk=1, priority_score=1) for i in range(7)]
            + [Visitor(id=f"V2{i}", nama=f"VIP2-{i}", tipe_tiket="VIP", waktu_masuk=2, priority_score=1) for i in range(7)]
            + [Visitor(id=f"R2{i}", nama=f"Reg2-{i}", tipe_tiket="REGULER", waktu_masuk=2) for i in range(4)]
        )
        sim = DualQueueAgingSimulator(kapasitas_wahana=10, rasio_vip=7, rasio_reguler=3, threshold_aging=3)
        logs, _ = sim.run(visitors)
        self.assertEqual((logs[0].aging_counter_akhir, logs[1].sisa_reguler, logs[1].aging_counter_akhir, logs[2].aging_counter_awal), (1, 0, 0, 0))

    def test_validation_guards_tc06(self) -> None:
        with self.assertRaises(ValueError):
            AgingBatchDispatcher(kapasitas_wahana=10, rasio_vip=6, rasio_reguler=3)
        with self.assertRaises(ValueError):
            Visitor(id="X01", nama="Invalid", tipe_tiket="VVIP", waktu_masuk=0, priority_score=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
