"""Task C: intent_router.py  (TC08 และ intent ของ 3 คำถามบังคับ)"""
import pytest

import integration_controller as ic
from conftest import ask, call
from intent_router import route_intent


@pytest.mark.parametrize("text,expected", [
    ("วันนี้ฉันมีเรียนวิชาอะไรบ้าง?", "schedule"),
    ("ขอดูตารางเรียนหน่อย", "schedule"),
    ("ห้องไหนว่างช่วง 13:00–15:00?", "room"),
    ("มีห้องว่างตอน 10:00-12:00 ไหม", "room"),
    ("หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?", "integrated"),
    ("เลิกเรียนแล้วมีห้องว่างไหม", "integrated"),
])
def test_route_intent_mandatory_questions(text, expected):
    assert call(route_intent, text) == expected


@pytest.mark.parametrize("text", ["", "   ", "สวัสดี", "ช่วยหน่อย", "วันนี้อากาศเป็นอย่างไร", "ห้อง"])
def test_tc08_ambiguous_intent_is_unknown(text):
    assert call(route_intent, text) == "unknown"


def test_tc08_ambiguous_question_gets_helpful_message():
    text = ask("65010001", "วันนี้อากาศเป็นอย่างไร")
    assert "ลองถามแบบนี้" in text


def test_tc07_invalid_or_reversed_time_range_is_rejected_nicely():
    for q in ["ห้องไหนว่างช่วง 15:00-13:00?", "ห้องไหนว่างช่วง 25:00-26:00?", "ห้องว่าง 07:00-09:00"]:
        text = ask("65010001", q)
        assert "เกิดข้อผิดพลาด" in text and "เวลา" in text


def test_room_question_without_time_range_asks_for_it():
    assert "กรุณาระบุช่วงเวลา" in ask("65010001", "ห้องไหนว่างบ้าง")
