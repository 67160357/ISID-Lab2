"""ทดสอบส่วนเสริม Gemini แบบ offline (ไม่ยิง API จริง ไม่ต้องมีคีย์) — ไม่นับคะแนน"""
import sys
import types

from optional_gemini import gemini_router as g


def test_parse_intent_validation():
    assert g.parse_intent('{"intent": "room"}') == "room"
    assert g.parse_intent('{"intent": "delete_everything"}') is None   # นอกรายการที่อนุญาต
    assert g.parse_intent("not json") is None
    assert g.parse_intent('["room"]') is None
    assert g.parse_intent(None) is None


def test_no_api_key_returns_none(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert g.classify_with_gemini("วันนี้เรียนอะไร") is None


def _fake_genai(monkeypatch, behaviour):
    class FakeModels:
        def generate_content(self, **kw):
            return behaviour(kw)

    class FakeClient:
        def __init__(self, api_key=None):
            self.models = FakeModels()

    genai = types.ModuleType("google.genai")
    genai.Client = FakeClient
    genai.types = types.SimpleNamespace(GenerateContentConfig=lambda **kw: kw)
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", genai.types)
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-key-for-test")


def test_valid_structured_response(monkeypatch):
    _fake_genai(monkeypatch, lambda kw: types.SimpleNamespace(text='{"intent": "integrated"}'))
    assert g.classify_with_gemini("หลังเรียนมีห้องว่างไหม") == "integrated"


def test_sdk_error_falls_back_and_does_not_leak_key(monkeypatch, capsys):
    def boom(kw):
        raise RuntimeError("secret dummy-key-for-test leaked?")
    _fake_genai(monkeypatch, boom)
    assert g.classify_with_gemini("x") is None
    out = capsys.readouterr().out
    assert "dummy-key-for-test" not in out and "RuntimeError" in out


def test_router_falls_back_to_rule_based_when_gemini_unavailable(monkeypatch):
    import intent_router
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    # ใช้ route_intent จำลอง เพื่อให้ทดสอบ fallback ได้แม้ยังไม่ได้ทำ Task C
    monkeypatch.setattr(intent_router, "route_intent", lambda t: "schedule")
    assert intent_router.route("วันนี้เรียนอะไร", mode="gemini") == "schedule"
