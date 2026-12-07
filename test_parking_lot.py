"""Unit test cho PHẦN B (REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime
import pytest
from parking_app import ParkingLot


def t(hour: int, minute: int) -> datetime:
    return datetime(2026, 12, 4, hour, minute)


class ParkingLotCase:
    """Lớp cha chuẩn bị bãi giữ xe mới trước mỗi test để đảm bảo test isolation."""

    def setup_method(self):
        self.lot = ParkingLot(capacity=5)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.debts.clear()
        self.lot.blacklist.clear()


class TestReq06CanEnter(ParkingLotCase):
    def test_positive_valid_plate_no_blacklist_no_debt_can_enter(self):
        # Arrange
        plate = "59A-00001"
        # Act
        allowed = self.lot.can_enter(plate)
        # Assert
        assert allowed is True

    def test_negative_blacklisted_plate_not_allowed(self):
        # Arrange
        plate = "59A-00002"
        self.lot.blacklist.add(plate)
        # Act & Assert
        assert self.lot.can_enter(plate) is False
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "CAR", t(8, 0))

    def test_negative_invalid_plate_not_allowed(self):
        # Arrange
        plate = "abc"
        # Act & Assert
        assert self.lot.can_enter(plate) is False
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "CAR", t(8, 0))

    def test_edge_debt_just_below_limit_can_enter(self):
        # Arrange
        plate = "59A-00003"
        self.lot.debts[plate] = 99_999
        # Act
        allowed = self.lot.can_enter(plate)
        # Assert
        assert allowed is True

    def test_edge_debt_at_limit_100000_not_allowed(self):
        # Arrange
        plate = "59A-00004"
        self.lot.debts[plate] = 100_000
        # Act & Assert
        assert self.lot.can_enter(plate) is False
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(plate, "CAR", t(8, 0))


class TestReq07CheckInSuccess(ParkingLotCase):
    def test_positive_check_in_records_vehicle_and_increments_occupied(self):
        # Arrange
        lot = ParkingLot(2)
        # Act
        lot.check_in("59A-00005", "CAR", t(8, 0))
        # Assert
        assert lot.occupied == 1
        assert lot.inside["59A-00005"] == ("CAR", t(8, 0))

    def test_edge_check_in_fills_single_capacity_lot(self):
        # Arrange
        lot = ParkingLot(1)
        # Act
        lot.check_in("59A-00006", "CAR", t(8, 0))
        # Assert
        assert lot.occupied == 1
        assert "59A-00006" in lot.inside


class TestReq08LotFull(ParkingLotCase):
    def test_negative_lot_full_raises_and_keeps_state(self):
        # Arrange
        lot = ParkingLot(1)
        lot.check_in("59A-00001", "CAR", t(8, 0))
        # Act & Assert
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in("59A-00007", "CAR", t(8, 0))
        assert lot.occupied == 1
        assert "59A-00007" not in lot.inside

    def test_edge_check_in_last_available_spot_succeeds(self):
        # Arrange
        lot = ParkingLot(2)
        lot.check_in("59A-00001", "CAR", t(8, 0))
        # Act
        lot.check_in("59A-00008", "CAR", t(8, 0))
        # Assert
        assert lot.occupied == 2
        assert "59A-00008" in lot.inside


class TestReq09AlreadyInside(ParkingLotCase):
    def test_negative_duplicate_check_in_raises_and_keeps_state(self):
        # Arrange
        self.lot.check_in("59A-00009", "CAR", t(8, 0))
        # Act & Assert
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in("59A-00009", "CAR", t(9, 0))
        assert self.lot.occupied == 1
        assert self.lot.inside["59A-00009"] == ("CAR", t(8, 0))

    def test_edge_duplicate_check_in_when_lot_full_prioritizes_lot_full(self):
        # Arrange
        lot = ParkingLot(1)
        lot.check_in("59A-00009", "CAR", t(8, 0))
        # Act & Assert
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in("59A-00009", "CAR", t(9, 0))
        assert lot.occupied == 1


class TestReq10CheckOut(ParkingLotCase):
    def test_positive_check_out_returns_fee_and_updates_state(self):
        # Arrange
        lot = ParkingLot(1)
        lot.check_in("59A-00010", "CAR", t(8, 0))
        # Act
        fee = lot.check_out("59A-00010", t(10, 0), lost_ticket=False)
        # Assert
        assert fee == 20_000
        assert lot.occupied == 0
        assert "59A-00010" not in lot.inside
        assert lot.revenue == 20_000

    def test_edge_multiple_check_outs_accumulate_revenue(self):
        # Arrange
        lot = ParkingLot(2)
        lot.check_in("59A-00001", "MOTORBIKE", t(8, 0))
        lot.check_in("59A-00002", "CAR", t(8, 0))
        # Act
        fee1 = lot.check_out("59A-00001", t(9, 0))   # 1h motorbike = 5.000đ
        fee2 = lot.check_out("59A-00002", t(11, 0))  # 3h car = 30.000đ
        # Assert
        assert fee1 == 5_000
        assert fee2 == 30_000
        assert lot.occupied == 0
        assert lot.inside == {}
        assert lot.revenue == 35_000


class TestReq11NotInside(ParkingLotCase):
    def test_negative_check_out_unknown_plate_raises(self):
        # Arrange: bãi giữ xe đang trống từ setup_method()
        # Act & Assert
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-00011", t(10, 0))
        assert self.lot.occupied == 0
        assert self.lot.revenue == 0

    def test_edge_second_check_out_same_plate_raises(self):
        # Arrange
        self.lot.check_in("59A-00012", "MOTORBIKE", t(8, 0))
        self.lot.check_out("59A-00012", t(9, 0))
        # Act & Assert
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-00012", t(11, 0))
        assert self.lot.occupied == 0
        assert self.lot.revenue == 5_000


class TestReq12LostTicket(ParkingLotCase):
    def test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue(self):
        # Arrange
        self.lot.check_in("59A-00013", "MOTORBIKE", t(8, 0))
        # Act
        fee = self.lot.check_out("59A-00013", t(9, 0), lost_ticket=True)
        # Assert
        assert fee == 55_000
        assert self.lot.revenue == 55_000
        assert self.lot.occupied == 0

    def test_edge_default_lost_ticket_false_no_surcharge(self):
        # Arrange
        self.lot.check_in("59A-00014", "MOTORBIKE", t(8, 0))
        # Act: không truyền tham số lost_ticket (mặc định False)
        fee = self.lot.check_out("59A-00014", t(9, 0))
        # Assert
        assert fee == 5_000
        assert self.lot.revenue == 5_000
        assert self.lot.occupied == 0
