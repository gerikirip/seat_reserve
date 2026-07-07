import pytest

from exceptions import DuplicateEmailError
from models import User

class TestUserServiceCreateUser:
    def test_create_user_success(self, user_service, mock_user_repo):
        mock_user_repo.get_by_email.return_value = None
        mock_user_repo.add.side_effect = lambda user: user

        user = user_service.create_user("User1", "u1@email.com")

        assert user.name == "User1"
        assert user.email == "u1@email.com"
        mock_user_repo.get_by_email.assert_called_once_with("u1@email.com")
        mock_user_repo.add.assert_called_once()

    def test_create_user_duplicate_email(self, user_service, mock_user_repo):
        mock_user_repo.get_by_email.return_value = User(
            id="u1", name="Existing", email="bad@email.com"
        )

        with pytest.raises(DuplicateEmailError):
            user_service.create_user("bad", "bad@email.com")

        mock_user_repo.add.assert_not_called()


class TestUserServiceListUsers:
    def test_list_users_empty(self, user_service, mock_user_repo):
        mock_user_repo.list.return_value = []

        users = user_service.list_users()

        assert len(users) == 0

    def test_list_users_returns_all(self, user_service, mock_user_repo):
        expected = [
            User(id="u1", name="User1", email="u1@email.com"),
            User(id="u2", name="User2", email="u2@email.com"),
        ]
        mock_user_repo.list.return_value = expected

        users = user_service.list_users()

        assert users == expected
        mock_user_repo.list.assert_called_once()


class TestUserServiceGetByEmail:
    def test_get_by_email_found(self, user_service, mock_user_repo):
        expected = User(id="u1", name="User1", email="u1@mail.com")
        mock_user_repo.get_by_email.return_value = expected

        result = user_service.get_by_email("u1@mail.com")

        assert result == expected
        mock_user_repo.get_by_email.assert_called_once_with("u1@mail.com")

    def test_get_by_email_not_found(self, user_service, mock_user_repo):
        mock_user_repo.get_by_email.return_value = None

        result = user_service.get_by_email("missing@example.com")

        assert result is None
        mock_user_repo.get_by_email.assert_called_once_with("missing@example.com")
