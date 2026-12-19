"""Check that every `kana (romaji)` pair in the lessons is consistent.

Pairs whose parentheses hold English (not romaji) are skipped automatically:
only text that parses completely as romaji syllables is compared.
"""
import itertools
import re
from functools import lru_cache

from nihongo import content, kana

PAIR = re.compile(r"([぀-ヿー、。？！\s]*[぀-ヿ][぀-ヿー、。？！\s]*)\**\s*\(([A-Za-z][A-Za-z\s\-'.,?!]*)\)")
PARTICLE_ALT = {"は": "わ", "を": "お", "へ": "え"}
# English glosses that happen to parse as romaji (to+be, se+e, fu+n ...). Add more if needed.
ENGLISH = {"to be", "i", "see", "go", "do", "fun", "no"}

_TOKENS = sorted(
    {r for _, r in kana.BASIC + kana.DAKUTEN + kana.COMBO}
    | {a for alts in kana.ALT.values() for a in alts} | {"n", "o", "wo"},
    key=len, reverse=True)


@lru_cache(maxsize=None)
def parsable(r):
    """True if the lowercase string r is a sequence of romaji syllables."""
    if not r:
        return True
    if len(r) > 1 and r[0] == r[1] and r[0] in "kstpcghjbdfmrwyz":
        if parsable(r[1:]):
            return True
    if r.startswith("tch") and parsable(r[1:]):
        return True
    return any(r.startswith(t) and parsable(r[len(t):]) for t in _TOKENS)


def variants(text):
    """All readings of text, with は/を/へ possibly read as particles."""
    idx = [i for i, c in enumerate(text) if c in PARTICLE_ALT]
    out = set()
    for combo in itertools.product([False, True], repeat=len(idx)):
        chars = list(text)
        for i, swap in zip(idx, combo):
            if swap:
                chars[i] = PARTICLE_ALT[chars[i]]
        out.add("".join(chars))
    return out


def pairs():
    for lid in content.lesson_ids():
        for m in PAIR.finditer(content.lesson_text(lid)):
            k = re.sub(r"[^぀-ヿー]", "", m.group(1))
            r = re.sub(r"[^a-z]", "", m.group(2).lower())
            yield lid, k, r, m.group(2).strip()


def distance(a, b):
    """Levenshtein distance."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def test_romaji_matches_kana():
    checked, bad = 0, []
    for lid, k, r, shown in pairs():
        readings = {kana.romanize(v) for v in variants(k)} - {None}
        if shown.lower() in ENGLISH:
            continue
        if parsable(r):
            checked += 1
            if r not in readings:
                bad.append(f"{lid}: {k} -> expected one of {sorted(readings)}, got '{shown}'")
        elif len(r) >= 4 and any(distance(r, x) <= 2 for x in readings):
            # looks like a mistyped romaji, not an English gloss
            bad.append(f"{lid}: {k} -> '{shown}' looks like a typo of {sorted(readings)}")
    assert checked > 100, f"only {checked} pairs checked, regex may be broken"
    assert not bad, "\n" + "\n".join(bad)


def test_checker_catches_errors():
    """The checker itself must detect a wrong or mistyped romaji."""
    assert parsable("tabete") and not parsable("tabetk")
    assert distance("tabetk", "tabete") == 1
    assert "tabeta" not in {kana.romanize(v) for v in variants("たべて")}
