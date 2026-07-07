from models import Desk
from exceptions import NotFoundError
from repositories.in_memory.store import InMemoryStore


class InMemoryDeskRepository:
    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def get(self, desk_id: str) -> Desk | None:
        return self._store.desks.get(desk_id)

    def get_by_id(self, desk_id: str) -> Desk:
        desk = self.get(desk_id)
        if desk is None:
            raise NotFoundError(f"Desk {desk_id} not found")
        return desk

    def list(self) -> list[Desk]:
        return list(self._store.desks.values())

    def add(self, desk: Desk) -> Desk:
        self._store.desks[desk.id] = desk
        return desk
