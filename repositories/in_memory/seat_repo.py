from models import Seat
from exceptions import NotFoundError
from repositories.in_memory.store import InMemoryStore


class InMemorySeatRepository:
    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def get(self, seat_id: str) -> Seat | None:
        return self._store.seats.get(seat_id)

    def get_by_id(self, seat_id: str) -> Seat:
        seat = self.get(seat_id)
        if seat is None:
            raise NotFoundError(f"Seat {seat_id} not found")
        return seat

    def list(self) -> list[Seat]:
        return list(self._store.seats.values())

    def add(self, seat: Seat) -> Seat:
        self._store.seats[seat.id] = seat
        return seat

    def save(self, seat: Seat) -> Seat:
        if seat.id not in self._store.seats:
            raise NotFoundError(f"Seat {seat.id} not found")
        self._store.seats[seat.id] = seat
        return seat
