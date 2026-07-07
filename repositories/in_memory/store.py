from dataclasses import dataclass, field

from models import Desk, Floor, Reservation, Seat, User


@dataclass
class InMemoryStore:
    floors: dict[str, Floor] = field(default_factory=dict)
    desks: dict[str, Desk] = field(default_factory=dict)
    seats: dict[str, Seat] = field(default_factory=dict)
    users: dict[str, User] = field(default_factory=dict)
    reservations: dict[str, Reservation] = field(default_factory=dict)
