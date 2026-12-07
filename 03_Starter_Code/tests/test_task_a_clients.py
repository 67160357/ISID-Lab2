"""Task A: api_clients.py  (TC01, TC02, TC04, TC06, TC07 ระดับ client)"""
import pytest

import api_clients
import config
from conftest import call, free_closed_port


def test_tc01_get_schedule_returns_expected_schedule():
    data = call(api_clients.get_schedule, "65010001", "2026-12-02")
    assert data["student"]["student_id"] == "65010001"
    assert [c["course_code"] for c in data["classes"]] == ["AI201", "IT310"]


def test_tc02_get_available_rooms_returns_rooms():
    data = call(api_clients.get_available_rooms, "2026-12-02", "13:00", "15:00")
    assert data["count"] == 7
    assert {"room_id", "building", "capacity"} <= set(data["rooms"][0])


def test_tc04_unknown_student_raises_helpful_api_error():
    with pytest.raises(api_clients.ApiError) as exc:
        call(api_clients.get_schedule, "65099999", "2026-12-02")
    assert "ไม่พบ" in str(exc.value) and exc.value.status_code == 404


def test_tc07_invalid_time_range_raises_api_error():
    with pytest.raises(api_clients.ApiError) as exc:
        call(api_clients.get_available_rooms, "2026-12-02", "15:00", "13:00")
    assert exc.value.status_code == 400


def test_tc06_service_down_raises_api_error_not_crash(monkeypatch):
    monkeypatch.setattr(config, "SCHEDULE_API_URL", f"http://127.0.0.1:{free_closed_port()}")
    monkeypatch.setattr(config, "ROOM_API_URL", f"http://127.0.0.1:{free_closed_port()}")
    with pytest.raises(api_clients.ApiError) as e1:
        call(api_clients.get_schedule, "65010001")
    with pytest.raises(api_clients.ApiError) as e2:
        call(api_clients.get_available_rooms, "2026-12-02", "13:00", "15:00")
    assert "เชื่อมต่อ" in str(e1.value) and "เชื่อมต่อ" in str(e2.value)
