import argparse
import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table

from . import conjugate, content, kana, srs

console = Console()

ROADMAP = [
    ("Kana (hiragana, katakana, dakuten, combos)", True),
    ("Kanji: 20 curated + KANJIDIC2 import (grade 1-2)", True),
    ("Grammar basics ({lessons} lessons, see: nihongo lessons)", True),
    ("Vocabulary: ~3000 frequent words (JMdict)", True),
    ("Kanji N5 complete, then N4, N3, N2, N1", False),
    ("Grammar N5 complete, N4-N1", False),
    ("Stroke order (KanjiVG data)", False),
    ("Listening and pronunciation (offline audio)", False),
    ("Reading practice (graded short texts)", False),
    ("Keigo and business Japanese", False),
]


def _ask(prompt):
    try:
        console.print(prompt, end="")
        return input().strip()
    except (EOFError, KeyboardInterrupt):
        console.print()
        return ":q"


def run_drill(deck_name, items, n):
    """items: dict key -> (prompt, check(answer)->bool, correct_text)."""
    state = srs.load()
    keys = [f"{deck_name}:{k}" for k in items]
    session = srs.pick(keys, state, n)
    if not session:
        console.print("Nothing due. Come back later.")
        return
    right = 0
    done = 0
    console.print("[dim]Type :q to quit, :skip to skip.[/dim]\n")
    for full in session:
        prompt, check, correct = items[full.split(":", 1)[1]]
        ans = _ask(f"{prompt}  > ")
        if ans == ":q":
            break
        if ans in (":skip", ""):
            continue
        ok = check(ans.lower())
        done += 1
        if ok:
            right += 1
            console.print("[green]correct[/green]")
        else:
            console.print(f"[red]wrong[/red]  answer: [bold]{correct}[/bold]")
        srs.grade(state, full, ok)
    srs.save(state)
    console.print(f"\n{right}/{done} correct. Progress saved.")


def cmd_kana(a):
    items = kana.deck(a.script, a.group)
    t = Table(title=f"{a.script} ({a.group})")
    for h in ("kana", "romaji"):
        t.add_column(h)
    for ch, acc in items:
        t.add_row(ch, "/".join(sorted(acc, key=len)))
    console.print(t)


def cmd_drill(a):
    d = a.deck
    items = {}
    if d in ("hiragana", "katakana"):
        for ch, acc in kana.deck(d, a.group):
            items[ch] = (f"[bold]{ch}[/bold] romaji?", lambda x, acc=acc: x in acc,
                         "/".join(sorted(acc, key=len)))
    elif d == "kanji":
        for k in content.kanji():
            ms = [m.strip().lower() for m in k["meaning"].split("/")]
            hint = f"{k['meaning']}   (on: {k['onyomi'] or '-'} | kun: {k['kunyomi'] or '-'})"
            items[k["char"]] = (f"[bold]{k['char']}[/bold] English meaning?",
                                lambda x, ms=ms: x in ms, hint)
    elif d == "vocab":
        for v in content.vocab():
            ok = {v["reading"], kana.romanize(v["reading"]) or v["reading"]}
            items[v["word"]] = (f"[bold]{v['word']}[/bold] reading (kana or romaji)?",
                                lambda x, ok=ok: x in ok, f"{v['reading']} ({v['meaning']})")
    elif d == "verbs":
        d = f"verbs-{a.form}"
        for v in content.verbs():
            ans = conjugate.conjugate(v["verb"], v["group"], a.form)
            ok = {ans, kana.romanize(ans) or ans}
            items[v["verb"]] = (
                f"[bold]{v['verb']}[/bold] ({v['meaning']}) -> {conjugate.LABELS[a.form]}?",
                lambda x, ok=ok: x.replace(" ", "") in ok, ans)
    run_drill(d, items, a.n)


def cmd_kanji(a):
    data = content.kanji()
    if a.char:
        for k in data:
            if k["char"] == a.char:
                console.print(f"[bold]{k['char']}[/bold]  {k['meaning']}\n"
                              f"on'yomi:  {k['onyomi']}\nkun'yomi: {k['kunyomi']}")
                if "word" in k:
                    console.print(f"example:  {k['word']} ({k['reading']}) = {k['wmeaning']}")
                return
        console.print("Not in the list yet.")
        return
    shown = data if a.all else data[:50]
    t = Table(title=f"Kanji ({len(shown)} of {len(data)})")
    for h in ("kanji", "meaning", "on'yomi", "kun'yomi", "example"):
        t.add_column(h)
    for k in shown:
        t.add_row(k["char"], k["meaning"], k["onyomi"], k["kunyomi"],
                  f"{k.get('word', '')} {k.get('reading', '')}".strip())
    console.print(t)
    if len(shown) < len(data):
        console.print("[dim]Showing the first 50. Use --all for everything, or: nihongo kanji 字[/dim]")


def cmd_lessons(a):
    for i in content.lesson_ids():
        console.print(f"{i}  -  {content.lesson_title(i)}")


def cmd_lesson(a):
    text = content.lesson_text(a.id)
    if text is None:
        console.print("No such lesson. Run: nihongo lessons")
        return
    console.print(Markdown(text))


def cmd_roadmap(a):
    for name, ready in ROADMAP:
        name = name.replace("{lessons}", str(len(content.lesson_ids())))
        console.print(f"{'[green]ready  [/green]' if ready else '[yellow]planned[/yellow]'}  {name}")


def cmd_progress(a):
    state = srs.load()
    decks = {
        "hiragana": len(kana.deck("hiragana")), "katakana": len(kana.deck("katakana")),
        "kanji": len(content.kanji()), "vocab": len(content.vocab()),
    }
    for f in conjugate.FORMS:
        decks[f"verbs-{f}"] = len(content.verbs())
    t = Table(title="Progress")
    for h in ("deck", "seen", "due", "mastered", "total"):
        t.add_column(h)
    for d, total in decks.items():
        s = srs.stats(state, d, total)
        t.add_row(d, str(s["seen"]), str(s["due"]), str(s["mastered"]), str(total))
    console.print(t)


def build_parser():
    p = argparse.ArgumentParser(prog="nihongo", description="Free offline Japanese course")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("kana", help="show kana table")
    s.add_argument("script", choices=["hiragana", "katakana"])
    s.add_argument("--group", default="all", choices=["all", *kana.GROUPS])
    s.set_defaults(fn=cmd_kana)

    s = sub.add_parser("drill", help="spaced-repetition practice")
    s.add_argument("deck", choices=["hiragana", "katakana", "kanji", "vocab", "verbs"])
    s.add_argument("--form", default="te", choices=list(conjugate.FORMS),
                   help="for the verbs deck: masu, nai, te or ta")
    s.add_argument("-n", type=int, default=10)
    s.add_argument("--group", default="basic", choices=["all", *kana.GROUPS])
    s.set_defaults(fn=cmd_drill)

    s = sub.add_parser("kanji", help="list kanji or show one")
    s.add_argument("char", nargs="?")
    s.add_argument("--all", action="store_true", help="list all kanji")
    s.set_defaults(fn=cmd_kanji)

    sub.add_parser("lessons", help="list lessons").set_defaults(fn=cmd_lessons)
    s = sub.add_parser("lesson", help="read a lesson")
    s.add_argument("id")
    s.set_defaults(fn=cmd_lesson)
    sub.add_parser("roadmap").set_defaults(fn=cmd_roadmap)
    sub.add_parser("progress").set_defaults(fn=cmd_progress)
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stdin):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    a = build_parser().parse_args(argv)
    a.fn(a)
