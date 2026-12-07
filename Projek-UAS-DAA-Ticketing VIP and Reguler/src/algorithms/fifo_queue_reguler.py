from collections import deque
from typing import Deque, Optional

from src.models import Visitor


class RegulerFIFOQueue:
    """
    Algoritma & Struktur Data Jalur Reguler berbasis Doubly-Ended Queue (FIFO).
    - Enqueue (append) : O(1)
    - Dequeue (popleft): O(1)
    - Peek             : O(1)
    """

    def __init__(self) -> None:
        self._queue: Deque[Visitor] = deque()

    def push(self, visitor: Visitor) -> None:
        if visitor.tipe_tiket != "REGULER":
            raise ValueError(
                f"RegulerFIFOQueue hanya menerima tiket REGULER, diterima: {visitor.tipe_tiket}"
            )
        self._queue.append(visitor)

    def pop(self) -> Visitor:
        if not self._queue:
            raise IndexError("Antrean Reguler FIFO kosong.")
        return self._queue.popleft()

    def peek(self) -> Optional[Visitor]:
        return self._queue[0] if self._queue else None

    def __len__(self) -> int:
        return len(self._queue)

    def is_empty(self) -> bool:
        return len(self._queue) == 0
