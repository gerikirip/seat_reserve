from dataclasses import dataclass
import uuid


@dataclass
class User:
    id: str
    name: str
    email: str

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("name cannot be empty")
        self.email = self.email.strip().lower()
        if "@" not in self.email:
            raise ValueError("invalid email")

    def describe(self) -> str:
        return f"{self.name} ({self.email})"

    @classmethod
    def create(cls, name: str, email: str) -> "User":
        return cls(id=str(uuid.uuid4()), name=name, email=email)
