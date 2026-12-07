"""ค่าตั้งต้นของแอป (แก้ผ่าน environment variable หรือไฟล์ .env ได้ ไม่ต้องแก้โค้ด)"""
import os

try:  # โหลดไฟล์ .env ถ้ามี (ไม่บังคับ)
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# --- ที่อยู่ของ REST API ทั้งสองระบบ (พอร์ตมาตรฐานของแล็บ) ---
SCHEDULE_API_URL = os.getenv("SCHEDULE_API_URL", "http://127.0.0.1:8001")
ROOM_API_URL = os.getenv("ROOM_API_URL", "http://127.0.0.1:8002")
REQUEST_TIMEOUT = 5  # วินาที — ใส่ timeout เสมอ ไม่งั้นโปรแกรมอาจค้าง

# --- วันที่อ้างอิงของแล็บ (ใช้ค่าคงที่เพื่อให้ผลลัพธ์เหมือนกันทุกเครื่อง/ทุกวัน) ---
# 2026-12-02 เป็นวันพุธ  เขตเวลา Asia/Bangkok (UTC+7)
REFERENCE_DATE = os.getenv("REFERENCE_DATE", "2026-12-02")
TIMEZONE = "Asia/Bangkok"

# --- กติกาการค้นหาห้องหลังเลิกเรียน (Task B) ---
OPEN_TIME = "08:00"           # เวลาเปิดทำการ
CLOSE_TIME = "20:00"          # เวลาปิดทำการ
SEARCH_WINDOW_MINUTES = 120   # ค้นหาห้องว่างนานเท่าไรหลังเรียนเสร็จ (2 ชั่วโมง)
MIN_WINDOW_MINUTES = 30       # ถ้าเหลือเวลาน้อยกว่านี้ถือว่าค้นหาไม่ได้

# --- โหมด router: "rule" (บังคับ) หรือ "gemini" (เสริม) ---
ROUTER_MODE = os.getenv("ROUTER_MODE", "rule")
