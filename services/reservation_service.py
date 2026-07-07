from exceptions import SeatNotAvailableError, ValidationError
from datetime import datetime

from config import OfficeHours
from models import Reservation, Seat
from models.reservation import ReservationStatus
from repositories.in_memory.reservation_repo import InMemoryReservationRepository
from repositories.in_memory.seat_repo import InMemorySeatRepository
from repositories.in_memory.user_repo import InMemoryUserRepository


class ReservationService:
    def __init__(
        self,
        reservations: InMemoryReservationRepository,
        seats: InMemorySeatRepository,
        users: InMemoryUserRepository,
        office_hours: OfficeHours,
    ) -> None:
        self._reservations = reservations
        self._seats = seats
        self._users = users
        self._office_hours = office_hours

    def book(
        self,
        seat_id: str,
        user_id: str,
        start_at: datetime,
        end_at: datetime,
    ) -> Reservation:
        seat = self._seats.get_by_id(seat_id)
        self._users.get_by_id(user_id)
        if not seat.is_active:
            raise ValidationError(f"Seat {seat_id} is inactive")
        if not self._office_hours.contains(start_at, end_at):
            raise ValidationError("Booking must be within office hours")
        if self._reservations.find_overlapping(seat_id, start_at, end_at):
            raise SeatNotAvailableError("Seat is already booked for that time range")
        if self._reservations.find_user_overlapping(user_id, start_at, end_at):
            raise ValidationError("You already have a booking during this time")
        reservation = Reservation.create(seat_id, user_id, start_at, end_at)
        return self._reservations.add(reservation)

    def cancel(self, reservation_id: str) -> Reservation:
        reservation = self._reservations.get_by_id(reservation_id)
        if reservation.status == ReservationStatus.CANCELLED:
            raise ValidationError(f"Reservation {reservation_id} is already CANCELLED")
        reservation.status = ReservationStatus.CANCELLED
        return self._reservations.save(reservation)

    def list_for_user(self, user_id: str) -> list[Reservation]:
        return [r for r in self._reservations.list() if r.user_id == user_id]

    def list_for_seat(self, seat_id: str) -> list[Reservation]:
        return [r for r in self._reservations.list() if r.seat_id == seat_id]

    def find_available_seats(
        self,
        start_at: datetime,
        end_at: datetime,
    ) -> list[Seat]:
        return [
            seat for seat in self._seats.list()
            if seat.is_active
            and self._office_hours.contains(start_at, end_at)
            and not self._reservations.find_overlapping(seat.id, start_at, end_at)
        ]
