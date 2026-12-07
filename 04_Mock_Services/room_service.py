"""System B: Room Availability Service (FastAPI mock) — พอร์ตมาตรฐาน 8002

รัน:  python room_service.py      (หรือ uvicorn room_service:app --port 8002)
Docs: http://127.0.0.1:8002/docs

ช่วงเวลาเป็น half-open interval [start, end): การจองที่จบ 13:00 ไม่ชนกับการจองที่เริ่ม 13:00
"""
import json
import os
import re
from datetime import date as date_cls
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent / "data"))
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")

app = FastAPI(title="Room Availability Service (System B)", version="1.0.0",
              description="Mock REST API ห้องว่างในมหาวิทยาลัย (ข้อมูลสมมติ)")


def error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code, "message": message})


def load_json(name: str) -> dict:
    try:
        with open(DATA_DIR / name, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise error(500, "DATA_MISSING", f"ไม่พบไฟล์ข้อมูล {name} บนเซิร์ฟเวอร์")
    except json.JSONDecodeError:
        raise error(500, "DATA_CORRUPT", f"ไฟล์ข้อมูล {name} เสียหาย")


def to_minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def overlaps(start_a: int, end_a: int, start_b: int, end_b: int) -> bool:
    """half-open [a) กับ [b) ชนกันก็ต่อเมื่อ start_a < end_b และ start_b < end_a"""
    return start_a < end_b and start_b < end_a


@app.get("/health")
def health():
    return {"status": "ok", "service": "rooms"}


@app.get("/api/rooms/available")
def available_rooms(date: Optional[str] = Query(None, description="YYYY-MM-DD"),
                    start: Optional[str] = Query(None, description="HH:MM"),
                    end: Optional[str] = Query(None, description="HH:MM")):
    if not date or not start or not end:
        raise error(400, "MISSING_PARAM", "กรุณาระบุ date, start และ end ให้ครบ")
    try:
        date_cls.fromisoformat(date)
    except ValueError:
        raise error(400, "INVALID_DATE", "date ต้องอยู่ในรูปแบบ YYYY-MM-DD เช่น 2026-12-02")
    if not TIME_RE.match(start) or not TIME_RE.match(end):
        raise error(400, "INVALID_TIME", "เวลาต้องอยู่ในรูปแบบ HH:MM (00:00-23:59) เช่น 13:00")
    s, e = to_minutes(start), to_minutes(end)
    if s >= e:
        raise error(400, "INVALID_RANGE", "เวลาเริ่มต้นต้องน้อยกว่าเวลาสิ้นสุด")

    data = load_json("rooms.json")
    hours = data["operating_hours"]
    if s < to_minutes(hours["open"]) or e > to_minutes(hours["close"]):
        raise error(400, "OUTSIDE_HOURS", f"ขอได้เฉพาะช่วงเวลาทำการ {hours['open']}-{hours['close']}")

    busy = set()
    for b in data["bookings"]:
        if b["date"] == date and overlaps(s, e, to_minutes(b["start"]), to_minutes(b["end"])):
            busy.add(b["room_id"])
    rooms = [{"room_id": r["room_id"], "building": r["building"], "capacity": r["capacity"]}
             for r in sorted(data["rooms"], key=lambda r: r["room_id"]) if r["room_id"] not in busy]
    return {"date": date, "start": start, "end": end, "count": len(rooms), "rooms": rooms}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)
