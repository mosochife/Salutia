from app.compose import _gsm7_preview


def test_preview_keeps_gsm7_characters():
    text = "Café fee: £5\nThank you"
    assert _gsm7_preview(text) == text


def test_preview_removes_only_non_gsm7():
    assert _gsm7_preview("\u1ecdk\u1ecb ok") == "k ok"


def test_preview_does_not_truncate():
    assert len(_gsm7_preview("a" * 200)) == 200
