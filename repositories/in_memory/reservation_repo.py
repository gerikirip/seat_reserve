from datetime import datetime

from models import Reservation, ReservationStatus
from exceptions import NotFoundError
from repositories.in_memory.store import InMemoryStore


class InMemoryReservationRepository:
    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def get(self, reservation_id: str) -> Reservation | None:
        return self._store.reservations.get(reservation_id)

    def get_by_id(self, reservation_id: str) -> Reservation:
        reservation = self.get(reservation_id)
        if reservation is None:
            raise NotFoundError(f"Reservation {reservation_id} not found")
        return reservation

    def list(self) -> list[Reservation]:
        return list(self._store.reservations.values())

    def add(self, reservation: Reservation) -> Reservation:
        self._store.reservations[reservation.id] = reservation
        return reservation

    def save(self, reservation: Reservation) -> Reservation:
        if reservation.id not in self._store.reservations:
            raise NotFoundError(f"Reservation {reservation.id} not found")
        self._store.reservations[reservation.id] = reservation
        return reservation

    def find_overlapping(
        self,
        seat_id: str,
        start_at: datetime,
        end_at: datetime,
        exclude_reservation_id: str | None = None,
    ) -> list[Reservation]:
        overlapping: list[Reservation] = []
        for reservation in self._store.reservations.values():
            if reservation.status != ReservationStatus.ACTIVE:
                continue
            if reservation.seat_id != seat_id:
                continue
            if exclude_reservation_id and reservation.id == exclude_reservation_id:
                continue
            if reservation.start_at < end_at and start_at < reservation.end_at:
                overlapping.append(reservation)
        return overlapping

    def find_user_overlapping(
        self, user_id: str, start_at: datetime, end_at: datetime
    ) -> list[Reservation]:
        overlapping: list[Reservation] = []
        for reservation in self._store.reservations.values():
            if reservation.status != ReservationStatus.ACTIVE:
                continue
            if reservation.user_id != user_id:
                continue
            if reservation.start_at < end_at and start_at < reservation.end_at:
                overlapping.append(reservation)
        return overlapping
