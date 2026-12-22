"""Hiragana / katakana decks and a small kana -> romaji converter."""

# (hiragana, primary romaji)
BASIC = [
    ("あ", "a"), ("い", "i"), ("う", "u"), ("え", "e"), ("お", "o"),
    ("か", "ka"), ("き", "ki"), ("く", "ku"), ("け", "ke"), ("こ", "ko"),
    ("さ", "sa"), ("し", "shi"), ("す", "su"), ("せ", "se"), ("そ", "so"),
    ("た", "ta"), ("ち", "chi"), ("つ", "tsu"), ("て", "te"), ("と", "to"),
    ("な", "na"), ("に", "ni"), ("ぬ", "nu"), ("ね", "ne"), ("の", "no"),
    ("は", "ha"), ("ひ", "hi"), ("ふ", "fu"), ("へ", "he"), ("ほ", "ho"),
    ("ま", "ma"), ("み", "mi"), ("む", "mu"), ("め", "me"), ("も", "mo"),
    ("や", "ya"), ("ゆ", "yu"), ("よ", "yo"),
    ("ら", "ra"), ("り", "ri"), ("る", "ru"), ("れ", "re"), ("ろ", "ro"),
    ("わ", "wa"), ("を", "wo"), ("ん", "n"),
]

DAKUTEN = [
    ("が", "ga"), ("ぎ", "gi"), ("ぐ", "gu"), ("げ", "ge"), ("ご", "go"),
    ("ざ", "za"), ("じ", "ji"), ("ず", "zu"), ("ぜ", "ze"), ("ぞ", "zo"),
    ("だ", "da"), ("ぢ", "ji"), ("づ", "zu"), ("で", "de"), ("ど", "do"),
    ("ば", "ba"), ("び", "bi"), ("ぶ", "bu"), ("べ", "be"), ("ぼ", "bo"),
    ("ぱ", "pa"), ("ぴ", "pi"), ("ぷ", "pu"), ("ぺ", "pe"), ("ぽ", "po"),
]

_COMBO_STEMS = [
    ("き", "ky"), ("し", "sh"), ("ち", "ch"), ("に", "ny"), ("ひ", "hy"),
    ("み", "my"), ("り", "ry"), ("ぎ", "gy"), ("じ", "j"), ("び", "by"), ("ぴ", "py"),
]
COMBO = [
    (stem + small, prefix + vowel)
    for stem, prefix in _COMBO_STEMS
    for small, vowel in zip("ゃゅょ", "auo")
]

# Loanword kana, in hiragana form so the deck and romanizer share one table.
_KATAKANA_EXTRA = [
    ("しぇ", "she"), ("じぇ", "je"), ("ちぇ", "che"),
    ("てぃ", "ti"), ("でぃ", "di"),
    ("ふぁ", "fa"), ("ふぃ", "fi"), ("ふぇ", "fe"), ("ふぉ", "fo"),
    ("ゔぁ", "va"), ("ゔぃ", "vi"), ("ゔ", "vu"), ("ゔぇ", "ve"), ("ゔぉ", "vo"),
]

# Alternative accepted spellings (Kunrei / Nihon-shiki style typing)
ALT = {
    "shi": ["si"], "chi": ["ti"], "tsu": ["tu"], "fu": ["hu"], "ji": ["zi"],
    "sha": ["sya"], "shu": ["syu"], "sho": ["syo"],
    "cha": ["tya", "cya"], "chu": ["tyu", "cyu"], "cho": ["tyo", "cyo"],
    "ja": ["jya", "zya"], "ju": ["jyu", "zyu"], "jo": ["jyo", "zyo"],
}
CHAR_ALT = {"ぢ": ["di"], "づ": ["du"]}

GROUPS = {"basic": BASIC, "dakuten": DAKUTEN, "combo": COMBO}


def to_katakana(text):
    out = []
    for ch in text:
        if "\u3041" <= ch <= "\u3096":
            out.append(chr(ord(ch) + 0x60))
        else:
            out.append(ch)
    return "".join(out)


def to_hiragana(text):
    return "".join(chr(ord(c) - 0x60) if "\u30a1" <= c <= "\u30f6" else c for c in text)


def deck(script="hiragana", group="all"):
    """Return list of (char, set(accepted romaji))."""
    names = list(GROUPS) if group == "all" else [group]
    items = []
    for name in names:
        entries = GROUPS[name]
        if script == "katakana" and name == "combo":
            entries = entries + _KATAKANA_EXTRA
        for hira, rom in entries:
            ch = to_katakana(hira) if script == "katakana" else hira
            accepted = {rom, *ALT.get(rom, []), *CHAR_ALT.get(hira, [])}
            items.append((ch, accepted))
    return items


_MAP = {h: r for h, r in BASIC + DAKUTEN + COMBO + _KATAKANA_EXTRA}
_SMALL = {"ゃ", "ゅ", "ょ"}


def romanize(text):
    """Kana -> romaji (simple Hepburn-like). Returns None if unsupported chars found."""
    text = to_hiragana(text)
    out = []
    i = 0
    double = False
    while i < len(text):
        ch = text[i]
        if ch == "っ":
            double = True
            i += 1
            continue
        if ch == "ー":
            if out and out[-1][-1] in "aiueo":
                out.append(out[-1][-1])
            i += 1
            continue
        pair = text[i:i + 2]
        if pair in _MAP:
            rom, i = _MAP[pair], i + 2
        elif ch in _MAP:
            rom, i = _MAP[ch], i + 1
        else:
            return None
        if double:
            rom = ("t" if rom.startswith("ch") else rom[0]) + rom
            double = False
        out.append(rom)
    return "".join(out)
