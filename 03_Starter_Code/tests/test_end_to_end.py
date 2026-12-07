"""ทดสอบรวม: คำถามบังคับ 3 ข้อ + TC04 + TC06 ผ่าน answer() (เหมือนที่ UI เรียก)"""
import config
from conftest import ask, free_closed_port


def test_request1_check_schedule():
    text = ask("65010001", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")
    assert "AI201" in text and "IT310" in text and "CS201" not in text   # CS201 เรียนวันจันทร์
    assert "09:00–12:00" in text and "13:00–15:00" in text


def test_request2_find_rooms():
    text = ask("65010001", "ห้องไหนว่างช่วง 13:00–15:00?")
    assert "มีห้องว่าง 7 ห้อง" in text and "ENG-201" in text and "ENG-204" not in text


def test_tc04_invalid_student_message():
    text = ask("65099999", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")
    assert "ไม่พบ" in text and "65099999" in text
    assert "ไม่พบ" in ask("65099999", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")


def test_invalid_student_id_format():
    assert "8 หลัก" in ask("abc", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")


def test_tc06_service_unavailable_does_not_crash(monkeypatch):
    monkeypatch.setattr(config, "SCHEDULE_API_URL", f"http://127.0.0.1:{free_closed_port()}")
    monkeypatch.setattr(config, "ROOM_API_URL", f"http://127.0.0.1:{free_closed_port()}")
    for q in ["วันนี้ฉันมีเรียนวิชาอะไรบ้าง?", "ห้องไหนว่างช่วง 13:00–15:00?",
              "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?"]:
        assert "เชื่อมต่อ" in ask("65010001", q)


def test_empty_question():
    assert "กรุณา" in ask("65010001", "   ")
