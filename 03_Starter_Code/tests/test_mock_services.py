"""ทดสอบ Mock Services (ผ่านตั้งแต่เริ่ม — ไม่เกี่ยวกับโค้ดของนักศึกษา) รวม TC10 ระดับ service"""
from fastapi.testclient import TestClient

import room_service
import schedule_service

sched = TestClient(schedule_service.app)
rooms = TestClient(room_service.app)


def room_ids(start, end, date="2026-12-02"):
    r = rooms.get("/api/rooms/available", params={"date": date, "start": start, "end": end})
    assert r.status_code == 200, r.text
    return [x["room_id"] for x in r.json()["rooms"]]


def test_schedule_valid_student():
    r = sched.get("/api/schedule", params={"student_id": "65010001", "date": "2026-12-02"})
    assert r.status_code == 200
    body = r.json()
    assert body["student"]["name"] == "สมชาย ใจดี"
    assert [c["course_code"] for c in body["classes"]] == ["AI201", "IT310"]


def test_schedule_without_date_returns_all_days():
    assert sched.get("/api/schedule", params={"student_id": "65010001"}).json()["count"] == 3


def test_schedule_unknown_student_404():
    r = sched.get("/api/schedule", params={"student_id": "65099999"})
    assert r.status_code == 404 and "ไม่พบ" in r.json()["detail"]["message"]


def test_schedule_invalid_inputs_400():
    assert sched.get("/api/schedule").status_code == 400
    assert sched.get("/api/schedule", params={"student_id": "abc"}).status_code == 400
    assert sched.get("/api/schedule", params={"student_id": "65010001", "date": "2026-99-99"}).status_code == 400


def test_schedule_student_without_classes():
    assert sched.get("/api/schedule", params={"student_id": "65010004", "date": "2026-12-02"}).json()["count"] == 0
    assert sched.get("/api/schedule", params={"student_id": "65010005"}).json()["count"] == 0


def test_rooms_expected_sets():
    assert room_ids("13:00", "15:00") == ["ENG-201", "ENG-301", "LIB-A1", "LIB-A2", "LIB-B1", "SC-102", "SC-301"]
    assert room_ids("15:00", "17:00") == ["ENG-201", "ENG-204", "LIB-A1", "LIB-B1", "SC-102", "SC-301"]
    assert room_ids("12:30", "14:30") == ["ENG-301", "LIB-A1", "LIB-A2", "LIB-B1", "SC-102", "SC-301"]


def test_rooms_none_available():
    assert room_ids("17:00", "19:00") == []


def test_tc10_boundary_overlap_is_not_conflict():
    # ENG-201 จองถึง 13:00 พอดี และ LIB-A2 จองตั้งแต่ 15:00 พอดี -> ต้องว่างในช่วง 13:00-15:00
    ids = room_ids("13:00", "15:00")
    assert "ENG-201" in ids and "LIB-A2" in ids
    # แต่ถ้าช่วงเวลาซ้อนกันจริงแม้เพียงเล็กน้อย ต้องไม่ว่าง
    assert "ENG-201" not in room_ids("12:59", "15:00")
    assert "LIB-A2" not in room_ids("13:00", "15:01")


def test_rooms_other_date_has_different_bookings():
    assert "SC-102" not in room_ids("09:00", "10:00", date="2026-12-03")
    assert len(room_ids("09:00", "10:00", date="2026-12-04")) == 10


def test_rooms_validation():
    def status(**p):
        return rooms.get("/api/rooms/available", params=p).status_code
    assert status() == 400
    assert status(date="2026-13-01", start="10:00", end="11:00") == 400
    assert status(date="2026-12-02", start="25:00", end="26:00") == 400
    assert status(date="2026-12-02", start="15:00", end="13:00") == 400
    assert status(date="2026-12-02", start="13:00", end="13:00") == 400
    assert status(date="2026-12-02", start="07:00", end="09:00") == 400
    assert status(date="2026-12-02", start="19:00", end="21:00") == 400
