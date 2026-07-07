from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from services import LayoutService, ReservationService, UserService


@pytest.fixture
def utc():
    def _make(hour: int, minute: int = 0, day: int = 10) -> datetime:
        return datetime(2026, 7, day, hour, minute, tzinfo=timezone.utc)

    return _make


@pytest.fixture
def mock_user_repo():
    return Mock()


@pytest.fixture
def user_service(mock_user_repo):
    return UserService(mock_user_repo)


@pytest.fixture
def mock_floor_repo():
    return Mock()


@pytest.fixture
def mock_desk_repo():
    return Mock()


@pytest.fixture
def mock_seat_repo():
    return Mock()


@pytest.fixture
def layout_service(mock_floor_repo, mock_desk_repo, mock_seat_repo):
    return LayoutService(mock_floor_repo, mock_desk_repo, mock_seat_repo)


@pytest.fixture
def mock_reservation_repo():
    return Mock()


@pytest.fixture
def mock_office_hours():
    return Mock()


@pytest.fixture
def reservation_service(
    mock_reservation_repo,
    mock_seat_repo,
    mock_user_repo,
    mock_office_hours,
):
    return ReservationService(
        mock_reservation_repo,
        mock_seat_repo,
        mock_user_repo,
        mock_office_hours,
    )
