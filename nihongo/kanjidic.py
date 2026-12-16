"""Import kanji from KANJIDIC2 into nihongo/data/kanji_extra.yaml.

Usage: python -m nihongo.kanjidic [--max-grade 2] [--file kanjidic2.xml.gz]
Data (c) EDRDG, CC BY-SA 4.0: https://www.edrdg.org/edrdg/licence.html
"""
import argparse
import gzip
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

URL = "https://www.edrdg.org/kanjidic/kanjidic2.xml.gz"
OUT = Path(__file__).parent / "data" / "kanji_extra.yaml"
HEADER = ("# Generated from KANJIDIC2 (c) EDRDG, CC BY-SA 4.0\n"
          "# https://www.edrdg.org/edrdg/licence.html\n")


_JUNK = re.compile(r"radical|\(no\.|sign of the|zodiac|^\d|katakana|hiragana", re.I)


def _merge_kun(readings):
    """Merge okurigana variants: い.る, い.り -> い(る・り). Keep bare readings: ひと, ひと.つ."""
    order, tails, bare = [], {}, set()
    for r in readings:
        head, _, tail = r.replace("-", "").partition(".")
        if head not in tails:
            tails[head] = []
            order.append(head)
        if not tail:
            bare.add(head)
        elif tail not in tails[head]:
            tails[head].append(tail)
    out = []
    for h in order:
        if h in bare or not tails[h]:
            out.append(h)
        if tails[h]:
            out.append(f"{h}({'・'.join(tails[h])})")
    return out


def _uniq(items):
    return list(dict.fromkeys(items))


def parse(xml_bytes, max_grade=2):
    """Return kanji dicts for school grades 1..max_grade, sorted by grade, strokes."""
    root = ET.fromstring(xml_bytes)
    rows = []
    for c in root.iter("character"):
        grade = c.findtext("misc/grade")
        if grade is None or int(grade) > max_grade:
            continue
        all_m = [m.text for m in c.findall("reading_meaning/rmgroup/meaning")
                 if "m_lang" not in m.attrib]
        meanings = [m for m in all_m if not _JUNK.search(m)][:3] or all_m[:1]
        if not meanings:
            continue
        on = _uniq(r.text.replace("-", "") for r in
                   c.findall("reading_meaning/rmgroup/reading[@r_type='ja_on']"))
        kun = _merge_kun([r.text for r in
                          c.findall("reading_meaning/rmgroup/reading[@r_type='ja_kun']")])
        entry = {
            "char": c.findtext("literal"),
            "meaning": " / ".join(meanings),
            "onyomi": ", ".join(on),
            "kunyomi": ", ".join(kun),
            "grade": int(grade),
        }
        rows.append((int(grade), int(c.findtext("misc/stroke_count") or 0), entry))
    rows.sort(key=lambda t: (t[0], t[1]))
    return [r[2] for r in rows]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-grade", type=int, default=2)
    ap.add_argument("--file", help="local kanjidic2.xml.gz (skip download)")
    a = ap.parse_args(argv)
    if a.file:
        raw = Path(a.file).read_bytes()
    else:
        req = urllib.request.Request(URL, headers={"User-Agent": "nihongo-cli"})
        raw = urllib.request.urlopen(req, timeout=60).read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    rows = parse(raw, a.max_grade)
    OUT.write_text(HEADER + yaml.safe_dump(rows, allow_unicode=True, sort_keys=False),
                   encoding="utf-8")
    print(f"Wrote {len(rows)} kanji to {OUT}")


if __name__ == "__main__":
    main()
