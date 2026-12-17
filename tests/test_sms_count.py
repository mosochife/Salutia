from app.messaging import analyze_sms


def test_gsm7_accents_are_one_part():
    assert analyze_sms("é£" * 80)["parts"] == 1


def test_dotted_letters_are_unicode():
    assert analyze_sms("\u1ecd" * 71)["parts"] == 2


def test_euro_counts_twice():
    assert analyze_sms("€" * 81)["parts"] == 2
