# 03_Starter_Code — Personal Smart Campus Assistant (Starter)

โค้ดตั้งต้นของแล็บ: UI และโครงทั้งหมดพร้อมใช้งาน คุณเติมเฉพาะจุดที่มี `# TODO: STUDENT IMPLEMENTATION`

| ไฟล์ | สถานะ | หมายเหตุ |
|---|---|---|
| `main.py` | พร้อมใช้ | Gradio UI พอร์ต 7860 |
| `config.py` | พร้อมใช้ | URL, วันที่อ้างอิง 2026-12-02, เวลาทำการ |
| `api_clients.py` | **Task A** | `get_schedule()`, `get_available_rooms()` |
| `integration_controller.py` | **Task B** | `find_last_class_end()`, `compute_search_interval()`, `handle_integrated()` |
| `intent_router.py` | **Task C** | `route_intent()` |
| `optional_gemini/` | ส่วนเสริม | Gemini router (ไม่บังคับ) |
| `tests/` | ห้ามแก้ | pytest TC01–TC10 |

## รัน (ทำตามหัวข้อ 3 ของ Student Guide)

```bash
# ที่โฟลเดอร์หลักของแล็บ (ครั้งแรก)
python3 -m venv .venv && source .venv/bin/activate      # Windows: py -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r 03_Starter_Code/requirements.txt

# Terminal 1 / 2 (โฟลเดอร์ 04_Mock_Services)
python schedule_service.py      # พอร์ต 8001
python room_service.py          # พอร์ต 8002

# Terminal 3 (โฟลเดอร์ 03_Starter_Code)
python main.py                  # http://127.0.0.1:7860
python -m pytest -v             # ทดสอบ
```

ก่อนทำ TODO: UI ตอบ `[Not implemented yet]` และ pytest จะ FAILED พร้อมข้อความบอกว่าต้องทำ Task ใด

## ค่าตั้ง (ไม่บังคับ)
คัดลอก `.env.example` เป็น `.env` ได้ ห้าม commit `.env` และห้ามใส่ API key ลงในโค้ด

## เวอร์ชันที่ทดสอบ
Python 3.13 · fastapi 0.165 · uvicorn 0.54 · requests 2.34 · gradio 6.32 · pytest 9.1 · httpx 0.29 · google-genai 3.6.1 (เฉพาะส่วนเสริม)
