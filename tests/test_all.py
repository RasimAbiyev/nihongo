import os

import pytest

from nihongo import content, kana, srs


def test_deck_sizes():
    assert len(kana.deck("hiragana", "basic")) == 46
    assert len(kana.deck("hiragana", "dakuten")) == 25
    assert len(kana.deck("hiragana", "combo")) == 33


def test_katakana_conversion():
    assert kana.deck("katakana", "basic")[0][0] == "ア"
    assert kana.to_katakana("きゃ") == "キャ"


def test_alt_spellings():
    d = dict(kana.deck("hiragana", "basic"))
    assert {"shi", "si"} <= d["し"]


def test_romanize():
    assert kana.romanize("にほんじん") == "nihonjin"
    assert kana.romanize("きって") == "kitte"
    assert kana.romanize("おちゃ") == "ocha"
    assert kana.romanize("おおきい") == "ookii"
    assert kana.romanize("日本") is None


def test_content_loads():
    ks = content.curated_kanji()
    assert len(ks) == 20
    assert len({k["char"] for k in ks}) == 20
    assert all(kana.romanize(k["reading"]) for k in ks)
    assert len(content.lesson_ids()) >= 4


def test_srs(tmp_path):
    os.environ["NIHONGO_HOME"] = str(tmp_path)
    st = {}
    srs.grade(st, "k:a", True)
    assert st["k:a"]["box"] == 1
    srs.grade(st, "k:a", False)
    assert st["k:a"]["box"] == 0
    srs.save(st)
    assert srs.load() == st


SAMPLE = """<?xml version="1.0"?>
<kanjidic2>
<character><literal>日</literal><misc><grade>1</grade><stroke_count>4</stroke_count></misc>
<reading_meaning><rmgroup>
<reading r_type="ja_on">ニチ</reading><reading r_type="ja_kun">ひ</reading>
<reading r_type="ja_kun">-び</reading><reading r_type="ja_kun">か</reading>
<meaning>day</meaning><meaning>sun</meaning><meaning m_lang="fr">jour</meaning>
</rmgroup></reading_meaning></character>
<character><literal>大</literal><misc><grade>1</grade><stroke_count>3</stroke_count></misc>
<reading_meaning><rmgroup><reading r_type="ja_on">ダイ</reading>
<reading r_type="ja_kun">おお.きい</reading><meaning>large</meaning></rmgroup></reading_meaning></character>
<character><literal>亜</literal><misc><grade>8</grade><stroke_count>7</stroke_count></misc>
<reading_meaning><rmgroup><meaning>Asia</meaning></rmgroup></reading_meaning></character>
</kanjidic2>""".encode("utf-8")


def test_kanjidic_parse():
    from nihongo import kanjidic
    rows = kanjidic.parse(SAMPLE, max_grade=2)
    assert [r["char"] for r in rows] == ["大", "日"]  # sorted by strokes, grade 8 excluded
    assert rows[0]["kunyomi"] == "おお(きい)"
    assert rows[1]["meaning"] == "day / sun"
    assert rows[1]["kunyomi"] == "ひ, び, か"


def test_kanjidic_cleanup():
    from nihongo import kanjidic
    assert kanjidic._merge_kun(["い.る", "い.る", "い.り", "い.れる", "はい.る"]) == [
        "い(る・り・れる)", "はい(る)"]
    assert kanjidic._JUNK.search("one radical (no.1)")
    assert kanjidic._JUNK.search("11PM-1AM")
    assert not kanjidic._JUNK.search("nine")


def test_kanjidic_keeps_bare_readings():
    from nihongo import kanjidic
    assert kanjidic._merge_kun(["ひと", "ひと.つ"]) == ["ひと", "ひと(つ)"]
    assert kanjidic._merge_kun(["しろ", "しら", "しろ.い"]) == ["しろ", "しろ(い)", "しら"]
    assert kanjidic._JUNK.search("first sign of Chinese zodiac")


JMSAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE JMdict [
<!ENTITY uk "word usually written using kana alone">
<!ENTITY n "noun (common) (futsuumeishi)">
]>
<JMdict>
<entry><ent_seq>1</ent_seq>
<k_ele><keb>学校</keb><ke_pri>ichi1</ke_pri><ke_pri>nf05</ke_pri></k_ele>
<r_ele><reb>がっこう</reb><re_pri>nf05</re_pri></r_ele>
<sense><pos>&n;</pos><gloss>school</gloss></sense></entry>
<entry><ent_seq>2</ent_seq>
<k_ele><keb>宜しく</keb><ke_pri>nf03</ke_pri></k_ele>
<r_ele><reb>よろしく</reb><re_pri>nf03</re_pri></r_ele>
<sense><misc>&uk;</misc><gloss>well</gloss><gloss>kindly</gloss></sense></entry>
<entry><ent_seq>3</ent_seq>
<k_ele><keb>珍味</keb><ke_pri>nf40</ke_pri></k_ele>
<r_ele><reb>ちんみ</reb></r_ele>
<sense><gloss>delicacy</gloss></sense></entry>
<entry><ent_seq>4</ent_seq>
<r_ele><reb>テレビ</reb><re_pri>nf02</re_pri></r_ele>
<sense><gloss>television</gloss></sense></entry>
</JMdict>""".encode("utf-8")


def test_jmdict_parse():
    import io
    from nihongo import jmdict
    rows = jmdict.parse(io.BytesIO(JMSAMPLE), bands=6)
    assert [r["word"] for r in rows] == ["テレビ", "よろしく", "学校"]
    assert rows[2]["reading"] == "がっこう" and rows[2]["meaning"] == "school"
    assert rows[1]["meaning"] == "well; kindly"
    flags = {r["word"]: r["ichi"] for r in rows}
    assert flags == {"テレビ": False, "よろしく": False, "学校": True}


def test_katakana_romanize():
    assert kana.romanize("ビール") == "biiru"
    assert kana.romanize("テレビ") == "terebi"


@pytest.mark.parametrize(("reading", "expected"), [
    ("ファ", "fa"),
    ("フィ", "fi"),
    ("フェ", "fe"),
    ("フォ", "fo"),
    ("ティ", "ti"),
    ("ヴ", "vu"),
    ("ヴァ", "va"),
    ("ヴィ", "vi"),
    ("ヴェ", "ve"),
    ("ヴォ", "vo"),
    ("シェ", "she"),
    ("ジェ", "je"),
    ("チェ", "che"),
    ("ディ", "di"),
    ("パーティー", "paatii"),
    ("ファイル", "fairu"),
    ("バッファ", "baffa"),
])
def test_extended_katakana_romanize(reading, expected):
    assert kana.romanize(reading) == expected


def test_extended_katakana_deck():
    cards = dict(kana.deck("katakana", "combo"))
    all_cards = dict(kana.deck("katakana"))
    for symbol, answer in [("ファ", "fa"), ("ティ", "ti"), ("ヴ", "vu"),
                           ("シェ", "she"), ("ジェ", "je")]:
        assert cards[symbol] == {answer}
        assert all_cards[symbol] == {answer}
    assert len(kana.deck("hiragana")) == 104


def test_lessons_have_titles():
    ids = content.lesson_ids()
    assert len(ids) == len(set(ids))
    for i in ids:
        assert content.lesson_text(i).startswith("# "), i


def test_known_script():
    known = {"日", "本"}
    assert content._known_script("日本", known)
    assert content._known_script("テレビ", known)
    assert content._known_script("たべる", known)
    assert not content._known_script("委員", known)


def test_vocab_known_words_first():
    known = {k["char"] for k in content.kanji()}
    v = content.vocab()
    flags = [content._known_script(w["word"], known) for w in v]
    assert flags == sorted(flags, reverse=True)
    assert len({w["word"] for w in v}) == len(v)
