"""System A: Student Schedule Service (FastAPI mock) — พอร์ตมาตรฐาน 8001

รัน:  python schedule_service.py      (หรือ uvicorn schedule_service:app --port 8001)
Docs: http://127.0.0.1:8001/docs
"""
import json
import os
import re
from datetime import date as date_cls
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query

DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).parent / "data"))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
STUDENT_ID_RE = re.compile(r"^\d{8}$")

app = FastAPI(title="Schedule Service (System A)", version="1.0.0",
              description="Mock REST API ตารางเรียนของนักศึกษา (ข้อมูลสมมติ)")


def error(status: int, code: str, message: str) -> HTTPException:
    """สร้าง error response รูปแบบเดียวกันทุกกรณี: {"detail": {"code":..., "message":...}}"""
    return HTTPException(status_code=status, detail={"code": code, "message": message})


def load_json(name: str) -> dict:
    path = DATA_DIR / name
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise error(500, "DATA_MISSING", f"ไม่พบไฟล์ข้อมูล {name} บนเซิร์ฟเวอร์")
    except json.JSONDecodeError:
        raise error(500, "DATA_CORRUPT", f"ไฟล์ข้อมูล {name} เสียหาย")


@app.get("/health")
def health():
    return {"status": "ok", "service": "schedule"}


@app.get("/api/schedule")
def get_schedule(student_id: Optional[str] = Query(None, description="รหัสนักศึกษา 8 หลัก"),
                 date: Optional[str] = Query(None, description="YYYY-MM-DD (ไม่ใส่ = ทุกวัน)")):
    if not student_id:
        raise error(400, "MISSING_PARAM", "กรุณาระบุ student_id")
    if not STUDENT_ID_RE.match(student_id):
        raise error(400, "INVALID_STUDENT_ID", "student_id ต้องเป็นตัวเลข 8 หลัก เช่น 65010001")

    day_filter = None
    if date is not None:
        try:
            day_filter = DAYS[date_cls.fromisoformat(date).weekday()]
        except ValueError:
            raise error(400, "INVALID_DATE", "date ต้องอยู่ในรูปแบบ YYYY-MM-DD เช่น 2026-12-02")

    students = load_json("students.json").get("students", [])
    student = next((s for s in students if s["student_id"] == student_id), None)
    if student is None:
        raise error(404, "STUDENT_NOT_FOUND", f"ไม่พบรหัสนักศึกษา {student_id} กรุณาตรวจสอบรหัสอีกครั้ง")

    catalog = {c["course_code"]: c for c in load_json("schedules.json").get("courses", [])}
    classes, warnings = [], []
    for code in student.get("courses", []):
        course = catalog.get(code)
        if course is None:  # Missing data: วิชาที่ลงทะเบียนแต่ไม่มีตารางสอน
            warnings.append(f"ไม่พบตารางสอนของวิชา {code}")
            continue
        if day_filter and course["day"] != day_filter:
            continue
        classes.append(dict(course))
    classes.sort(key=lambda c: (DAYS.index(c["day"]), c["start"]))

    result = {
        "student": {"student_id": student["student_id"], "name": student["name"], "faculty": student["faculty"]},
        "date": date,
        "day": day_filter,
        "count": len(classes),
        "classes": classes,
    }
    if warnings:
        result["warnings"] = warnings
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
