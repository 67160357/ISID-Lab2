"""Task B: integration_controller.py  (TC03, TC05, TC09 และฟังก์ชันย่อย)"""
import integration_controller as ic
from conftest import ask, call


def test_find_last_class_end():
    classes = [{"end": "12:00"}, {"end": "15:00"}, {"end": "09:30"}]
    assert call(ic.find_last_class_end, classes) == "15:00"
    assert call(ic.find_last_class_end, []) is None


def test_compute_search_interval_normal():
    assert call(ic.compute_search_interval, "15:00") == ("15:00", "17:00")
    assert call(ic.compute_search_interval, "12:30") == ("12:30", "14:30")


def test_compute_search_interval_clipped_to_closing_time():
    assert call(ic.compute_search_interval, "19:00") == ("19:00", "20:00")
    assert call(ic.compute_search_interval, "19:30") == ("19:30", "20:00")


def test_compute_search_interval_too_short_or_after_closing():
    assert call(ic.compute_search_interval, "19:45") is None
    assert call(ic.compute_search_interval, "20:00") is None


def test_tc03_integrated_query():
    text = ask("65010001", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")
    assert "15:00" in text and "17:00" in text          # เรียนเสร็จ 15:00 -> ค้นหา 15:00-17:00
    for room in ["ENG-201", "ENG-204", "LIB-A1", "LIB-B1", "SC-102", "SC-301"]:
        assert room in text
    for busy in ["SC-101", "LIB-A2", "ENG-301", "IT-LAB1"]:
        assert busy not in text


def test_tc03_integrated_other_student():
    text = ask("65010002", "หลังเรียนเสร็จมีห้องว่างไหม")  # เรียนเสร็จ 12:30 -> 12:30-14:30
    assert "12:30" in text and "14:30" in text and "LIB-A2" in text and "ENG-201" not in text


def test_tc05_no_available_rooms():
    text = ask("65010003", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")  # เรียนเสร็จ 17:00 -> ทุกห้องไม่ว่าง
    assert "ไม่มีห้องว่าง" in text
    text2 = ask("65010001", "ห้องไหนว่างช่วง 17:00-19:00?")
    assert "ไม่มีห้องว่าง" in text2


def test_integrated_too_late_in_day():
    text = ask("65010006", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")  # เรียนเสร็จ 19:45
    assert "19:45" in text and "ไม่" in text


def test_tc09_no_classes():
    assert "ไม่มีคาบเรียน" in ask("65010004", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")
    assert "ไม่มีคาบเรียน" in ask("65010005", "วันนี้ฉันมีเรียนวิชาอะไรบ้าง?")
    assert "ไม่มีคาบเรียน" in ask("65010004", "หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")
