import json
import os
import sys
from time import perf_counter
from typing import Any, Dict, List

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.models import Visitor
from src.simulator import DualQueueAgingSimulator, SingleFIFOSimulator, evaluate_metrics


def load_visitors_from_json(filepath: str) -> List[Visitor]:
    with open(filepath, mode="r", encoding="utf-8") as f:
        raw_items = json.load(f)
    return [
        Visitor(
            id=item["id"],
            nama=item["nama"],
            tipe_tiket=item["tipe_tiket"],
            waktu_masuk=int(item["waktu_masuk"]),
            priority_score=int(item.get("priority_score", 99)),
        )
        for item in raw_items
    ]


def run_scenario(name: str, json_path: str) -> Dict[str, Any]:
    visitors = load_visitors_from_json(json_path)
    vip_total = sum(1 for v in visitors if v.tipe_tiket == "VIP")
    reg_total = sum(1 for v in visitors if v.tipe_tiket == "REGULER")

    t0 = perf_counter()
    dq_sim = DualQueueAgingSimulator(kapasitas_wahana=10, rasio_vip=7, rasio_reguler=3, threshold_aging=3)
    dq_logs, dq_done = dq_sim.run(visitors)
    dq_ms = round((perf_counter() - t0) * 1000.0, 3)
    dq_metrics = evaluate_metrics(dq_logs, dq_done, kapasitas_wahana=10, threshold_aging=3)
    dq_metrics["runtime_ms"] = dq_ms

    t1 = perf_counter()
    fifo_sim = SingleFIFOSimulator(kapasitas_wahana=10)
    fifo_logs, fifo_done = fifo_sim.run(visitors)
    fifo_ms = round((perf_counter() - t1) * 1000.0, 3)
    fifo_metrics = evaluate_metrics(fifo_logs, fifo_done, kapasitas_wahana=10, threshold_aging=3)
    fifo_metrics["runtime_ms"] = fifo_ms

    print(f"\n=== SKENARIO: {name} ({len(visitors)} Pengunjung: {vip_total} VIP, {reg_total} REGULER) ===")
    for log in dq_logs:
        penumpang_str = ", ".join(f"{p.id}({p.tipe_tiket[0]})" for p in log.penumpang)
        print(
            f"Kloter {log.kloter:02d} | {log.mode_operasi:<28} | "
            f"Counter: {log.aging_counter_awal}->{log.aging_counter_akhir} | "
            f"VIP={log.vip_terangkut}, REG={log.reguler_terangkut} "
            f"(CF->VIP:{log.cross_fill_ke_vip}, CF->REG:{log.cross_fill_ke_reguler}) | "
            f"Sisa: VIP={log.sisa_vip}, REG={log.sisa_reguler}"
        )
        print(f"          Penumpang: {penumpang_str}")

    print("\nPerbandingan Metrik (Dual-Queue + Aging vs Baseline Single FIFO):")
    for key in [
        "total_kloter",
        "awt_vip",
        "awt_reguler",
        "mwt_vip",
        "mwt_reguler",
        "starvation_violations",
        "seat_utilization_pct",
        "jains_fairness_index",
        "runtime_ms",
    ]:
        print(f"  - {key:<24}: DualQueue={dq_metrics[key]} | BaselineFIFO={fifo_metrics[key]}")

    return {
        "scenario": name,
        "dataset": os.path.basename(json_path),
        "total_visitors": len(visitors),
        "vip_count": vip_total,
        "reguler_count": reg_total,
        "dual_queue_aging_metrics": dq_metrics,
        "baseline_single_fifo_metrics": fifo_metrics,
        "batch_logs": [log.to_dict() for log in dq_logs],
    }


def main() -> None:
    print("=" * 84)
    print("UAS INF203 - DESAIN DAN ANALISIS ALGORITMA: DUAL-QUEUE + AGING SIMULATOR (v2)")
    print("Tim: Luthfi Asefi (2025071011) & Daniyal Suharya Rosyid (2025072026)")
    print("=" * 84)

    normal_res = run_scenario(
        "Skenario Normal (Seimbang)",
        os.path.join(ROOT_DIR, "data", "visitors_normal.json"),
    )
    flood_res = run_scenario(
        "Skenario Ekstrem (VIP Flood)",
        os.path.join(ROOT_DIR, "data", "visitors_vip_flood.json"),
    )

    output_path = os.path.join(ROOT_DIR, "data", "output_simulation_log.json")
    with open(output_path, mode="w", encoding="utf-8") as f:
        json.dump(
            {
                "project": "UAS-DAA-DualQueue-Aging-v2",
                "parameters": {
                    "kapasitas_wahana": 10,
                    "rasio_vip": 7,
                    "rasio_reguler": 3,
                    "threshold_aging": 3,
                },
                "results": [normal_res, flood_res],
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    print(f"\nLog lengkap simulasi berhasil disimpan ke: {output_path}")


if __name__ == "__main__":
    main()
