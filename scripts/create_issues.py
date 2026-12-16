"""Create starter issues with the GitHub CLI.

Dry run (default):  python scripts/create_issues.py
Create for real:    python scripts/create_issues.py --create
Safe to re-run: issues with an existing title are skipped.
"""
import argparse
import json
import subprocess
import sys

FOOT = "\n\nSee CONTRIBUTING.md. Native-speaker or JLPT N2+ review is welcome on the PR."

LESSONS = [
    ("い-adjectives and な-adjectives", "おおきい / しずかな, negatives, past, noun modification"),
    ("これ / それ / あれ / どれ and この / その / あの", "demonstratives, こそあど family"),
    ("Question words", "なに, だれ, どこ, いつ, どうして, いくら with examples"),
    ("あります and います (existence)", "inanimate vs animate, location with に"),
    ("Numbers, counters and prices", "1-10000, つ counting, 人, 個, 本, 枚, えん"),
    ("Time: clock, days, months, dates", "じ, ふん, ようび, special date readings (ついたち etc.)"),
    ("Particles part 2: へ, から, まで, や, ね, よ", "direction, range, listing, sentence-final particles"),
    ("て-form: how to make it", "groups, sound changes (って, んで, いて, して), irregulars"),
    ("て-form uses: ください, ている, てから", "requests, progressive/state, sequence"),
    ("ない-form (plain negative)", "making it, ないで ください, なくて"),
    ("Plain (dictionary) form and casual speech", "plain vs polite, だ, past plain forms"),
    ("たい-form and ほしい", "wanting to do / wanting a thing"),
    ("Katakana lesson: reading loanwords", "ー, small ッ, ファ ティ ヴ combos, common loanwords"),
    ("Hiragana and katakana mnemonics", "memory aids per row, easily confused pairs (シ/ツ, ソ/ン, ぬ/め)"),
    ("Pronunciation and pitch accent basics", "mora timing, long vowels, devoicing, pitch accent intro"),
    ("N4: potential form (できる, ~られる)", "making it, particle change を → が"),
    ("N4: conditionals (たら, ば, と, なら)", "differences and examples"),
    ("N4: giving and receiving (あげる, もらう, くれる)", "direction of favor, てあげる / てもらう"),
    ("N4: passive and causative", "making them, usage, common mistakes"),
    ("N4: plain-form patterns (と思います, と言います, んです)", "quoting, explanation pattern"),
]

TASKS = [
    ("Review kanji meanings and readings (grade 1-2)", "data",
     "Go through `python -m nihongo kanji --all`. Report wrong, odd or too-rare entries; propose filter rules for the importer."),
    ("Review frequent vocabulary meanings (nf01-nf06)", "data",
     "Check `vocab_extra.yaml` entries. List words whose first meaning is misleading for learners; propose rules."),
    ("Add stroke order from KanjiVG (CC BY-SA 3.0)", "feature",
     "Importer plus a `nihongo strokes 字` command (ASCII or numbered strokes)."),
    ("Example sentences from Tatoeba (CC BY 2.0 FR)", "feature",
     "Importer for short, beginner-level sentences with readings; new `nihongo sentences` drill."),
    ("Reverse drills: meaning to kanji, kanji to on/kun reading", "feature",
     "New drill modes in `nihongo/cli.py` using the existing SRS."),
    ("Accept more romaji variants (biru for ビール, macrons, wo/o)", "feature",
     "Normalize long vowels and common alternatives in `kana.romanize` and answer checking."),
    ("Romanize katakana combos (ファ, ティ, ヴ, シェ, ジェ ...)", "feature",
     "Extend the kana tables and `romanize`; add tests."),
    ("Mark kanji and words with JLPT level (community lists)", "data",
     "No official JLPT lists exist. Find a freely licensed community list, document the source and license."),
    ("Offline audio / pronunciation research", "research",
     "Find freely licensed audio (for example Tatoeba or Forvo-like sources with open licenses) or an offline TTS option. Report licenses and size."),
    ("Mock JLPT-style reading questions (N5)", "lesson",
     "Short graded passages with comprehension questions as a new command or lesson type."),
    ("Windows terminal: test emoji/kana rendering and input", "bug",
     "Test PowerShell 5.1, PowerShell 7 and Windows Terminal. Report problems with Japanese output or `input()`."),
]

TRANSLATIONS = [("Azerbaijani (az)", "az"), ("Turkish (tr)", "tr"), ("Russian (ru)", "ru"),
                ("other languages (Uzbek, Kazakh, Georgian, ...)", "other")]


def all_issues():
    out = []
    for i, (title, desc) in enumerate(LESSONS):
        labels = ["lesson", "help wanted"]
        if i < 8 or "Katakana" in title or "mnemonics" in title:
            labels.append("good first issue")
        out.append((f"Write lesson: {title}", labels,
                    f"New lesson file in `nihongo/data/lessons/`.\n\nScope: {desc}{FOOT}"))
    for title, label, desc in TASKS:
        labels = [label, "help wanted"]
        if label in ("data", "bug"):
            labels.append("good first issue")
        out.append((title, labels, desc + FOOT))
    for name, code in TRANSLATIONS:
        out.append((f"Translate lessons and UI: {name}", ["translation", "help wanted", "good first issue"],
                    f"Translate the existing lessons (`nihongo/data/lessons/`) into {name}. "
                    f"Proposed layout: `nihongo/data/lessons/{code}/`. Discuss structure in this issue first.{FOOT}"))
    return out


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--create", action="store_true")
    a = ap.parse_args()
    issues = all_issues()
    print(f"{len(issues)} issues")
    if not a.create:
        for t, labels, _ in issues:
            print(f"  [{', '.join(labels)}] {t}")
        print("Dry run. Use --create to open them.")
        return
    colors = {"lesson": "0e8a16", "data": "1d76db", "feature": "a2eeef", "research": "d4c5f9",
              "bug": "d73a4a", "translation": "fbca04", "help wanted": "008672",
              "good first issue": "7057ff"}
    for name, color in colors.items():
        gh("label", "create", name, "--color", color, "--force")
    r = gh("issue", "list", "--state", "all", "--limit", "500", "--json", "title")
    existing = {i["title"] for i in json.loads(r.stdout or "[]")}
    made = 0
    for title, labels, body in issues:
        if title in existing:
            print(f"skip: {title}")
            continue
        cmd = ["issue", "create", "--title", title, "--body", body]
        for lb in labels:
            cmd += ["--label", lb]
        res = gh(*cmd)
        if res.returncode:
            print(f"FAILED: {title}\n{res.stderr}")
            continue
        made += 1
        print(f"created: {title}")
    print(f"Done. {made} created.")


if __name__ == "__main__":
    main()
