from models import User
from exceptions import NotFoundError
from repositories.in_memory.store import InMemoryStore


class InMemoryUserRepository:
    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def get(self, user_id: str) -> User | None:
        return self._store.users.get(user_id)

    def get_by_id(self, user_id: str) -> User:
        user = self.get(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        for user in self._store.users.values():
            if user.email == normalized:
                return user
        return None

    def list(self) -> list[User]:
        return list(self._store.users.values())

    def add(self, user: User) -> User:
        self._store.users[user.id] = user
        return user
