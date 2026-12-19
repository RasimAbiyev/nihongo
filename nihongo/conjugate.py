"""Verb conjugation (masu / nai / te / ta) from the dictionary form, in kana."""

FORMS = ("masu", "nai", "te", "ta")
LABELS = {"masu": "ます-form", "nai": "ない-form", "te": "て-form", "ta": "た-form (plain past)"}

_TE = {"う": "って", "つ": "って", "る": "って", "む": "んで", "ぶ": "んで", "ぬ": "んで",
       "く": "いて", "ぐ": "いで", "す": "して"}
_A = {"う": "わ", "く": "か", "ぐ": "が", "す": "さ", "つ": "た", "ぬ": "な",
      "ぶ": "ば", "む": "ま", "る": "ら"}
_I = {"う": "い", "く": "き", "ぐ": "ぎ", "す": "し", "つ": "ち", "ぬ": "に",
      "ぶ": "び", "む": "み", "る": "り"}
RU_ENDINGS = "いきしちぢにひみりぎじびぴえけせてでねへめれげぜべぺ"  # kana before る in ru-verbs


def conjugate(verb, group, form):
    """group is 'ru', 'u' or 'irregular'. Returns the conjugated kana string."""
    if form not in FORMS:
        raise ValueError(form)
    if group == "irregular":
        if verb == "くる":
            return {"masu": "きます", "nai": "こない", "te": "きて", "ta": "きた"}[form]
        if verb.endswith("する"):
            return verb[:-2] + {"masu": "します", "nai": "しない", "te": "して", "ta": "した"}[form]
        raise ValueError(f"unknown irregular verb: {verb}")
    if group == "ru":
        return verb[:-1] + {"masu": "ます", "nai": "ない", "te": "て", "ta": "た"}[form]
    if group != "u":
        raise ValueError(group)
    stem, last = verb[:-1], verb[-1]
    if form == "masu":
        return stem + _I[last] + "ます"
    if form == "nai":
        return "ない" if verb == "ある" else stem + _A[last] + "ない"
    te = "いって" if verb == "いく" else stem + _TE[last]
    if form == "te":
        return te
    return te[:-1] + ("た" if te.endswith("て") else "だ")
