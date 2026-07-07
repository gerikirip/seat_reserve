from dataclasses import dataclass
import uuid


@dataclass
class Floor:
    id: str
    name: str
    floor_number: int

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("name cannot be empty")
        if self.floor_number < 0:
            raise ValueError("floor_number must be >= 0")

    def describe(self) -> str:
        return f"{self.name} : {self.floor_number}"

    @classmethod
    def create(cls, name: str, floor_number: int) -> "Floor":
        return cls(id=str(uuid.uuid4()), name=name, floor_number=floor_number)
