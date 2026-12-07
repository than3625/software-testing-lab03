"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần của EduParking."""
from datetime import datetime
import pytest
from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee


def t(hour: int, minute: int) -> datetime:
    """Hàm hỗ trợ tạo mốc thời gian trong cùng một ngày để test gọn hơn."""
    return datetime(2026, 12, 4, hour, minute)


class TestReq01Plate:
    def test_positive_valid_plate_format(self):
        # Arrange
        plate = "59A-01713"
        # Act
        result = is_valid_plate(plate)
        # Assert
        assert result is True

    @pytest.mark.parametrize("plate", ["59a-01713", "59A-0171"])
    def test_negative_invalid_plate_format(self, plate):
        # Arrange: dữ liệu đầu vào 'plate' được cung cấp từ @pytest.mark.parametrize
        # Act
        result = is_valid_plate(plate)
        # Assert
        assert result is False


class TestReq02ParkedHours:
    def test_positive_rounds_up_partial_hour(self):
        # Arrange
        time_in, time_out = t(8, 0), t(9, 15)
        # Act
        hours = parked_hours(time_in, time_out)
        # Assert
        assert hours == 2

    def test_negative_time_out_before_time_in_raises(self):
        # Arrange
        time_in, time_out = t(9, 0), t(8, 45)
        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(time_in, time_out)

    @pytest.mark.parametrize("time_out, expected", [
        (t(9, 0), 1),
        (t(9, 1), 2),
        (t(8, 59), 1),
        (t(8, 1), 1),
    ])
    def test_edge_around_60_minutes_and_minimum_hour(self, time_out, expected):
        # Arrange
        time_in = t(8, 0)
        # Act
        hours = parked_hours(time_in, time_out)
        # Assert
        assert hours == expected


class TestReq03MotorbikeFee:
    def test_positive_motorbike_fee_with_extra_hours(self):
        # Arrange
        vehicle, hours = "MOTORBIKE", 6
        # Act
        fee = parking_fee(vehicle, hours)
        # Assert
        assert fee == 9_000

    def test_negative_zero_hours_raises(self):
        # Arrange
        vehicle, hours = "MOTORBIKE", 0
        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("hours, expected", [
        (4, 5_000),
        (5, 7_000),
        (3, 5_000),
        (16, 29_000),
        (17, 30_000),
    ])
    def test_edge_motorbike_tiers_and_cap(self, hours, expected):
        # Arrange
        vehicle = "MOTORBIKE"
        # Act
        fee = parking_fee(vehicle, hours)
        # Assert
        assert fee == expected


class TestReq04CarFeeAndVehicle:
    def test_positive_car_fee_with_extra_hours(self):
        # Arrange
        vehicle, hours = "CAR", 4
        # Act
        fee = parking_fee(vehicle, hours)
        # Assert
        assert fee == 40_000

    def test_negative_unknown_vehicle_raises(self):
        # Arrange
        vehicle, hours = "BICYCLE", 2
        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee(vehicle, hours)

    @pytest.mark.parametrize("hours, expected", [
        (2, 20_000),
        (3, 30_000),
        (1, 20_000),
        (20, 200_000),
        (19, 190_000),
        (21, 200_000),
    ])
    def test_edge_car_tiers_and_cap(self, hours, expected):
        # Arrange
        vehicle = "CAR"
        # Act
        fee = parking_fee(vehicle, hours)
        # Assert
        assert fee == expected


class TestReq05OccupancyRate:
    def test_positive_occupancy_rate_percentage(self):
        # Arrange
        occupied, capacity = 1, 4
        # Act
        rate = occupancy_rate(occupied, capacity)
        # Assert
        assert rate == pytest.approx(25.0)

    @pytest.mark.parametrize("capacity", [0, -7])
    def test_negative_non_positive_capacity_raises(self, capacity):
        # Arrange
        occupied = 1
        # Act & Assert
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(occupied, capacity)

    @pytest.mark.parametrize("occupied, capacity, expected", [
        (0, 2, 0.0),    # bãi trống hoàn toàn
        (2, 2, 100.0),  # bãi đầy 100%
    ])
    def test_edge_empty_and_full_lot_rate(self, occupied, capacity, expected):
        # Arrange: bộ (occupied, capacity, expected) từ @pytest.mark.parametrize
        # Act
        rate = occupancy_rate(occupied, capacity)
        # Assert
        assert rate == pytest.approx(expected)
