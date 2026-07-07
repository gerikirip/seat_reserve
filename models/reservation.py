from enum import Enum
from datetime import datetime, timezone
from dataclasses import dataclass
import uuid


class ReservationStatus(Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


@dataclass
class Reservation:
    id: str
    seat_id: str
    user_id: str
    start_at: datetime
    end_at: datetime
    status: ReservationStatus = ReservationStatus.ACTIVE

    def __post_init__(self) -> None:
        if not self.seat_id:
            raise ValueError("seat_id cannot be empty")
        if not self.user_id:
            raise ValueError("user_id cannot be empty")

        if self.start_at.tzinfo is None or self.end_at.tzinfo is None:
            raise ValueError("start_at and end_at must be timezone-aware")

        self.start_at = self.start_at.astimezone(timezone.utc)
        self.end_at = self.end_at.astimezone(timezone.utc)

        if self.start_at >= self.end_at:
            raise ValueError("start_at must be before end_at")

    def describe(self) -> str:
        return (
            f"seat {self.seat_id}: "
            f"{self.start_at.isoformat()} -> {self.end_at.isoformat()} "
            f"[{self.status.value}]"
        )

    @classmethod
    def create(
        cls,
        seat_id: str,
        user_id: str,
        start_at: datetime,
        end_at: datetime,
        status: ReservationStatus = ReservationStatus.ACTIVE,
    ):
        return cls(
            id=str(uuid.uuid4()),
            seat_id=seat_id,
            user_id=user_id,
            start_at=start_at,
            end_at=end_at,
            status=status,
        )
