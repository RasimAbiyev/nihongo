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


def vocab():
    """Curated words (from kanji examples) plus generated JMdict extras."""
    seen, out = set(), []
    for k in curated_kanji():
        if k["word"] not in seen:
            seen.add(k["word"])
            out.append({"word": k["word"], "reading": k["reading"], "meaning": k["wmeaning"]})
    extra_path = DATA / "vocab_extra.yaml"
    if extra_path.exists():
        for v in yaml.safe_load(extra_path.read_text(encoding="utf-8")) or []:
            if v["word"] not in seen:
                seen.add(v["word"])
                out.append(v)
    return out


def lesson_ids():
    return sorted(p.stem for p in (DATA / "lessons").glob("*.md"))


def lesson_text(lesson_id):
    p = DATA / "lessons" / (lesson_id + ".md")
    return p.read_text(encoding="utf-8") if p.exists() else None


def lesson_title(lesson_id):
    first = (lesson_text(lesson_id) or "").splitlines()[:1]
    return first[0].lstrip("# ").strip() if first else lesson_id
