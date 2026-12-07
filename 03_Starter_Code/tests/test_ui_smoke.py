def test_ui_builds():
    from main import build_ui
    assert build_ui() is not None
