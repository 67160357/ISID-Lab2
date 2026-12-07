"""Intent Router — แยกว่าผู้ใช้ต้องการอะไร: "schedule" | "room" | "integrated" | "unknown"

Task C: เติมโค้ดใน route_intent()
"""
import re

import config

INTENTS = ("schedule", "room", "integrated", "unknown")

_TIME_RANGE_RE = re.compile(r"(\d{1,2})[:.](\d{2})\s*(?:-|–|—|ถึง|to)\s*(\d{1,2})[:.](\d{2})")


def extract_time_range(text):
    """(ให้มาแล้ว) ดึงช่วงเวลาจากคำถาม เช่น "ห้องไหนว่างช่วง 13:00–15:00?" -> ("13:00", "15:00")
    ถ้าไม่พบช่วงเวลาคืน None  (ไม่ตรวจว่าเวลาถูกต้องหรือไม่ — ให้ Room Service เป็นคนตรวจ)"""
    m = _TIME_RANGE_RE.search(text)
    if not m:
        return None
    h1, m1, h2, m2 = m.groups()
    return f"{int(h1):02d}:{m1}", f"{int(h2):02d}:{m2}"


_AFTER_CLASS_WORDS = ("หลังเรียน", "หลังจากเรียน", "เรียนเสร็จ", "เรียนจบ", "เลิกเรียน", "เลิกคาบ", "หลังคาบ")
_SCHEDULE_WORDS = ("เรียน", "วิชา", "ตาราง", "คาบ")


def route_intent(text):
    """Rule-Based Router: รับคำถามภาษาไทย คืนค่า 1 ใน INTENTS

    กติกาที่แนะนำ (เรียงลำดับความสำคัญ):
      1. พูดถึง "หลังเรียน/เรียนเสร็จ/เลิกเรียน" และพูดถึง "ห้อง/ว่าง"  -> "integrated"
      2. พูดถึง "ห้อง" และ "ว่าง"                                       -> "room"
      3. พูดถึง "เรียน/วิชา/ตาราง"                                      -> "schedule"
      4. นอกนั้น (รวมข้อความว่าง)                                        -> "unknown"
    ใช้ text.strip() และ `in` ตรวจคำสำคัญ — ไม่ต้องใช้ library พิเศษ
    """
    text = (text or "").strip()
    if not text:
        return "unknown"

    after_class = any(k in text for k in _AFTER_CLASS_WORDS)
    mentions_room = "ห้อง" in text
    mentions_free = "ว่าง" in text

    # 1) หลังเรียน + (ห้อง/ว่าง) -> integrated  (ต้องตรวจก่อน เพราะมีคำว่า "เรียน" และ "ห้อง" ทั้งคู่)
    if after_class and (mentions_room or mentions_free):
        return "integrated"
    # 2) ห้อง + ว่าง -> room
    if mentions_room and mentions_free:
        return "room"
    # 3) เรียน/วิชา/ตาราง -> schedule
    if any(k in text for k in _SCHEDULE_WORDS):
        return "schedule"
    # 4) นอกนั้น -> unknown
    return "unknown"


def route(text, mode=None):
    """(ให้มาแล้ว) เลือกโหมด router: "rule" (บังคับ) หรือ "gemini" (ทางเลือก)
    ถ้า Gemini ใช้ไม่ได้ / ไม่มีคีย์ / ตอบผิดรูปแบบ จะ fallback ไปใช้ route_intent() เสมอ"""
    mode = mode or config.ROUTER_MODE
    if mode == "gemini":
        try:
            from optional_gemini.gemini_router import classify_with_gemini
            intent = classify_with_gemini(text)
            if intent in INTENTS:
                return intent
        except Exception:  # noqa: BLE001 — ห้ามให้ส่วนเสริมทำให้แอปล้ม
            pass
    return route_intent(text)
