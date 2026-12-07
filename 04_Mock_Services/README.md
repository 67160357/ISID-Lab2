# 04_Mock_Services — System A และ System B (ไม่ต้องแก้ไฟล์ในโฟลเดอร์นี้)

| Service | ไฟล์ | พอร์ต | Endpoint | Docs |
|---|---|---|---|---|
| Schedule (A) | `schedule_service.py` | 8001 | `GET /api/schedule?student_id=...&date=YYYY-MM-DD` | http://127.0.0.1:8001/docs |
| Room Availability (B) | `room_service.py` | 8002 | `GET /api/rooms/available?date=...&start=HH:MM&end=HH:MM` | http://127.0.0.1:8002/docs |

รัน: `python schedule_service.py` และ `python room_service.py` (ต้อง activate venv และติดตั้ง `pip install -r requirements.txt` ก่อน) ตรวจสุขภาพ: `/health`

## กติกาข้อมูล
- ข้อมูลสมมติใน `data/` : นักศึกษา 6 คน, วิชา 8 วิชา, ห้อง 10 ห้อง, การจองห้อง 21 รายการ (วันที่ 2026-12-02 เป็นหลัก)
- เวลาเป็น `HH:MM` 24 ชั่วโมง เวลาทำการ 08:00–20:00 (Asia/Bangkok)
- ช่วงเวลาเป็น half-open `[start, end)` : จองจบ 13:00 ไม่ชนกับช่วงที่เริ่ม 13:00
- ห้อง "ว่าง" = ไม่มีการจองที่ซ้อนกับช่วงที่ขอแม้แต่นาทีเดียว
- Schedule: `date` ไม่บังคับ — ถ้าใส่จะกรองเฉพาะวันนั้นของสัปดาห์ (2026-12-02 = Wed)

## รูปแบบ error (ทุกกรณี): `{"detail": {"code": "...", "message": "ข้อความภาษาไทย"}}`

| สถานะ | code | เมื่อไร |
|---|---|---|
| 400 | MISSING_PARAM / INVALID_STUDENT_ID / INVALID_DATE / INVALID_TIME / INVALID_RANGE / OUTSIDE_HOURS | พารามิเตอร์ขาด/รูปแบบผิด/start ≥ end/นอกเวลาทำการ |
| 404 | STUDENT_NOT_FOUND | ไม่พบรหัสนักศึกษา |
| 500 | DATA_MISSING / DATA_CORRUPT | ไฟล์ข้อมูลหาย/เสียหาย |
