"""Import frequent words from JMdict into nihongo/data/vocab_extra.yaml.

Usage: python -m nihongo.jmdict [--bands 6] [--file JMdict_e.gz]
Each band (nf01, nf02, ...) holds about 500 words; 6 bands = ~3000 words.
Data (c) EDRDG, CC BY-SA 4.0: https://www.edrdg.org/edrdg/licence.html
"""
import argparse
import gzip
import io
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

URLS = [
    "http://ftp.edrdg.org/pub/Nihongo/JMdict_e.gz",
    "https://www.edrdg.org/pub/Nihongo/JMdict_e.gz",
]
OUT = Path(__file__).parent / "data" / "vocab_extra.yaml"
HEADER = ("# Generated from JMdict (c) EDRDG, CC BY-SA 4.0\n"
          "# https://www.edrdg.org/edrdg/licence.html\n")
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
_NF = re.compile(r"^nf(\d\d)$")


def _band(tags):
    bands = [int(m.group(1)) for t in tags if (m := _NF.match(t))]
    return min(bands) if bands else None


def parse(fileobj, bands=6):
    """Return word dicts for entries in frequency bands 1..bands, sorted by band."""
    rows = []
    for _, el in ET.iterparse(fileobj, events=("end",)):
        if el.tag != "entry":
            continue
        try:
            row = _entry(el, bands)
            if row:
                rows.append(row)
        finally:
            el.clear()
    rows.sort(key=lambda r: (r[0], r[1]))
    return [r[2] for r in rows]


def _entry(el, bands):
    kebs = [(k.findtext("keb"), _band([p.text for p in k.findall("ke_pri")]))
            for k in el.findall("k_ele")]
    rebs = [(r.findtext("reb"), _band([p.text for p in r.findall("re_pri")]),
             [x.text for x in r.findall("re_restr")]) for r in el.findall("r_ele")]
    ichi = any(p.text == "ichi1" for p in el.iter() if p.tag in ("ke_pri", "re_pri"))
    all_bands = [b for _, b in kebs if b] + [b for _, b, _ in rebs if b]
    if not all_bands or min(all_bands) > bands:
        return None
    glosses, uk = [], False
    for sense in el.findall("sense"):
        if any("kana alone" in (m.text or "") for m in sense.findall("misc")):
            uk = True
        g = [x.text for x in sense.findall("gloss") if x.get(XML_LANG, "eng") == "eng"]
        glosses.extend(g[:2])
    if not glosses:
        return None
    meaning = "; ".join(dict.fromkeys(glosses[:4]))[:80]
    if kebs and not uk:
        word = sorted(kebs, key=lambda k: k[1] or 99)[0][0]
        usable = [r for r in rebs if not r[2] or word in r[2]] or rebs
        reading = usable[0][0]
    else:
        reading = rebs[0][0]
        word = reading
    seq = int(el.findtext("ent_seq") or 0)
    return (min(all_bands), seq,
            {"word": word, "reading": reading, "meaning": meaning, "band": min(all_bands),
             "ichi": ichi})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--bands", type=int, default=6)
    ap.add_argument("--file", help="local JMdict_e.gz (skip download)")
    a = ap.parse_args(argv)
    if a.file:
        raw = Path(a.file).read_bytes()
    else:
        raw = None
        for url in URLS:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "nihongo-cli"})
                raw = urllib.request.urlopen(req, timeout=120).read()
                break
            except Exception as e:  # try next mirror
                print(f"Failed: {url} ({e})")
        if raw is None:
            raise SystemExit("Download failed. Download JMdict_e.gz manually and use --file.")
    stream = gzip.GzipFile(fileobj=io.BytesIO(raw)) if raw[:2] == b"\x1f\x8b" else io.BytesIO(raw)
    rows = parse(stream, a.bands)
    OUT.write_text(HEADER + yaml.safe_dump(rows, allow_unicode=True, sort_keys=False),
                   encoding="utf-8")
    print(f"Wrote {len(rows)} words to {OUT}")


if __name__ == "__main__":
    main()
