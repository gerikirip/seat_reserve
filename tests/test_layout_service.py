import pytest

from exceptions import NotFoundError, ValidationError
from models import Desk, Floor, Seat


class TestLayoutServiceFloors:
    def test_create_floor(self, layout_service, mock_floor_repo):
        mock_floor_repo.add.side_effect = lambda floor: floor

        floor = layout_service.create_floor("Ground", 0)

        assert floor.name == "Ground"
        assert floor.floor_number == 0
        mock_floor_repo.add.assert_called_once()

    def test_list_floors(self, layout_service, mock_floor_repo):
        expected = [
            Floor(id="f1", name="Ground", floor_number=0),
            Floor(id="f2", name="First", floor_number=1),
        ]
        mock_floor_repo.list.return_value = expected

        result = layout_service.list_floors()

        assert result == expected
        mock_floor_repo.list.assert_called_once()


class TestLayoutServiceDesks:
    def test_create_desk_success(self, layout_service, mock_floor_repo, mock_desk_repo):
        mock_floor_repo.get_by_id.return_value = Floor(
            id="f1", name="Ground", floor_number=0
        )
        mock_desk_repo.add.side_effect = lambda desk: desk

        desk = layout_service.create_desk("f1", "D1")

        assert desk.floor_id == "f1"
        assert desk.label == "D1"
        mock_floor_repo.get_by_id.assert_called_once_with("f1")
        mock_desk_repo.add.assert_called_once()

    def test_create_desk_missing_floor(
        self, layout_service, mock_floor_repo, mock_desk_repo
    ):
        mock_floor_repo.get_by_id.side_effect = NotFoundError("Floor bad not found")

        with pytest.raises(NotFoundError):
            layout_service.create_desk("bad", "D1")

        mock_desk_repo.add.assert_not_called()

    def test_list_desks_for_floor(self, layout_service, mock_floor_repo, mock_desk_repo):
        mock_floor_repo.get_by_id.return_value = Floor(
            id="f1", name="Ground", floor_number=0
        )
        mock_desk_repo.list.return_value = [
            Desk(id="d1", floor_id="f1", label="D1"),
            Desk(id="d2", floor_id="f2", label="D2"),
        ]

        desks = layout_service.list_desks_for_floor("f1")

        assert len(desks) == 1
        assert desks[0].id == "d1"
        mock_floor_repo.get_by_id.assert_called_once_with("f1")


class TestLayoutServiceSeats:
    def test_create_seat_success(self, layout_service, mock_desk_repo, mock_seat_repo):
        mock_desk_repo.get_by_id.return_value = Desk(id="d1", floor_id="f1", label="D1")
        mock_seat_repo.add.side_effect = lambda seat: seat

        seat = layout_service.create_seat("d1", "A")

        assert seat.desk_id == "d1"
        assert seat.label == "A"
        assert seat.is_active is True
        mock_desk_repo.get_by_id.assert_called_once_with("d1")
        mock_seat_repo.add.assert_called_once()

    def test_create_seat_missing_desk(
        self, layout_service, mock_desk_repo, mock_seat_repo
    ):
        mock_desk_repo.get_by_id.side_effect = NotFoundError("Desk bad not found")

        with pytest.raises(NotFoundError):
            layout_service.create_seat("bad", "A")

        mock_seat_repo.add.assert_not_called()

    def test_list_seats_for_desk(self, layout_service, mock_desk_repo, mock_seat_repo):
        mock_desk_repo.get_by_id.return_value = Desk(id="d1", floor_id="f1", label="D1")
        mock_seat_repo.list.return_value = [
            Seat(id="s1", desk_id="d1", label="A"),
            Seat(id="s2", desk_id="d2", label="B"),
        ]

        seats = layout_service.list_seats_for_desk("d1")

        assert len(seats) == 1
        assert seats[0].id == "s1"
        mock_desk_repo.get_by_id.assert_called_once_with("d1")

    def test_deactivate_seat(self, layout_service, mock_seat_repo):
        seat = Seat(id="s1", desk_id="d1", label="A", is_active=True)
        mock_seat_repo.get_by_id.return_value = seat
        mock_seat_repo.save.side_effect = lambda s: s

        result = layout_service.deactivate_seat("s1")

        assert result.is_active is False
        mock_seat_repo.save.assert_called_once()

    def test_deactivate_seat_already_inactive(self, layout_service, mock_seat_repo):
        seat = Seat(id="s1", desk_id="d1", label="A", is_active=False)
        mock_seat_repo.get_by_id.return_value = seat

        with pytest.raises(ValidationError, match="already inactive"):
            layout_service.deactivate_seat("s1")

        mock_seat_repo.save.assert_not_called()

    def test_get_seat_display_path(
        self, layout_service, mock_seat_repo, mock_desk_repo, mock_floor_repo
    ):
        mock_seat_repo.get_by_id.return_value = Seat(id="s1", desk_id="d1", label="A")
        mock_desk_repo.get_by_id.return_value = Desk(id="d1", floor_id="f1", label="D1")
        mock_floor_repo.get_by_id.return_value = Floor(
            id="f1", name="Ground", floor_number=0
        )

        path = layout_service.get_seat_display_path("s1")

        assert path == "Ground / D1 / A"
