from models import ReservationStatus
from unittest.mock import Mock

import pytest

from exceptions import SeatNotAvailableError, ValidationError
from models import Reservation, Seat, User


class TestReservationServiceBook:
    def test_book_success(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        mock_user_repo,
        mock_office_hours,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)
        mock_seat_repo.get_by_id.return_value = Seat(id="s1", desk_id="D1", label="S1")
        mock_user_repo.get_by_id.return_value = User(
            id="u1", name="User1", email="u1@mail.com"
        )
        mock_office_hours.contains.return_value = True
        mock_reservation_repo.find_overlapping.return_value = []
        mock_reservation_repo.find_user_overlapping.return_value = []
        mock_reservation_repo.add.side_effect = lambda reservation: reservation

        reservation = reservation_service.book("s1", "u1", start_at, end_at)

        assert reservation.seat_id == "s1"
        assert reservation.user_id == "u1"
        assert reservation.start_at == start_at
        assert reservation.end_at == end_at
        mock_reservation_repo.add.assert_called_once()

    def test_book_inactive_seat(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)
        mock_seat_repo.get_by_id.return_value = Seat(
            id="s1", desk_id="D1", label="S1", is_active=False
        )

        with pytest.raises(ValidationError, match="inactive"):
            reservation_service.book("s1", "u1", start_at, end_at)

        mock_reservation_repo.add.assert_not_called()

    def test_book_outside_office_hours(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        mock_user_repo,
        mock_office_hours,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)
        mock_seat_repo.get_by_id.return_value = Seat(id="s1", desk_id="D1", label="S1")
        mock_user_repo.get_by_id.return_value = User(
            id="u1", name="User1", email="u1@mail.com"
        )
        mock_office_hours.contains.return_value = False

        with pytest.raises(ValidationError):
            reservation_service.book("s1", "u1", start_at, end_at)

        mock_reservation_repo.add.assert_not_called()

    def test_book_seat_overlap(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        mock_user_repo,
        mock_office_hours,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)
        mock_seat_repo.get_by_id.return_value = Seat(id="s1", desk_id="D1", label="S1")
        mock_user_repo.get_by_id.return_value = User(
            id="u1", name="User1", email="u1@mail.com"
        )
        mock_office_hours.contains.return_value = True
        mock_reservation_repo.find_overlapping.return_value = [
            Reservation(
                id="r1",
                seat_id="s1",
                user_id="u2",
                start_at=utc(9),
                end_at=utc(12),
            )
        ]

        with pytest.raises(SeatNotAvailableError):
            reservation_service.book("s1", "u1", start_at, end_at)

        mock_reservation_repo.add.assert_not_called()

    def test_book_user_overlap(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        mock_user_repo,
        mock_office_hours,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)
        mock_seat_repo.get_by_id.return_value = Seat(id="s1", desk_id="D1", label="S1")
        mock_user_repo.get_by_id.return_value = User(
            id="u1", name="User1", email="u1@mail.com"
        )
        mock_office_hours.contains.return_value = True
        mock_reservation_repo.find_overlapping.return_value = []
        mock_reservation_repo.find_user_overlapping.return_value = [
            Reservation(
                id="r1",
                seat_id="s2",
                user_id="u1",
                start_at=utc(9),
                end_at=utc(12),
            )
        ]

        with pytest.raises(ValidationError):
            reservation_service.book("s1", "u1", start_at, end_at)

        mock_reservation_repo.add.assert_not_called()


class TestReservationServiceCancel:
    def test_cancel_success(self, reservation_service, mock_reservation_repo, utc):
        mock_reservation_repo.get_by_id.return_value = Reservation(
            id="r1",
            seat_id="s1",
            user_id="u2",
            start_at=utc(9),
            end_at=utc(12),
        )

        reservation = reservation_service.cancel("r1")

        reservation.status == ReservationStatus.CANCELLED

        mock_reservation_repo.save.assert_called_once()

    def test_cancel_already_cancelled(
        self, reservation_service, mock_reservation_repo, utc
    ):
        mock_reservation_repo.get_by_id.return_value = Reservation(
            id="r1",
            seat_id="s1",
            user_id="u2",
            start_at=utc(9),
            end_at=utc(12),
            status=ReservationStatus.CANCELLED,
        )

        with pytest.raises(ValidationError):
            reservation_service.cancel("r1")

        mock_reservation_repo.save.assert_not_called()


class TestReservationServiceList:
    def test_list_for_user(self, reservation_service, mock_reservation_repo, utc):
        expected = [
            Reservation(
                id="r1",
                seat_id="s1",
                user_id="u2",
                start_at=utc(9),
                end_at=utc(12),
            ),
            Reservation(
                id="r2",
                seat_id="s1",
                user_id="u2",
                start_at=utc(12),
                end_at=utc(15),
            ),
            Reservation(
                id="r3",
                seat_id="s2",
                user_id="u3",
                start_at=utc(12),
                end_at=utc(15),
            ),
        ]
        mock_reservation_repo.list.return_value = expected

        reservations = reservation_service.list_for_user("u2")

        assert len(reservations) == 2
        assert reservations[0].id == "r1"
        assert reservations[1].id == "r2"

        mock_reservation_repo.list.assert_called_once()

    def test_list_for_seat(self, reservation_service, mock_reservation_repo, utc):
        expected = [
            Reservation(
                id="r1",
                seat_id="s1",
                user_id="u2",
                start_at=utc(9),
                end_at=utc(12),
            ),
            Reservation(
                id="r2",
                seat_id="s1",
                user_id="u2",
                start_at=utc(12),
                end_at=utc(15),
            ),
            Reservation(
                id="r3",
                seat_id="s2",
                user_id="u3",
                start_at=utc(12),
                end_at=utc(15),
            ),
        ]
        mock_reservation_repo.list.return_value = expected

        reservations = reservation_service.list_for_seat("s1")

        assert len(reservations) == 2
        assert reservations[0].id == "r1"
        assert reservations[1].id == "r2"

        mock_reservation_repo.list.assert_called_once()


class TestReservationServiceFindAvailable:
    def test_find_available_seats(
        self,
        reservation_service,
        mock_reservation_repo,
        mock_seat_repo,
        mock_office_hours,
        utc,
    ):
        start_at = utc(9)
        end_at = utc(12)

        mock_seat_repo.list.return_value = [
            Seat(id="s1", desk_id="d1", label="A", is_active=True),  # free
            Seat(id="s2", desk_id="d1", label="B", is_active=True),  # booked
            Seat(id="s3", desk_id="d1", label="C", is_active=False),  # inactive
        ]
        mock_office_hours.contains.return_value = True

        def overlapping(seat_id, start, end, exclude_reservation_id=None):
            return [Mock()] if seat_id == "s2" else []

        mock_reservation_repo.find_overlapping.side_effect = overlapping

        available_seats = reservation_service.find_available_seats(start_at, end_at)

        assert len(available_seats) == 1
        assert available_seats[0].id == "s1"
        mock_seat_repo.list.assert_called_once()
        assert mock_office_hours.contains.call_count == 2
        mock_office_hours.contains.assert_called_with(start_at, end_at)

    def test_find_available_seats_outside_office_hours(
        self,
        reservation_service,
        mock_seat_repo,
        mock_office_hours,
        utc,
    ):
        mock_seat_repo.list.return_value = [
            Seat(id="s1", desk_id="d1", label="A", is_active=True),
        ]
        mock_office_hours.contains.return_value = False

        available_seats = reservation_service.find_available_seats(utc(9), utc(12))

        assert available_seats == []
        mock_seat_repo.list.assert_called_once()
