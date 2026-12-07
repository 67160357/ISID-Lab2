# Lab 02 — My First Intelligent System Integration
วิชา 89034367 Intelligent System Integration and Design
นาย พีรพัฒน์ บุญแสน รหัสนิสิต 67160357

## สิ่งที่ทำ
| Task | ไฟล์ | สรุป |
|---|---|---|
| A | `api_clients.py` | `get_schedule()` / `get_available_rooms()` ใช้ `requests.get(url, params, timeout)` ตรวจ status แล้ว `resp.json()` ใช้ `connection_error()` / `error_from_response()` ที่ให้มา ไม่ hardcode ข้อมูล (ใช้ helper `_get_json` ร่วมกัน) |
| B | `integration_controller.py` | `find_last_class_end` = `max()` ของเวลา end · `compute_search_interval` = start + 120 นาที ไม่เกิน 20:00 และคืน `None` ถ้าเหลือ < 30 นาที · `handle_integrated` ตาราง → เวลาเลิก → ช่วงค้นหา → ห้องว่าง → จัดรูปแบบ (ไม่มีคาบ = ไม่เรียก Room Service) |
| C | `intent_router.py` | rule-based: ตรวจ `integrated` ก่อน (คำว่า หลังเรียน/เรียนเสร็จ/เลิกเรียน + ห้อง/ว่าง) → `room` (ห้อง+ว่าง) → `schedule` (เรียน/วิชา/ตาราง/คาบ) → `unknown` |
| D | `screenshots/` | ภาพหน้าจอ UI 6 ภาพ + pytest |
| E | `Lab02_Architecture_Diagram.png` | แผนภาพตรงกับโค้ดจริง พร้อมลำดับการเรียกของคำถามข้อ 3 |

## ผลการทดสอบ
`python -m pytest -v` → **51 passed** (ภาพ: `screenshots/pytest_result.png`)

| TC | ผลที่ได้ |
|---|---|
| TC01 ตารางเรียน (65010001) | AI201 09:00–12:00, IT310 13:00–15:00 |
| TC02 ห้องว่าง 13:00–15:00 | 7 ห้อง |
| TC03 รวมระบบ | เรียนเสร็จ 15:00 → ค้นหา 15:00–17:00 → ว่าง 6 ห้อง (ENG-201, ENG-204, LIB-A1, LIB-B1, SC-102, SC-301) |
| TC04 รหัส 65099999 | "ไม่พบรหัสนักศึกษา 65099999 ..." |
| TC05 ไม่มีห้องว่าง | 65010003 (เรียนเสร็จ 17:00) → "ไม่มีห้องว่างตลอดช่วงเวลานี้" |
| TC06 service ล่ม | ปิด Room Service → "เกิดข้อผิดพลาด: เชื่อมต่อ Room Service ไม่ได้ ..." ไม่ crash |
| TC07 เวลาผิด | 15:00-13:00 / 25:00-26:00 / 07:00-09:00 → แสดง error จาก API |
| TC08 คำถามกำกวม | → `unknown` + ข้อความแนะนำวิธีถาม |
| TC09 ไม่มีคาบเรียน | 65010004 / 65010005 → "ไม่มีคาบเรียน" ไม่เรียก Room Service |
| TC10 ขอบเขตเวลา | จองจบ 13:00 ไม่ชนกับช่วงที่เริ่ม 13:00 (half-open `[start, end)`) |

## คำอธิบายแผนภาพ (คำถามข้อ 3)
1. UI (`main.py`) ส่งคำถาม + student_id ไป `answer()` ใน `integration_controller.py`
2. `route()` ใน `intent_router.py` แยก intent = `integrated`
3. Controller เรียก `get_schedule()` → Schedule API `:8001` แล้วหาเวลาเลิกสุดท้าย (15:00)
4. คำนวณช่วงค้นหา 15:00–17:00 แล้วเรียก `get_available_rooms()` → Room API `:8002`
5. จัดรูปแบบผลลัพธ์ส่งกลับ UI — ผลของระบบ A เป็นอินพุตของระบบ B

## หมายเหตุ
- ไม่ได้ใช้ Gemini (ส่วนเสริม) — ใช้ rule-based router ทั้งหมด
- ไม่มี API key ในโค้ด และลบ `.venv` / `.env` ก่อนส่งแล้ว
