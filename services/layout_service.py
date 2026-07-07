from exceptions import ValidationError
from models import Desk, Floor, Seat
from repositories.in_memory.desk_repo import InMemoryDeskRepository
from repositories.in_memory.floor_repo import InMemoryFloorRepository
from repositories.in_memory.seat_repo import InMemorySeatRepository


class LayoutService:
    def __init__(
        self,
        floors: InMemoryFloorRepository,
        desks: InMemoryDeskRepository,
        seats: InMemorySeatRepository,
    ) -> None:
        self._floors = floors
        self._desks = desks
        self._seats = seats

    def create_floor(self, name: str, floor_number: int) -> Floor:
        floor = Floor.create(name, floor_number)
        return self._floors.add(floor)

    def list_floors(self) -> list[Floor]:
        return self._floors.list()

    def create_desk(self, floor_id: str, label: str) -> Desk:
        self._floors.get_by_id(floor_id)
        desk = Desk.create(floor_id, label)
        return self._desks.add(desk)

    def list_desks(self) -> list[Desk]:
        return self._desks.list()

    def list_desks_for_floor(self, floor_id: str) -> list[Desk]:
        self._floors.get_by_id(floor_id)
        return [d for d in self._desks.list() if d.floor_id == floor_id]

    def create_seat(self, desk_id: str, label: str) -> Seat:
        self._desks.get_by_id(desk_id)
        seat = Seat.create(desk_id, label)
        return self._seats.add(seat)

    def list_seats(self) -> list[Seat]:
        return self._seats.list()

    def list_seats_for_desk(self, desk_id: str) -> list[Seat]:
        self._desks.get_by_id(desk_id)
        return [s for s in self._seats.list() if s.desk_id == desk_id]

    def deactivate_seat(self, seat_id: str) -> Seat:
        seat = self._seats.get_by_id(seat_id)
        if not seat.is_active:
            raise ValidationError(f"Seat {seat_id} is already inactive")
        seat.is_active = False
        return self._seats.save(seat)

    def get_seat_display_path(self, seat_id: str) -> str:
        """Return 'floor / desk / seat' label for a seat."""
        seat = self._seats.get_by_id(seat_id)
        desk = self._desks.get_by_id(seat.desk_id)
        floor = self._floors.get_by_id(desk.floor_id)
        return f"{floor.name} / {desk.label} / {seat.label}"
