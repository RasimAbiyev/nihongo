import zlib
from pathlib import Path

import yaml

DATA = Path(__file__).parent / "data"


def curated_kanji():
    return yaml.safe_load((DATA / "kanji.yaml").read_text(encoding="utf-8"))


def kanji():
    """Curated kanji (with example words) plus generated KANJIDIC2 extras."""
    out = curated_kanji()
    extra_path = DATA / "kanji_extra.yaml"
    if extra_path.exists():
        seen = {k["char"] for k in out}
        extra = yaml.safe_load(extra_path.read_text(encoding="utf-8")) or []
        out += [k for k in extra if k["char"] not in seen]
    return out


def _is_kana(ch):
    return "\u3040" <= ch <= "\u30ff" or ch == "\u3005"  # kana, long mark, 々


def _known_script(word, known):
    """True if every character is kana or a kanji we teach."""
    return all(_is_kana(c) or c in known for c in word)


def vocab():
    """All words. Words made only of kana or taught kanji come first, then
    Ichimango-listed (ichi1) words, then by JMdict frequency band, then in a fixed pseudo-random order (not alphabetical)."""
    by_word = {}
    extra_path = DATA / "vocab_extra.yaml"
    if extra_path.exists():
        for v in yaml.safe_load(extra_path.read_text(encoding="utf-8")) or []:
            by_word.setdefault(v["word"], dict(v))
    for k in curated_kanji():
        band = by_word.get(k["word"], {}).get("band", 3)
        by_word[k["word"]] = {"word": k["word"], "reading": k["reading"],
                              "meaning": k["wmeaning"], "band": band, "ichi": True}
    known = {k["char"] for k in kanji()}

    def key(v):
        return (0 if _known_script(v["word"], known) else 1,
                0 if v.get("ichi", True) else 1, v.get("band", 3),
                zlib.crc32(v["word"].encode("utf-8")))

    return sorted(by_word.values(), key=key)


def verbs():
    return yaml.safe_load((DATA / "verbs.yaml").read_text(encoding="utf-8"))


def lesson_ids():
    return sorted(p.stem for p in (DATA / "lessons").glob("*.md"))


def lesson_text(lesson_id):
    p = DATA / "lessons" / (lesson_id + ".md")
    return p.read_text(encoding="utf-8") if p.exists() else None


def lesson_title(lesson_id):
    first = (lesson_text(lesson_id) or "").splitlines()[:1]
    return first[0].lstrip("# ").strip() if first else lesson_id
