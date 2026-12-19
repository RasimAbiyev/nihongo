import os

from nihongo import conjugate, content, kana

C = conjugate.conjugate


def test_te_form_lesson_answers():
    # Lesson 9 practice answers
    assert [C(v, g, "te") for v, g in [("のむ", "u"), ("かく", "u"), ("あう", "u"), ("およぐ", "u"),
            ("たべる", "ru"), ("はなす", "u"), ("いく", "u"), ("くる", "irregular")]] == [
        "のんで", "かいて", "あって", "およいで", "たべて", "はなして", "いって", "きて"]


def test_nai_form_lesson_answers():
    # Lesson 11 practice answers
    assert [C(v, g, "nai") for v, g in [("のむ", "u"), ("いく", "u"), ("あう", "u"),
            ("みる", "ru"), ("はなす", "u"), ("くる", "irregular")]] == [
        "のまない", "いかない", "あわない", "みない", "はなさない", "こない"]


def test_ta_form_lesson_answers():
    # Lesson 13 practice answers
    assert [C(v, g, "ta") for v, g in [("のむ", "u"), ("かく", "u"), ("いく", "u"),
            ("たべる", "ru"), ("はなす", "u"), ("くる", "irregular")]] == [
        "のんだ", "かいた", "いった", "たべた", "はなした", "きた"]


def test_masu_and_special_cases():
    assert C("まつ", "u", "masu") == "まちます"
    assert C("あそぶ", "u", "masu") == "あそびます"
    assert C("する", "irregular", "masu") == "します"
    assert C("ある", "u", "nai") == "ない"
    assert C("かえる", "u", "te") == "かえって"
    assert C("べんきょうする", "irregular", "ta") == "べんきょうした"
    assert C("いう", "u", "nai") == "いわない"
    assert C("すう", "u", "nai") == "すわない"


def test_verb_data_is_consistent():
    verbs = content.verbs()
    assert len({v["verb"] for v in verbs}) == len(verbs)
    for v in verbs:
        assert v["group"] in ("ru", "u", "irregular"), v
        for f in conjugate.FORMS:
            assert kana.romanize(C(v["verb"], v["group"], f)), (v, f)
        ends_ru = v["verb"].endswith("る") and len(v["verb"]) > 1
        lookalike = ends_ru and v["verb"][-2] in conjugate.RU_ENDINGS
        if v["group"] == "ru":
            assert lookalike, f"{v['verb']} is marked ru but does not look like a ru-verb"
        elif v["group"] == "u" and lookalike:
            assert v.get("exception"), f"{v['verb']} looks like a ru-verb, mark exception: true"
