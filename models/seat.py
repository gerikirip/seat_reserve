from dataclasses import dataclass
import uuid


@dataclass
class Seat:
    id: str
    desk_id: str
    label: str
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.desk_id:
            raise ValueError("desk_id cannot be empty")
        self.label = self.label.strip()
        if not self.label:
            raise ValueError("label cannot be empty")

    def describe(self) -> str:
        return f"{self.label} on desk {self.desk_id}"

    @classmethod
    def create(cls, desk_id: str, label: str) -> "Seat":
        return cls(
            id=str(uuid.uuid4()), desk_id=desk_id, label=label
        )
