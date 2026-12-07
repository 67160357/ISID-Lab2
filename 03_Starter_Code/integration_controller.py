"""Integration Controller — ประสานงานระหว่าง Router กับ REST API Clients แล้วสร้างคำตอบภาษาไทย

Task B: เติมโค้ดใน find_last_class_end(), compute_search_interval(), handle_integrated()
"""
import config
from api_clients import ApiError, get_available_rooms, get_schedule
from intent_router import extract_time_range, route

THAI_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
CLARIFY_MESSAGE = ("ขอโทษครับ ยังไม่เข้าใจคำถาม ลองถามแบบนี้ได้:\n"
                   "- วันนี้ฉันมีเรียนวิชาอะไรบ้าง?\n"
                   "- ห้องไหนว่างช่วง 13:00–15:00?\n"
                   "- หลังจากเรียนเสร็จ มีห้องไหนว่างให้ทำงานกลุ่มบ้าง?")


# ---------- ฟังก์ชันช่วยเหลือ (ให้มาแล้ว) ----------
def to_minutes(hhmm):
    """"13:30" -> 810"""
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def to_hhmm(minutes):
    """810 -> "13:30" """
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def format_schedule(data):
    """(ให้มาแล้ว) แปลงผลจาก Schedule API เป็นข้อความ"""
    name = data["student"]["name"]
    if data["count"] == 0:
        return f"วันนี้ {name} ไม่มีคาบเรียน"
    lines = [f"ตารางเรียนของ {name} (วัน{_thai_day(data)}):"]
    for c in sorted(data["classes"], key=lambda c: c["start"]):
        lines.append(f"- {c['start']}–{c['end']}  {c['course_code']} {c['course_name']} (ห้อง {c['room']})")
    return "\n".join(lines)


def format_rooms(data):
    """(ให้มาแล้ว) แปลงผลจาก Room API เป็นข้อความ"""
    head = f"ช่วงเวลา {data['start']}–{data['end']} ({data['date']})"
    if data["count"] == 0:
        return head + "\nไม่มีห้องว่างตลอดช่วงเวลานี้ ลองเลื่อนเวลาหรือเลือกช่วงที่สั้นลง"
    lines = [head, f"มีห้องว่าง {data['count']} ห้อง:"]
    for r in data["rooms"]:
        lines.append(f"- {r['room_id']} ({r['building']}, จุ {r['capacity']} คน)")
    return "\n".join(lines)


def _thai_day(data):
    if data.get("day"):
        order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        return THAI_DAYS[order.index(data["day"])]
    return "ทั้งสัปดาห์"


# ---------- handler ที่ให้มาแล้ว (ใช้ได้เมื่อทำ Task A เสร็จ) ----------
def handle_schedule(student_id):
    data = get_schedule(student_id, config.REFERENCE_DATE)
    return format_schedule(data)


def handle_rooms(question):
    time_range = extract_time_range(question)
    if time_range is None:
        return "กรุณาระบุช่วงเวลาที่ต้องการ เช่น ห้องไหนว่างช่วง 13:00–15:00?"
    start, end = time_range
    return format_rooms(get_available_rooms(config.REFERENCE_DATE, start, end))


# ---------- Task B: ส่วนที่นักศึกษาต้องทำ ----------
def find_last_class_end(classes):
    """รับ list ของคาบเรียน (dict ที่มี key "end" เช่น "15:00") คืนเวลาเลิกเรียนที่ 'ช้าที่สุด'
    ถ้า list ว่างคืน None   (เวลา HH:MM ที่เติมศูนย์ครบ เทียบเป็นข้อความด้วย max() ได้เลย)"""
    if not classes:
        return None
    return max(c["end"] for c in classes)


def compute_search_interval(last_end):
    """รับเวลาเลิกเรียน เช่น "15:00" คืน (start, end) สำหรับค้นหาห้อง หรือ None ถ้าค้นหาไม่ได้

    กติกา:  start = last_end
            end   = min(start + config.SEARCH_WINDOW_MINUTES, config.CLOSE_TIME)   # ห้ามเลยเวลาปิด
            ถ้า end - start < config.MIN_WINDOW_MINUTES -> คืน None
    ตัวอย่าง: "15:00" -> ("15:00", "17:00");  "19:00" -> ("19:00", "20:00");  "19:45" -> None
    ใช้ to_minutes() / to_hhmm() ที่ให้มา
    """
    start = to_minutes(last_end)
    end = min(start + config.SEARCH_WINDOW_MINUTES, to_minutes(config.CLOSE_TIME))
    if end - start < config.MIN_WINDOW_MINUTES:
        return None
    return to_hhmm(start), to_hhmm(end)


def handle_integrated(student_id):
    """คำถามแบบรวมระบบ: ตารางเรียน -> เวลาเลิกเรียนสุดท้าย -> ช่วงค้นหา -> ห้องว่าง -> ข้อความตอบ

    ขั้นตอน:
      1. data = get_schedule(student_id, config.REFERENCE_DATE)
      2. ถ้า data["count"] == 0 -> คืนข้อความว่าวันนี้ไม่มีคาบเรียน (ใช้ format_schedule(data))
      3. last_end = find_last_class_end(data["classes"])
      4. interval = compute_search_interval(last_end); ถ้า None -> คืนข้อความอธิบายว่าเหลือเวลาน้อยเกินไป
      5. rooms = get_available_rooms(config.REFERENCE_DATE, start, end)
      6. คืนข้อความรวม: เรียนเสร็จกี่โมง + ผลจาก format_rooms(rooms)
    """
    # 1) เรียก System A: ตารางเรียน
    data = get_schedule(student_id, config.REFERENCE_DATE)
    # 2) ไม่มีคาบเรียน -> ไม่ต้องเรียก Room Service
    if data["count"] == 0:
        return format_schedule(data)
    # 3) เวลาเลิกเรียนสุดท้าย (ผลของระบบแรก = อินพุตของระบบที่สอง)
    last_end = find_last_class_end(data["classes"])
    # 4) ช่วงค้นหาห้อง
    interval = compute_search_interval(last_end)
    if interval is None:
        return (f"วันนี้คุณเรียนเสร็จเวลา {last_end} ซึ่งใกล้เวลาปิดทำการ ({config.CLOSE_TIME}) "
                f"เหลือเวลาไม่ถึง {config.MIN_WINDOW_MINUTES} นาที จึงไม่สามารถค้นหาห้องว่างได้")
    start, end = interval
    # 5) เรียก System B: ห้องว่าง
    rooms = get_available_rooms(config.REFERENCE_DATE, start, end)
    # 6) จัดรูปแบบคำตอบรวม
    return (f"วันนี้คุณเรียนเสร็จเวลา {last_end}\n"
            f"ค้นหาห้องว่างหลังเลิกเรียน:\n{format_rooms(rooms)}")


# ---------- จุดเข้าหลัก (ให้มาแล้ว) ----------
def answer(student_id, question, mode=None):
    """รับค่าจาก UI -> router -> handler -> ข้อความตอบ  (จับ error ทั้งหมดไม่ให้แอปล้ม)"""
    student_id = (student_id or "").strip()
    question = (question or "").strip()
    if not question:
        return "กรุณาพิมพ์คำถาม"
    try:
        intent = route(question, mode)
        if intent == "schedule":
            return handle_schedule(student_id)
        if intent == "room":
            return handle_rooms(question)
        if intent == "integrated":
            return handle_integrated(student_id)
        return CLARIFY_MESSAGE
    except NotImplementedError as e:
        return f"[Not implemented yet] ยังไม่ได้ทำส่วนนี้: {e}"
    except ApiError as e:
        return f"เกิดข้อผิดพลาด: {e}"
