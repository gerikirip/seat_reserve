from exceptions import DuplicateEmailError
from models import User
from repositories.in_memory.user_repo import InMemoryUserRepository


class UserService:
    def __init__(self, users: InMemoryUserRepository) -> None:
        self._users = users

    def create_user(self, name: str, email: str) -> User:
        if self._users.get_by_email(email) is not None:
            raise DuplicateEmailError(f"User with email {email} already exists")

        user = User.create(name, email)
        return self._users.add(user)

    def list_users(self) -> list[User]:
        return self._users.list()

    def get_by_email(self, email: str) -> User | None:
        return self._users.get_by_email(email)
