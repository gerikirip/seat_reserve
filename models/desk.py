from dataclasses import dataclass
import uuid


@dataclass
class Desk:
    id: str
    floor_id: str
    label: str

    def __post_init__(self) -> None:
        if not self.floor_id:
            raise ValueError("floor_id cannot be empty")
        self.label = self.label.strip()
        if not self.label:
            raise ValueError("label cannot be empty")

    def describe(self) -> str:
        return f"{self.label} on floor {self.floor_id}"

    @classmethod
    def create(cls, floor_id: str, label: str) -> "Desk":
        return cls(id=str(uuid.uuid4()), floor_id=floor_id, label=label)
