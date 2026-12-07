import heapq
from typing import List, Optional, Tuple

from src.models import Visitor


class VIPMinHeapQueue:
    """
    Algoritma & Struktur Data Jalur Prioritas VIP berbasis Binary Min-Heap.
    - Enqueue (heappush): O(log n_V)
    - Dequeue (heappop) : O(log n_V)
    - Peek              : O(1)
    Urutan prioritas ditentukan oleh tuple: (priority_score, waktu_masuk, id).
    """

    def __init__(self) -> None:
        self._heap: List[Tuple[int, int, str, Visitor]] = []

    def push(self, visitor: Visitor) -> None:
        if visitor.tipe_tiket != "VIP":
            raise ValueError(f"VIPMinHeapQueue hanya menerima tiket VIP, diterima: {visitor.tipe_tiket}")
        heapq.heappush(
            self._heap,
            (visitor.priority_score, visitor.waktu_masuk, visitor.id, visitor),
        )

    def pop(self) -> Visitor:
        if not self._heap:
            raise IndexError("Antrean VIP Min-Heap kosong.")
        _, _, _, visitor = heapq.heappop(self._heap)
        return visitor

    def peek(self) -> Optional[Visitor]:
        return self._heap[0][3] if self._heap else None

    def __len__(self) -> int:
        return len(self._heap)

    def is_empty(self) -> bool:
        return len(self._heap) == 0
