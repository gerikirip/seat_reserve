from models import Floor
from exceptions import NotFoundError
from repositories.in_memory.store import InMemoryStore


class InMemoryFloorRepository:
    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def get(self, floor_id: str) -> Floor | None:
        return self._store.floors.get(floor_id)

    def get_by_id(self, floor_id: str) -> Floor:
        floor = self.get(floor_id)
        if floor is None:
            raise NotFoundError(f"Floor {floor_id} not found")
        return floor
    
    def list(self) -> list[Floor]:
        return list(self._store.floors.values())

    def add(self, floor: Floor) -> Floor:
        self._store.floors[floor.id] = floor
        return floor
