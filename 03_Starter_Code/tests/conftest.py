"""ตั้งค่าการทดสอบ: เปิด Mock Services จริง (HTTP) บนพอร์ตเฉพาะของการทดสอบ (18001/18002)
เพื่อไม่ชนกับ service ที่นักศึกษาเปิดไว้ที่ 8001/8002"""
import socket
import sys
import threading
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
CODE_DIR = HERE.parent
sys.path.insert(0, str(CODE_DIR))


def _find_mock_dir():
    import os
    if os.environ.get("MOCK_SERVICES_DIR"):
        return Path(os.environ["MOCK_SERVICES_DIR"])
    for parent in [CODE_DIR, *CODE_DIR.parents]:
        cand = parent / "04_Mock_Services"
        if cand.is_dir():
            return cand
    raise RuntimeError("ไม่พบโฟลเดอร์ 04_Mock_Services — ต้องรัน pytest ในโครงสร้างโฟลเดอร์เดิมของแล็บ")


MOCK_DIR = _find_mock_dir()
sys.path.insert(0, str(MOCK_DIR))

import uvicorn  # noqa: E402

import config  # noqa: E402
import room_service  # noqa: E402
import schedule_service  # noqa: E402

TEST_SCHEDULE_PORT, TEST_ROOM_PORT = 18001, 18002


def _start(app, port):
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            return server
        time.sleep(0.05)
    raise RuntimeError(f"เปิดเซิร์ฟเวอร์ทดสอบที่พอร์ต {port} ไม่สำเร็จ")


@pytest.fixture(scope="session")
def live_services():
    s1 = _start(schedule_service.app, TEST_SCHEDULE_PORT)
    s2 = _start(room_service.app, TEST_ROOM_PORT)
    yield
    s1.should_exit = s2.should_exit = True


@pytest.fixture(autouse=True)
def point_to_test_services(monkeypatch, live_services):
    monkeypatch.setattr(config, "SCHEDULE_API_URL", f"http://127.0.0.1:{TEST_SCHEDULE_PORT}")
    monkeypatch.setattr(config, "ROOM_API_URL", f"http://127.0.0.1:{TEST_ROOM_PORT}")
    monkeypatch.setattr(config, "REFERENCE_DATE", "2026-12-02")
    monkeypatch.setattr(config, "ROUTER_MODE", "rule")


def free_closed_port():
    """พอร์ตที่ไม่มีใครฟังอยู่ — ใช้จำลอง service ล่ม"""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def call(fn, *args, **kwargs):
    """เรียกฟังก์ชันของนักศึกษา ถ้ายังไม่ได้ทำ (NotImplementedError) ให้ test fail พร้อมข้อความที่อ่านง่าย"""
    try:
        return fn(*args, **kwargs)
    except NotImplementedError as e:
        pytest.fail(f"ยังไม่ได้ทำ TODO: {e}", pytrace=False)


def ask(student_id, question):
    """เรียก answer() และตรวจว่าไม่ใช่ข้อความ 'Not implemented yet'"""
    from integration_controller import answer
    text = answer(student_id, question)
    if "[Not implemented yet]" in text:
        pytest.fail(f"ยังไม่ได้ทำ TODO: {text}", pytrace=False)
    return text


def pytest_make_parametrize_id(config, val, argname):
    """ให้ชื่อ test ที่ใช้ข้อความภาษาไทยอ่านง่าย (ไม่แสดงเป็น \\u0e..)"""
    if isinstance(val, str):
        return val if val.strip() else "(ว่าง)"
    return None
