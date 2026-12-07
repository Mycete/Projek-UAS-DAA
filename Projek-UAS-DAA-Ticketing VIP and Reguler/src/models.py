from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Visitor:
    """Representasi entitas pengunjung wahana bermain."""
    id: str
    nama: str
    tipe_tiket: str
    waktu_masuk: int
    priority_score: int = 99
    kloter_masuk: int = 0
    kloter_berangkat: Optional[int] = None
    jalur_kursi: str = ""

    def __post_init__(self) -> None:
        self.tipe_tiket = self.tipe_tiket.strip().upper()
        if self.tipe_tiket not in {"VIP", "REGULER"}:
            raise ValueError(
                f"Tipe tiket tidak valid: '{self.tipe_tiket}'. Harus 'VIP' atau 'REGULER'."
            )
        if self.waktu_masuk < 0:
            raise ValueError(f"waktu_masuk tidak boleh negatif: {self.waktu_masuk}")
        if self.tipe_tiket == "VIP" and self.priority_score < 1:
            raise ValueError(f"priority_score VIP harus >= 1, diterima: {self.priority_score}")

    @property
    def waiting_kloter(self) -> int:
        if self.kloter_berangkat is None:
            return 0
        return max(0, self.kloter_berangkat - self.kloter_masuk)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["waiting_kloter"] = self.waiting_kloter
        return data


@dataclass
class BatchLog:
    """Log pemberangkatan satu kloter wahana."""
    kloter: int
    mode_operasi: str
    aging_counter_awal: int
    kuota_vip: int
    kuota_reguler: int
    penumpang: List[Visitor] = field(default_factory=list)
    vip_terangkut: int = 0
    reguler_terangkut: int = 0
    cross_fill_ke_vip: int = 0
    cross_fill_ke_reguler: int = 0
    sisa_vip: int = 0
    sisa_reguler: int = 0
    aging_counter_akhir: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kloter": self.kloter,
            "mode_operasi": self.mode_operasi,
            "aging_counter_awal": self.aging_counter_awal,
            "kuota_vip": self.kuota_vip,
            "kuota_reguler": self.kuota_reguler,
            "vip_terangkut": self.vip_terangkut,
            "reguler_terangkut": self.reguler_terangkut,
            "cross_fill_ke_vip": self.cross_fill_ke_vip,
            "cross_fill_ke_reguler": self.cross_fill_ke_reguler,
            "sisa_vip": self.sisa_vip,
            "sisa_reguler": self.sisa_reguler,
            "aging_counter_akhir": self.aging_counter_akhir,
            "penumpang": [
                {
                    "id": p.id,
                    "nama": p.nama,
                    "tipe_tiket": p.tipe_tiket,
                    "priority_score": p.priority_score,
                    "jalur_kursi": p.jalur_kursi,
                    "waiting_kloter": p.waiting_kloter,
                }
                for p in self.penumpang
            ],
        }
